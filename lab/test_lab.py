import itertools
import json
import unittest
from fractions import Fraction
from checked_views import Tower, remod, Failure
from checked_views.finite import distinguish, symmetry, residual, check, factor, traverse
from followup import atlas
from .catalog import manifest
from .example import generation, clock
from .replay import append, capability, digest, dump, replay

EMPTY = dict(items={},sha256={})


class Lab(unittest.TestCase):
    def test_all_small(self):
        codes = dict.fromkeys(range(3),(0,))
        for step in itertools.product(codes,repeat=3):
            actions = {"go":lambda i:(0,step[i])}
            for obs in itertools.product(range(2),repeat=3):
                extra = residual(codes,obs.__getitem__,actions)
                fixed = {x:(extra.get(x,0),) for x in codes}
                self.assertNotIsInstance(check(fixed,obs.__getitem__,actions),Failure)
                for x,y in itertools.product(codes,repeat=2):
                    path = distinguish(codes,obs.__getitem__,actions,x,y)
                    self.assertEqual(path is None,fixed[x]==fixed[y])

    def test_shortest(self):
        codes = dict.fromkeys(range(4),(0,))
        actions = dict(first=lambda i:(0,[2,3,2,3][i]),second=lambda i:(0,i%2*2))
        obs = lambda x:x==2
        self.assertEqual(distinguish(codes,obs,actions,0,1),("first",))
        actions = dict(first=lambda i:(0,[2,3,2,3][i]),late=lambda i:(i==2,i),
                       now=lambda i:(0,2 if i==1 else 0))
        self.assertEqual(distinguish(codes,lambda i:False,actions,0,1),
                         ("first","late"))
        actions["first"] = lambda i:(0,2 if i==1 else 0)
        actions["now"] = lambda i:(0,3 if i==1 else 0)
        self.assertEqual(distinguish(codes,lambda i:i==3,actions,0,1),("now",))

    def test_symmetry(self):
        codes = {i:(i%2,) for i in range(4)}
        perm = {i:(i+2)%4 for i in codes}
        for wrap in (True,False):
            self.assertEqual(symmetry(codes,lambda i:i%2,dict(go=traverse(codes,cyclic=wrap)),perm),wrap)
        self.assertIsInstance(factor(codes,{i:(i,) for i in codes}),Failure)

    def test_mod(self):
        r,i = Tower().root("i",-1)
        r,u = r.root("u",i)
        for m in (2,5,9):
            z = remod(r,u,m)
            self.assertEqual(z*z,remod(r,i,m))
            self.assertEqual(z*z+z,remod(r,r.add(u,i),m))
        with self.assertRaises(ValueError):
            remod(r,Fraction(1,3),9)
        with self.assertRaises(ValueError):
            remod(r,u,3)*remod(r,u,7)

    def test_atlas(self):
        for p in (3,5,7,11,13):
            for d in atlas.CLASSES:
                self.assertEqual(atlas.character(d,p),sum((x*x-d)%p==0 for x in range(p))-1)
        self.assertEqual(atlas.character(5,2),-1)
        with self.assertRaises(ValueError):
            atlas.character(5,9)

    def test_inherit(self):
        p = EMPTY
        for n in range(1,5):
            q = json.loads(dump(generation(n,p)))
            self.assertTrue(p["items"].items()<=q["items"].items())
            p = q
        self.assertEqual(capability(p,"skip").step((2,),"two"),((1,1),(1,)))
        self.assertEqual(len(capability(p,"fixed").observations),6)
        self.assertEqual(replay(p)["open"][-1]["trace"],["tick"])
        with self.assertRaises(ValueError):
            capability(p,"open")
        self.assertEqual(len(manifest(p)["capabilities"]),6)
        corrected = append(EMPTY,"base",clock(offset=1))
        for k in p:
            p[k].update(corrected[k])
        with self.assertRaisesRegex(ValueError,"stale"):
            replay(p)
        for n in (2,3,4):
            corrected = generation(n,corrected)
        self.assertEqual(capability(corrected,"skip").observations[(0,)],1)

    def test_rules(self):
        from .replay import apply, procedure
        from checked_views.finite import subsets
        p = generation(2,generation(1,EMPTY))
        dims,codes,answers,actions,_ = replay(p)["grid"]
        self.assertEqual(list(subsets(codes,answers.__getitem__,actions)),[(1,)])
        steps = json.loads(dump(procedure(p,"dial")))
        q = append(EMPTY,"new",clock(False))
        q = apply(q,"new",["layout","trial"],steps)
        _,codes,answers,actions,report = replay(q)["trial"]
        self.assertFalse(report["valid"])
        self.assertEqual(distinguish(codes,answers.__getitem__,actions,0,3),("tick",)*3)
        self.assertEqual(list(subsets(codes,answers.__getitem__,actions)),[])

    def test_invalid(self):
        p = generation(1,EMPTY)
        for op,args in [("project",["bad"]),("reshape",[["x","axis",5]]),
                        ("sequence",["both","tick","missing"]),("refine",["position","x"])]:
            with self.assertRaises(ValueError):
                append(p,"bad",dict(op=op,args=args),"base")
        doc = json.loads(p["items"]["base"])
        doc["report"]["classes"]=1
        p["items"]["base"]=dump(doc)
        with self.assertRaises(ValueError):
            replay(p)
        p["sha256"]["base"]=digest(dump(doc))
        with self.assertRaisesRegex(ValueError,"disagreement"):
            replay(p)


class CrossChecks(unittest.TestCase):
    def test_dependent_operations(self):
        from checked_views.finite import subsets
        codes = {i:(i&1,i>>1) for i in range(4)}
        obs = lambda i:i.bit_count()
        actions = {"finish":lambda i:(bool(i&1),i|2 if i&1 else i)}
        self.assertEqual(list(subsets(codes,obs,actions)),[(0,1)])
        counts = {i:(obs(i),) for i in codes}
        self.assertEqual(distinguish(counts,obs,actions,1,2),("finish",))
        self.assertIsInstance(check(counts,obs,actions),Failure)

    def test_general_rule(self):
        r,t = Tower().extend("t",Fraction(2,3),1)
        for m in (4,5,7,8):
            x = remod(r,t,m)
            self.assertEqual(x*x,x+remod(r,Fraction(2,3),m))
            for j in range(5):
                for k in range(5):
                    a,b = r.add(t,j),r.add(t,k)
                    self.assertEqual(remod(r,r.mul(a,b),m),remod(r,a,m)*remod(r,b,m))

    def test_closure(self):
        source = clock()
        source["actions"]["tick"][0] = [1,6]
        with self.assertRaises(ValueError):
            append(EMPTY,"bad",source)
        p = generation(2,generation(1,EMPTY))
        for k in p:
            del p[k]["base"]
        with self.assertRaises(ValueError):
            replay(p)

    def test_atlas_tower(self):
        for mask in range(1,8):
            d = atlas.representative(mask)
            r,t = Tower().root("t",d)
            for p in (3,5,7):
                z = remod(r,t,p)
                self.assertEqual(z*z,remod(r,d,p))
                self.assertEqual(atlas.character(d,p),sum(
                    remod(r,x*x,p)==z*z for x in range(p))-1)


class Relabel(unittest.TestCase):
    def test_all_positions(self):
        from .relabel import compare

        for names in itertools.permutations((None, 0, "", (), "stop"), 3):
            self.assertIsNone(compare(names))
            mismatch = compare(names, faulty=True)
            if None in names[:2]:
                self.assertEqual(mismatch[0], names.index(None))
            else:
                self.assertIsNone(mismatch)

    def test_aliases(self):
        from .relabel import compare

        for names in [(None, None, "end"), (False, 0, "end"), (1, True, None)]:
            with self.assertRaises(ValueError):
                compare(names)

    def test_none_witness(self):
        codes = {None: (0,), "x": (0,), "y": (1,)}
        moves = {None: "x", "x": "y", "y": "y"}
        actions = {"next": lambda s: (None, moves[s])}
        collision = check(codes, codes.get, actions)
        self.assertIsInstance(collision, Failure)
        self.assertIsNone(collision.left)
        self.assertEqual(collision.right, "x")
        self.assertEqual(distinguish(codes, codes.get, actions, None, "x"), ("next",))


if __name__=="__main__":
    unittest.main()
