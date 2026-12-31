"""Construct a cyclic action once, then use it without the generating arithmetic."""
from .algebra import Tower
from .construct import Axis, View, orbit, sequence, transport, traverse, use


def roots():
    r,i = Tower().root("i",-1)
    r,u = r.root("u",i)
    r,v = r.root("v",u)
    return r,i,u,v


def powers(r, u, length, axis):
    def advance(z):
        return r.mul(z,u)
    points = orbit(r.lift(1),advance,length)
    ranks = {z:(i,) for i,z in enumerate(points)}
    return View(points,(axis,),ranks.__getitem__), advance


def rotation(level=1):
    r,i,u,v = roots()
    if level not in (0,1,2):
        raise ValueError("choose i or one of its first two square roots")
    phase,advance = powers(r,(i,u,v)[level],4 << level,Axis("phase","cyclic"))
    # Check the actual multiplication action, including its closing edge.
    return phase.check(lambda z:z==r.lift(1),{"turn":lambda z:(True,advance(z))})


def layouts(turns):
    # These source objects are checked keys. No algebra is required below here.
    line = View(turns.observations,(Axis("index","linear"),),lambda k:k)
    ring = line.reshape((Axis("spoke","cyclic"),8))
    grid = ring.reshape((Axis("row","spatial"),2),(Axis("column","spatial"),4))
    gray = [divmod(i^(i>>1),4) for i in range(8)]
    cube = grid.reshape(*[(Axis(a,"spatial"),2) for a in "xyz"],
                        route=[(x,*divmod(yz,2)) for x,yz in gray])
    return line,ring,grid,cube


def geometric_demo(turns):
    line,ring,grid,cube = layouts(turns)
    turn = use(turns,"turn")
    next_open = traverse(line.codes,cyclic=False)
    actions = {"open":next_open,"turn":turn,"twice":sequence(turn,turn)}
    t = cube.check(lambda k:k,actions)
    payload = dict(zip(line.codes.values(),"00000001"))
    for a,b in ((line,ring),(ring,grid),(grid,cube)):
        payload = transport(payload,a,b)
    native = sum(payload[p]!=payload[q] for p in payload for q in payload
                 if p<q and sum(a!=b for a,b in zip(p,q))==1)
    routed = sum(payload[p]!=payload[t.step(p,"turn")[1]] for p in payload)
    last = cube.codes[(7,)]
    return {"native cuts":native,"route cuts":routed,"open":t.step(last,"open"),
            "wrap":t.step(last,"turn"),"two":t.step(last,"twice")}


def recurrence(n,linear=1):
    # u² = 1 + linear*u. Multiplication carries the recurrence.
    r,u = Tower().extend("u",1,linear)
    index,_ = powers(r,u,n,Axis("index","succession"))
    original = index.inverse()
    return index.compose((Axis("constant","coefficient"),Axis("u","coefficient")),
                         lambda k:original[k].coefficients)


def signal():
    from itertools import product
    def energy(x):
        return sum(i*i for i in x)
    q = View(product(range(-2,3),repeat=5),(Axis("Q","energy"),),lambda x:(energy(x),))
    queries = {"offset":lambda x:(energy([i+1 for i in x]),x)}
    failed = q.check(energy,queries)
    repaired = q.refine(Axis("part","local distinction"),energy,queries)
    named = q.extend(Axis("S","sum"),sum)
    return failed,repaired,named,energy,queries


if __name__=="__main__":
    r,a = Tower().radical("a",2)
    r,b = r.radical("b",3)
    same,c = r.radical("c",6)
    print("sqrt(6) reuses a*b:",same is r and c==r.mul(a,b))
    r,i,u,v = roots()
    print("v^4=i:",r.power(v,4)==r.lift(i),"rank",r.rank)
    print("cube:",geometric_demo(rotation()))
    print("Fibonacci:",[k[1] for k in recurrence(11).codes.values()])
    print("linear coefficient 2:",[k[1] for k in recurrence(11,2).codes.values()])
    failed,auto,named,obs,queries = signal()
    print("signal:",failed)
    for view in (auto,named):
        print("checked classes:",len(view.check(obs,queries).observations))
    print("translated keys:",len(auto.factor(named)))
    print("cannot recover:",auto.factor(auto.extend(Axis("first","sample"),lambda x:x[0])))
