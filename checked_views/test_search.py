import unittest
from . import Axis, View, projections, traverse, transport, Failure


class Search(unittest.TestCase):
    def test_radial(self):
        line = View(range(8),(Axis('n','succession'),),lambda x:(x,))
        radial = line.reshape((Axis('r','distance'),2),(Axis('a','cyclic'),4))
        cube = radial.reshape(*[(Axis(a,'space'),2) for a in 'xyz'])
        payload = {k:k for k in line.codes.values()}
        self.assertEqual(transport(transport(payload,line,cube),cube,line),payload)
        actions = {'step':traverse(line.codes,cyclic=True)}
        phase, = projections(radial,lambda x:x%4,actions)
        self.assertEqual(phase,radial.project('a'))
        self.assertIsInstance(phase.factor(line),Failure)
        actions['step'] = traverse(line.codes,cyclic=False)
        self.assertEqual(phase.distinguish(0,4,lambda x:x%4,actions),('step',)*4)
        both, = projections(radial,lambda x:x%4,actions)
        self.assertEqual(both,radial)
