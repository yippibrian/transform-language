import unittest
from .construct import Axis, View, traverse, use
from .model import Failure


class Construction(unittest.TestCase):
    def setUp(self):
        self.line = View(range(8),(Axis('position','linear'),),lambda i:(i,))
        self.phase = self.line.compose((Axis('phase','cyclic'),),lambda k:(k[0]%4,))

    def test_boundary_and_repair(self):
        obs = lambda x:x%4
        step = lambda wrap: {'next':traverse(range(8),cyclic=wrap)}
        self.assertEqual(self.phase.check(obs,step(True)).step((3,),'next'),(True,(0,)))
        self.assertIsInstance(self.phase.check(obs,step(False)),Failure)
        fixed = self.phase.refine(Axis('end','residual'),obs,step(False))
        self.assertEqual(len(fixed.inverse()),8)
        self.assertIs(fixed.refine(Axis('extra','unused'),obs,step(False)),fixed)
        self.assertEqual(fixed.project('phase'),self.phase)
        self.assertEqual(self.phase.extend(Axis('lap','witness'),lambda i:i//4).codes,fixed.codes)

    def test_laws(self):
        x,y = Axis('x','row'),Axis('y','column')
        grid = self.line.reshape((x,2),(y,4))
        self.assertEqual(grid.inverse()[(1,2)],6)
        t = grid.check(lambda i:i,{'next':traverse(range(8),cyclic=True)})
        self.assertEqual(use(t,'next')((0,3)),(True,(1,0)))
        with self.assertRaises(KeyError):
            use(t,'diagonal')
        with self.assertRaises(ValueError):
            self.phase.inverse()
        with self.assertRaises(ValueError):
            self.phase.reshape((x,8))
        with self.assertRaises(ValueError):
            grid.reshape((x,8),route=[(0,)]*8)
        with self.assertRaises(ValueError):
            grid.project('x','x')
        with self.assertRaises(ValueError):
            grid.refine(x,str,{'bad':lambda i:(True,8)})

    def test_against_independent_traces(self):
        # All deterministic three-state maps with a Boolean return per state.
        from itertools import product
        coarse = View(range(3),(Axis("one","constant"),),lambda x:(0,))
        for f in product(range(3),repeat=3):
            for flags in product((0,1),repeat=3):
                action = lambda x:(flags[x],f[x])
                obs = lambda x:x==0
                fixed = coarse.refine(Axis("step","trace"),obs,{"f":action})
                def trace(x):
                    out = []
                    for _ in range(10):  # more than the nine possible pairs
                        out.append((obs(x),flags[x]))
                        x = f[x]
                    return out
                for i,j in product(range(3),repeat=2):
                    self.assertEqual(fixed.codes[i]==fixed.codes[j],trace(i)==trace(j))


class JointViews(unittest.TestCase):
    def test_derived_and_split(self):
        phase = View(range(6), (Axis('phase', 'cyclic'),), lambda x: (x % 3,))
        calls = []
        def flag(key):
            calls.append(key)
            return key[0] == 0
        derived = phase.derive(Axis('start', 'flag'), flag)
        self.assertEqual(calls, [(0,), (1,), (2,)])
        self.assertEqual(phase.factor(derived)[(0,)], (0, True))
        lap = View(reversed(range(6)), (Axis('lap', 'count'),), lambda x: (x // 3,))
        joined = phase.join(lap)
        self.assertEqual(joined.inverse()[(1, 1)], 4)
        self.assertIsInstance(phase.factor(joined), Failure)
        self.assertEqual(joined.project('phase').codes, phase.codes)
        self.assertEqual(joined.project('lap').codes, lap.codes)
        self.assertEqual(joined.check(lambda x: x, {}).observations[(2, 1)], 5)
        with self.assertRaises(ValueError):
            phase.join(phase)
        with self.assertRaises(ValueError):
            phase.join(View([0], lap.axes, lambda x: (x,)))
