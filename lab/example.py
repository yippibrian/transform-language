"""Each call can start in a fresh process with only the previous JSON packet."""
import json
import sys
from .catalog import inspect
from .replay import append, capability, dump, unique, require


def clock(wrap=True, offset=0):
    return dict(op="source",axes=[["position","linear"]],keys=[[i] for i in range(6)],
                observe=[(i+offset)%3 for i in range(6)],
                actions={"tick":[[1,i+1] for i in range(5)]+[[1,0] if wrap else [0,5]]})


def generation(n,p):
    if n==1:
        return append(p,"base",clock())
    known = {r["name"]:r["report"] for r in inspect(p)["objects"]}
    if n==2:
        require(known["base"]["states"]==6 and "tick" in known["base"]["actions"])
        p = append(p,"grid",dict(op="reshape",args=[["lap","history",2],
                                                      ["slot","cyclic",3]]),"base")
        return append(p,"dial",dict(op="project",args=["slot"]),"grid")
    if n==3:
        require(capability(p,"dial").step((2,),"tick")== (1,(0,)))
        return append(p,"skip",dict(op="sequence",args=["two","tick","tick"]),"dial")
    if n==4:
        source = json.loads(p["items"]["base"])["spec"]
        source["actions"]["tick"][-1] = [0,5]
        p = append(p,"open",dict(op="require",args={k:source[k] for k in
                                                    ("actions","observe")}),"skip")
        return append(p,"fixed",dict(op="refine",args=["end","context"]),"open")
    raise ValueError("choose generation 1 through 4")


if __name__=="__main__":
    n = int(sys.argv[1])
    p = dict(items={},sha256={}) if n==1 else json.load(sys.stdin,object_pairs_hook=unique)
    print(dump(generation(n,p)))
