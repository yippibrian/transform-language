from itertools import product
from collections import Counter
# quadrant alphabet clockwise: NW=0, NE=1, SE=2, SW=3.
# A clockwise physical rotation transforms each quadrant digit q to q+1.
def paths(d): return list(product(range(4),repeat=d))
def rotate(p,r): return tuple((q+r)%4 for q in p)
def contained(p,region): return p[:len(region)]==region
class Frames:
    def __init__(self,d): self.d=d; self.tags={}; self.reads=0; self.writes=0
    def resolve(self,logical):
        # representation: physical subtree orientation tags
        p=(); r=0
        for q in logical:
            r=(r+self.tags.get(p,0))%4; self.reads+=1
            p+=((q-r)%4,)
        return p
    def turn(self,logical,r=1,scope=()):
        p=self.resolve(logical)
        if not contained(p,scope): return False
        self.tags[p]=(self.tags.get(p,0)+r)%4; self.writes+=1
        return True
def eager_turn(mapping,p,r=1):
    out=mapping.copy()
    for x in mapping:
        if contained(x,p):
            out[p+rotate(x[len(p):],r)]=mapping[x]
    return out
def verify(f,e):
    assert all(f.resolve(q)==p for q,p in e.items())
# Exhaust every single root/child/leaf-parent rotation and every two-operation
# sequence on a 4x4 grid. Each target region is a proper square of >=4 cells.
ops=[(p,r) for k in range(2) for p in paths(k) for r in (1,2,3)]
leaves=paths(2); initial={p:p for p in leaves}
for (p,r),(q,s) in product(ops,repeat=2):
    f=Frames(2); assert f.turn(p,r); e=eager_turn(initial,p,r); verify(f,e)
    assert f.turn(q,s); e=eager_turn(e,q,s); verify(f,e)
    # Every physical quadrant or root scope checked against actual payloads.
    for scope in [()]+paths(1):
        for target,_ in ops:
            touched={v for k,v in e.items() if contained(k,target)}
            allowed=all(contained(v,scope) for v in touched)
            assert contained(f.resolve(target),scope)==allowed
print("4x4: all",len(ops)**2,"two-rotation sequences; 16875 scope checks")
# Explicit 8x8 recursive example, including a root frame rotation and a
# child operation whose authorization depends on the current view.
f=Frames(3); e={p:p for p in paths(3)}
for p,r in [((),1),((1,),1),((1,2),3),((3,),2), ((),3)]:
    assert f.turn(p,r); e=eager_turn(e,p,r); verify(f,e)
# Fixed scope NW physical: after a clockwise root turn, logical NE is physical NW.
f=Frames(3); assert f.turn(())
assert f.resolve((1,))==(0,)
assert f.turn((1,),scope=(0,))
assert not f.turn((0,),scope=(0,))
assert f.writes==2
print("8x8: fixed physical NW scope permits logical NE after root turn, blocks logical NW")
# Count updates for 1024x1024 root and quadrant; no wall-clock benchmark.
for depth in (0,1,5,9):
    side=2**(10-depth)
    print("side",side,"eager cells moved",side**2,"tag writes",1,"address reads",depth)
