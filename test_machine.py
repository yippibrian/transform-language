import random
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bitrows import closure
from machine import create, query, edit, audit
from panels import CODE, CROSS, WORDS, combine, planar
from reference import expand
from verify import verify

STRAIGHT = [(0, 2), (1, 3)]


class Panels(unittest.TestCase):
    def test_finite(self):
        self.assertEqual(verify(closure), (675, 3375, [0, 1, 2]))
        self.assertEqual(verify(), (675, 3375, [0, 1, 2]))

    def test_controls(self):
        for flags in ([], ["-O"]):
            for mutation in ("lambda a,b,m: 0", "lambda a,b,m: combine(a,b,'join')"):
                code = f"from verify import verify,combine; verify({mutation})"
                proc = subprocess.run([sys.executable, *flags, "-c", code],
                                      cwd=Path(__file__).parent, capture_output=True, text=True)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("RuntimeError:", proc.stderr)

    def test_planar(self):
        a = CODE[0, 1, 0, 1]
        self.assertEqual(combine(a, a, "reverse_join"), CROSS)
        self.assertRaises(ValueError, planar, a, a, "reverse_join")
        self.assertRaises(ValueError, planar, CROSS, 0)
        self.assertRaises(ValueError, planar, CODE[0, 1, 1, 2], CODE[0, 1, 2, 0], "overlay")
        for bad in (-1, 15, 16, True, 1.0):
            self.assertRaises(ValueError, combine, bad, 0)
            self.assertRaises(ValueError, combine, 0, bad)

    def test_edits(self):
        rng = random.Random(846)
        for n in (1, 2, 8, 32):
            leaves = [STRAIGHT]*n
            seams = rng.choices(["join", "reverse_join"], k=n-1)
            db = sqlite3.connect(":memory:")
            self.addCleanup(db.close)
            create(db, leaves, seams)
            for rev in range(1, 101):
                i = rng.randrange(n)
                leaves[i] = [rng.sample(range(7), 2) for _ in range(rng.randrange(12))]
                stats = edit(db, i, leaves[i])
                self.assertLessEqual(stats["recomputed"], n.bit_length())
                self.assertEqual(query(db), (rev, expand(leaves, seams)))
            self.assertEqual(audit(db), [])

    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"tree"
            db = sqlite3.connect(path)
            create(db, [STRAIGHT]*8, ["join"]*7)
            stats = edit(db, 0, [(0, 4), (4, 2), (1, 3)])
            self.assertEqual(stats["recomputed"], 1)
            self.assertEqual(stats["cutoff"], 1)
            self.assertEqual(edit(db, 0, [])["recomputed"], 4)
            db.close()
            db = sqlite3.connect(path)
            self.addCleanup(db.close)
            self.assertEqual(query(db), (2, (0, 1, 2, 3)))
            self.assertEqual(query(db, 3)[1], (0, 1, 0, 1))
            with db:
                db.execute("UPDATE panel SET code=0 WHERE id=2")
            self.assertRaises(ValueError, audit, db)
            self.assertEqual(audit(db, True), [2])
            self.assertEqual(audit(db), [])
            self.assertEqual(query(db)[0], 3)

    def test_rollback(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        self.assertRaises(ValueError, create, db, [[], [], []], ["join"]*2)
        create(db, [STRAIGHT]*2, ["join"])
        self.assertRaises(ValueError, edit, db, 0, [], op=lambda *args: 15)
        self.assertRaises(IndexError, edit, db, -1, [])
        self.assertRaises(ValueError, edit, db, 0, [(-1, 2)])
        self.assertEqual(query(db), (0, (0, 1, 0, 1)))
        self.assertEqual(audit(db), [])
