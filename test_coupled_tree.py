import unittest
import coupled_tree as c


class Coupled(unittest.TestCase):
    def test_all_states(self):
        runs = [c.Run(0), c.Run(9, -1, 2), c.Run(4, 0), c.Run(8)]
        rows = list(map(c.compile_run, runs))
        a = c.Tree(rows)
        b = c.Tree(list(map(c.expand, rows)), c.dense_join)
        for pos, r in enumerate([c.Run(3), c.Run(0), c.Run(10, -1), c.Run(9, 1, 2)]):
            for phase in c.PHASES:
                for x in range(c.N):
                    state = (*phase, x)
                    expected = c.direct(runs, state)
                    self.assertEqual(a.read(state), expected)
                    self.assertEqual(b.read(state), expected)
            runs[pos] = r
            self.assertEqual(a.replace(pos, c.compile_run(r)),
                             b.replace(pos, c.expand(c.compile_run(r))))
            self.assertEqual(c.expand(a.nodes[1]), b.nodes[1])

    def test_unchanged_endpoint_does_not_license_global_cutoff(self):
        start = (0, 0, 0, 0)
        other = (0, 0, 2, 0)
        t = c.Tree([c.compile_run(c.Run(0))])
        t.replace(0, c.compile_run(c.Run(40)))
        self.assertEqual(t.read(start), start)
        self.assertEqual(t.read(other), (2, 0, 1, 13))
        self.assertEqual(t.read(other), c.direct([c.Run(40)], other))

    def test_sustained_repair(self):
        cache = c.Prefix([c.Run(1)]*8, (3, 2, 1, 9))
        t = c.Tree([c.compile_run(c.Run(1))]*8)
        for i in range(64):
            run = c.Run(i % 11, i % 3 - 1, 1+i % 2)
            cache.replace(i % 8, run)
            t.replace(i % 8, c.compile_run(run))
            self.assertEqual(t.read(cache.states[0]), cache.states[-1])
            self.assertEqual(cache.states[-1], c.direct(cache.runs, cache.states[0]))

    def test_boundaries(self):
        with self.assertRaises(ValueError):
            c.Tree([])
        t = c.Tree([c.compile_run(c.Run(0))])
        with self.assertRaises(IndexError):
            t.replace(-1, ())
        self.assertEqual(t.replace(0, t.nodes[1]), 0)
