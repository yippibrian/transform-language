from itertools import combinations
import unittest
from diagnostic_partitions import frames, distinguish, role_probe, partition
from frame_selector import replay


class Diagnostics(unittest.TestCase):
    def test_discovery_and_loss(self):
        labels, laws, counts = frames()
        self.assertEqual(counts,[112,224])
        oracle = {}
        for state, label in labels.items():
            p,q,x,z = state
            self.assertEqual(oracle.setdefault((p,q,z,x%2),label),label)
            for cmd, law in laws.items():
                self.assertEqual(law[label],labels[replay([cmd],state)])
        self.assertEqual(len(oracle),224)
        self.assertEqual(frames(True)[2],[224,1120,2060,2464])

    def test_shortest(self):
        actions = {'next':lambda x:(x+1)%8}
        read = lambda x:x%4==0
        self.assertEqual(partition(range(8),actions,read)[2],[2,3,4])
        self.assertEqual(distinguish(1,2,actions,read),('next','next'))
        self.assertIsNone(distinguish(1,5,actions,read))
        self.assertEqual(distinguish(0,1,actions,read),())

    def test_roles(self):
        for restricted in (True,False):
            count = 0
            for triple in combinations(range(9),3):
                result = role_probe(triple,9,restricted)
                if result is None:
                    continue
                count += 1
                h, inverse, outputs = result
                self.assertEqual(len(outputs),3)
                for observed,(x,y,z) in outputs.items():
                    self.assertEqual(set(triple)-observed,{y})
                    t = (y+h)%9
                    self.assertEqual({x,t,z},observed)
                    self.assertEqual((x,(t+inverse)%9,z),(x,y,z))
            self.assertEqual(count,30 if restricted else 84)
