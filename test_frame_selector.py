import unittest
from itertools import product
from random import Random
import frame_selector as f


class Frame(unittest.TestCase):
    def test_repair(self):
        rng = Random(412)
        def draw():
            return rng.randrange(-3, 4), rng.randrange(-15, 16)
        commands = [draw() for _ in range(16)]
        program = f.Program(commands)
        states = list(product(range(7), range(4), range(22), range(4)))
        for step in range(33):
            root = program.nodes[1]
            self.assertEqual(root, f.Program(commands).nodes[1])
            self.assertEqual([program.read(x) for x in states],
                             [f.replay(commands, x) for x in states])
            if step < 32:
                i = rng.randrange(16)
                commands[i] = draw()
                self.assertLessEqual(program.edit(i, commands[i]), 4)
                self.assertEqual(program.edit(i, commands[i]), 0)

    def test_order(self):
        a, b = f.action((1, 0)), f.action((2, 1))
        self.assertEqual(f.compose(a, f.IDENTITY), a)
        self.assertEqual(f.compose(f.IDENTITY, b), b)
        self.assertNotEqual(f.compose(a, b), f.compose(b, a))
        self.assertEqual(f.compose(f.compose(a,b),a), f.compose(a,f.compose(b,a)))
