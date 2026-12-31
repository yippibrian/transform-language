from fractions import Fraction
from itertools import product
import unittest
from .algebra import Tower
from .construct import Axis, View, labels, orbit, transport, use
from .instrument import geometric_demo, layouts, recurrence, rotation, signal
from .model import Failure


class Instrument(unittest.TestCase):
    def test_rotation_and_payloads(self):
        turns = rotation()
        line,ring,grid,cube = layouts(turns)
        for i in range(8):
            self.assertEqual(use(turns,"turn")((i,)),(True,((i+1)%8,)))
        for w in product("01",repeat=8):
            raw = dict(zip(line.codes.values(),w))
            data = raw
            for a,b in ((line,ring),(ring,grid),(grid,cube)):
                data = transport(data,a,b)
            self.assertEqual(transport(data,cube,line),raw)
            direct = sum(w[i]!=w[i-1] for i in range(8))
            total = 0
            for key,p in cube.codes.items():
                q = cube.codes[turns.step(key,"turn")[1]]
                self.assertEqual(sum(x!=y for x,y in zip(p,q)),1)
                total += data[p]!=data[q]
            self.assertEqual(total,direct)
        result = geometric_demo(turns)
        self.assertEqual((result["native cuts"],result["route cuts"]),(3,2))
        self.assertFalse(result["open"][0])
        self.assertEqual(result["wrap"],(True,(0,0,0)))
        self.assertEqual(result["two"],((True,True),cube.codes[(1,)]))
        with self.assertRaises(ValueError):
            transport({},line,cube)
        with self.assertRaises(ValueError):
            transport(raw,line,cube.project("x"))

    def test_recurrence(self):
        for linear in (1,2,3):
            a,b = 0,1
            seq = recurrence(65,linear)
            for k in seq.codes.values():
                self.assertEqual(k[1],a)
                a,b = b,a+b*linear
        with self.assertRaises(ValueError):
            orbit(1,lambda x:-x,3)

    def test_existing_root(self):
        r,a = Tower().radical("sqrt2",2)
        r,i = r.extend("i",-1)
        u = r.mul(r.mul(a,Fraction(1,2)),r.add(1,i))
        self.assertEqual(r.mul(u,u),r.lift(i))
        same,value = r.root("u",i,witness=u)
        self.assertIs(same,r)
        self.assertEqual(value,u)
        with self.assertRaises(ValueError):
            r.root("u",i,witness=a)
        self.assertEqual(r.rank,4)

    def test_signal(self):
        bad,auto,named,obs,actions = signal()
        self.assertIsInstance(bad,Failure)
        self.assertEqual(labels(auto.codes.values()),labels(named.codes.values()))
        forward,back = auto.factor(named),named.factor(auto)
        self.assertEqual({k:back[forward[k]] for k in forward},{k:k for k in forward})
        first = auto.extend(Axis("first","sample"),lambda x:x[0])
        self.assertIsInstance(auto.factor(first),Failure)
        self.assertEqual(auto.compose(named.axes,forward.__getitem__),named)
        table = auto.check(obs,actions)
        self.assertEqual(len(table.observations),102)
        for x,k in auto.codes.items():
            self.assertEqual(table.step(k,"offset"),(obs([i+1 for i in x]),k))
        actions["square"] = lambda x:(sum(i**4 for i in x),x)
        self.assertIsInstance(named.check(obs,actions),Failure)
        more = named.refine(Axis("fourth","residual"),obs,actions)
        self.assertGreater(len(more.check(obs,actions).observations),102)

    def test_reuse_without_source(self):
        t = rotation()
        phase = View(t.observations,(Axis("parity","mod 2"),),lambda k:(k[0]%2,))
        carry = phase.check(lambda k:k[0]%2,{"turn":use(t,"turn")})
        self.assertEqual(carry.step((1,),"turn"),(True,(0,)))
        self.assertIsInstance(phase.check(t.observations.__getitem__,{"turn":use(t,"turn")}),Failure)

    def test_all_levels(self):
        for level in range(3):
            t = rotation(level)
            n = 4 << level
            self.assertEqual(len(t.observations),n)
            for i in range(n):
                self.assertEqual(t.step((i,),"turn"),(True,((i+1)%n,)))
