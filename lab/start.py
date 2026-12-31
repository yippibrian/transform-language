"""Run with python3 -m lab.start."""
from checked_views import Tower, remod, traverse, orbit, symmetry
from checked_views.finite import subsets, distinguish
from followup.atlas import character, scaled_product, representative
from .replay import require


def explore():
    ring,i = Tower().root("i",-1)
    ring,u = ring.root("u",i)
    points = orbit(ring.lift(1),lambda z:ring.mul(z,u),8)
    require(ring.mul(points[-1],u)==points[0])
    z = remod(ring,u,7)
    require(z*z==remod(ring,i,7))
    scale,mask = scaled_product(2,4)
    print("scale and character",scale,character(representative(mask),7))
    codes = {j:divmod(j,4) for j in range(len(points))}
    turn = {j:(j+4)%8 for j in codes}
    obs = lambda j:j%4
    for wrap in (True,False):
        actions = {"next":traverse(codes,cyclic=wrap)}
        print("wrap",wrap,"symmetry",symmetry(codes,obs,actions,turn))
        print("sufficient",list(subsets(codes,obs,actions)))
        spoke = {x:(a,) for x,(r,a) in codes.items()}
        print("trace",distinguish(spoke,obs,actions,0,4))


if __name__=="__main__":
    explore()
