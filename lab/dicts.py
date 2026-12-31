from itertools import product
from checked_views.finite import check, factor, residual, traverse, subsets, Failure
from .replay import require


def run():
    line = {x:(x,) for x in range(8)}
    rings = {x:divmod(x,4) for x in line}
    cube = dict(zip(line,product(range(2),repeat=3)))
    data = {k:k[0] for k in line.values()}
    forward,back = factor(line,cube),factor(cube,line)
    moved = {forward[k]:v for k,v in data.items()}
    require({back[k]:v for k,v in moved.items()}==data)
    obs = lambda i:i%4
    ops = {"next":traverse(range(8),cyclic=True)}
    keep, = subsets(rings,obs,ops)
    phase = {x:tuple(k[j] for j in keep) for x,k in rings.items()}
    require(isinstance(factor(phase,line),Failure))
    print(check(phase,obs,ops).step((3,),"next"))
    ops["next"] = traverse(range(8),cyclic=False)
    extra = residual(phase,obs,ops)
    fixed = {x:k+(extra[x],) for x,k in phase.items()}
    require(len(set(fixed.values()))==8)
    print(check(fixed,obs,ops).step(fixed[7],"next"))


if __name__=="__main__":
    run()
