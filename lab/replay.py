"""One bounded, data-only handoff format. Controller owns acceptance and storage."""
import json
import re
from hashlib import sha256
from checked_views import Axis, Failure
from checked_views.finite import sequence, distinguish
from .surface import transform

VERSION = "finite/1"


def require(ok, why="invalid finite record"):
    if not ok:
        raise ValueError(why)


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(x):
    return sha256(x.encode()).hexdigest()


def unique(pairs):
    out = dict(pairs)
    require(len(pairs) == len(out), "duplicate field")
    return out


def name(x):
    return type(x) is str and re.fullmatch("[A-Za-z][a-zA-Z0-9_]{0,39}", x)


def atom(x):
    return type(x) is int or type(x) is str and len(x) <= 128


def axes(spec):
    require(type(spec) is list and 1 <= len(spec) <= 16)
    for a in spec:
        require(type(a) is list and len(a)==2 and all(map(name,a)))
    require(len({a[0] for a in spec}) == len(spec))
    return tuple(Axis(*a) for a in spec)


def rows(data, n):
    require(type(data) is dict and len(data)<=32)
    for k, row in data.items():
        require(name(k) and k!="observe" and type(row) is list and len(row)==n)
        for edge in row:
            require(type(edge) is list and len(edge)==2 and atom(edge[0])
                    and type(edge[1]) is int and 0<=edge[1]<n, "invalid edge")
    return {k:tuple(map(tuple,v)).__getitem__ for k,v in data.items()}


def evaluate(spec, base):
    require(type(spec) is dict and name(spec.get("op")))
    op = spec["op"]
    if base is None:
        require(op=="source" and set(spec)=={"op","axes","keys","observe","actions"})
        dims = axes(spec["axes"])
        keys = spec["keys"]
        require(type(keys) is list and 1<=len(keys)<=4096)
        require(all(type(k) is list and len(k)==len(dims) and all(map(atom,k)) for k in keys))
        codes = dict(enumerate(map(tuple,keys)))
        answers = spec["observe"]
        actions = rows(spec["actions"],len(keys))
    else:
        dims,codes,answers,old,_ = base
        actions = old.copy()
        require(set(spec)=={"op","args"})
        args = spec["args"]
        if op=="require":
            require(type(args) is dict and set(args)=={"observe","actions"})
            answers = args["observe"]
            actions = rows(args["actions"],len(codes))
        elif op=="sequence":
            require(type(args) is list and 2<=len(args)<=17 and all(map(name,args)))
            label,*steps = args
            require(label!="observe" and label not in actions and len(actions)<32
                    and all(k in actions for k in steps), "unknown or duplicate operation")
            # Bound outcomes before retaining the composed action.
            for x in codes:
                total = 0
                for k in steps:
                    status,x = actions[k](x)
                    total += len(dump(status))
                    require(total<=1024,"outcome too large")
            run = sequence(*(actions[k] for k in steps))
            values = tuple(run(x) for x in codes)
            actions[label] = values.__getitem__
        elif op=="project":
            require(type(args) is list and args and all(map(name,args)))
            require(len(set(args))==len(args) and set(args)<={a.name for a in dims})
        elif op=="reshape":
            require(type(args) is list and 1<=len(args)<=16)
            require(all(type(a) is list and len(a)==3 and type(a[2]) is int
                        and 1<=a[2]<=4096 for a in args))
            axes([a[:2] for a in args])
        elif op=="refine":
            axis, = axes([args])
            require(len(dims)<16 and axis.name not in {a.name for a in dims})
        else:
            raise ValueError("unknown construction")
    require(type(answers) is list and len(answers)==len(codes) and all(map(atom,answers)))
    obs = answers.__getitem__
    dims,codes,table = transform(dims,codes,obs,actions,op,spec.get("args"))
    report = dict(axes=[[a.name,a.role] for a in dims],states=len(codes),
                  classes=len(set(codes.values())),actions=sorted(actions),
                  valid=not isinstance(table,Failure),keys=digest(dump(list(codes.values()))))
    if isinstance(table,Failure):
        x,y = table.left,table.right
        report.update(pair=[x,y],trace=list(distinguish(codes,obs,actions,x,y)))
    return dims,codes,answers,actions,report


def replay(packet):
    require(type(packet) is dict and set(packet)=={"items","sha256"})
    items,pins = packet["items"],packet["sha256"]
    require(type(items) is dict and type(pins) is dict and set(items)==set(pins)
            and len(items)<=64 and all(map(name,items)))
    require(all(type(v) is str for v in items.values()) and sum(map(len,items.values()))<=262144)
    done = {}
    active = set()

    def visit(k):
        if k in done:
            return done[k]
        require(k in items and k not in active,"missing parent or cycle")
        active.add(k)
        raw = items[k]
        require(digest(raw)==pins[k],"bad item digest")
        doc = json.loads(raw,object_pairs_hook=unique)
        require(type(doc) is dict and set(doc)=={"version","parent","spec","report"}
                and doc["version"]==VERSION and dump(doc)==raw)
        ref = doc["parent"]
        parent = None
        if ref is not None:
            require(type(ref) is list and len(ref)==2 and name(ref[0]))
            require(pins.get(ref[0])==ref[1],"stale dependency")
            parent = visit(ref[0])
        result = evaluate(doc["spec"],parent)
        require(dump(doc["report"])==dump(result[-1]),"replay disagreement")
        done[k] = result
        active.remove(k)
        return result
    for key in items:
        visit(key)
    return done


def append(packet, key, spec, parent=None):
    known = replay(packet)
    require(name(key) and key not in known and (parent is None or parent in known))
    require(len(dump(spec))<=262144, "spec too large")
    spec = json.loads(dump(spec))
    ref = None if parent is None else [parent,packet["sha256"][parent]]
    report = evaluate(spec,known.get(parent))[-1]
    raw = dump(dict(version=VERSION,parent=ref,spec=spec,report=report))
    new = dict(items={**packet["items"],key:raw},sha256={**packet["sha256"],key:digest(raw)})
    replay(new)
    return new


def capability(packet, key):
    dims,codes,obs,actions,report = replay(packet)[key]
    require(report["valid"],"counterexample only")
    return transform(dims,codes,obs.__getitem__,actions,"source",None)[2]


def procedure(packet, key):
    """Recover reusable steps, excluding the concrete root and all old verdicts."""
    replay(packet)
    steps = []
    while True:
        doc = json.loads(packet["items"][key])
        if doc["parent"] is None:
            return list(reversed(steps))
        steps.append(doc["spec"])
        key = doc["parent"][0]


def apply(packet, base, names, steps):
    """Instantiate a recipe on a different parent. No inherited claim is assumed."""
    require(base in replay(packet) and len(names)==len(steps))
    for key, spec in zip(names, steps):
        packet = append(packet,key,spec,base)
        base = key
    return packet
