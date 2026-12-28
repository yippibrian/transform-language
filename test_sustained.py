import unittest
import sustained as s
import json
from pathlib import Path


class Sustained(unittest.TestCase):
    def test_fit(self):
        maps = s.dense()
        report = json.loads(Path(__file__).with_name('sustained-results.json').read_text())
        self.assertEqual(json.loads(json.dumps(s.infer(maps)[3])),report['discovered'])
        self.assertEqual(list(s.discover(maps,True)),report['threshold'])
        with self.assertRaises(ValueError):
            s.fit([(0,0),(1,1),(2,3)],11)

    def test_feedback(self):
        maps = s.dense()
        learned = s.infer(maps)
        probes = s.plans()
        args = ([s.STATES[0],s.STATES[-1]], list(s.OPS)*8,
                [(i%16,i%84) for i in range(96)],probes,maps,learned)
        target = s.run('direct',*args)
        for mode in ('prefix','dense','supplied','learned'):
            trial = s.run(mode,*args)
            self.assertEqual(target[2:4],trial[2:4])
            if trial[4] is not None:
                self.assertEqual(trial[4],[s.ref.replay(target[3],x) for x in s.STATES])
