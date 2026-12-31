from checked_views import Axis, View, projections, transport, traverse, Failure
from .replay import require


def run():
    line = View(range(8),(Axis("n","succession"),),lambda x:(x,))
    rings = line.reshape((Axis("radius","distance"),2),(Axis("angle","cyclic"),4))
    cube = rings.reshape(*[(Axis(a,"space"),2) for a in "xyz"])
    data = {k:k[0] for k in line.codes.values()}
    require(transport(transport(data,line,cube),cube,line)==data)
    obs = lambda i:i%4
    ops = {"next":traverse(range(8),cyclic=True)}
    phase, = projections(rings,obs,ops)
    require(isinstance(phase.factor(line),Failure))
    print(phase.check(obs,ops).step((3,),"next"))
    ops["next"] = traverse(range(8),cyclic=False)
    fixed = phase.refine(Axis("end","context"),obs,ops)
    require(len(fixed.inverse())==8)
    print(fixed.check(obs,ops).step(fixed.codes[7],"next"))


if __name__=="__main__":
    run()
