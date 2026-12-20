"""Finite reference checks; the arithmetic oracle is independent of word rules."""
from itertools import product
import unittest
import transform_language as tl

def sign(x):
    return (x > 0) - (x < 0)

# Independent truth-set reference for each letter.
REF = dict(zip("nlepgdqa", [set(), {-1}, {0}, {-1,0}, {1}, {-1,1}, {0,1}, {-1,0,1}]))
ATOMS = tuple("".join(w) for w in product("leg", repeat=3))


def numeric_word(v):
    return "".join({-1:"l",0:"e",1:"g"}[sign(x)] for x in v)


def numeric_rotate(v, f):
    lookup = dict(zip("XYZ", v))
    return tuple(lookup[c.upper()] * (-1 if c.islower() else 1) for c in f)


class LanguageTests(unittest.TestCase):
    def test_composition_exact_on_all_64_letter_pairs(self):
        # Three ordered values realize every weak order of three entities.
        for a,b in product(REF, repeat=2):
            w = {sign(x-z) for x,y,z in product(range(3), repeat=3)
                 if sign(x-y) in REF[a] and sign(y-z) in REF[b]}
            self.assertEqual(REF[tl.letter_compose(a,b)], w, (a,b))

    def test_meet_exact_on_all_64_letter_pairs(self):
        for a,b in product(REF, repeat=2):
            expected = REF[a] & REF[b]
            self.assertEqual(REF[tl.ALPHABET[tl.mask(a)&tl.mask(b)]], expected)
            expected_word = "nnn" if not expected else next(c for c,s in REF.items() if s==expected)+"ee"
            self.assertEqual(tl.meet(a+"ee", b+"ee"), expected_word)

    def test_rotation_against_numeric_vectors(self):
        for v in product((-1,0,1),repeat=3):
            for f in tl.frames():
                self.assertEqual(tl.rotate(numeric_word(v), f), numeric_word(numeric_rotate(v,f)))

    def test_rotation_group(self):
        fs = set(tl.frames())
        self.assertEqual(len(fs),24)
        for a,b in product(fs, repeat=2):
            c = tl.compose_frames(a,b)
            self.assertIn(c,fs)
            for v in ((1,0,0),(0,1,0),(0,0,1)):
                self.assertEqual(numeric_rotate(numeric_rotate(v,a),b),numeric_rotate(v,c))
        for f in fs:
            self.assertTrue(any(tl.compose_frames(f,g)=="XYZ" for g in fs))

    def test_composition_covariance_all_atomic_pairs(self):
        for a,b in product(ATOMS,repeat=2):
            for f in tl.frames():
                self.assertEqual(tl.rotate(tl.compose(a,b),f),
                                 tl.compose(tl.rotate(a,f),tl.rotate(b,f)))

    def test_reverse_and_empty(self):
        for w in map("".join,product(REF,repeat=3)):
            self.assertEqual(tl.reverse(tl.reverse(w)),tl.normalize(w))
            self.assertEqual(tl.compose("nnn",w),"nnn")
            self.assertEqual(tl.compose(w,"nnn"),"nnn")

    def test_geometric_orbits(self):
        remaining = set(ATOMS)
        orbit_sizes = []
        while remaining:
            w = next(iter(remaining))
            orbit = {tl.rotate(w,f) for f in tl.frames()}
            orbit_sizes.append(len(orbit))
            self.assertLessEqual(orbit, remaining)
            remaining -= orbit
        self.assertEqual(sorted(orbit_sizes), [1,6,8,12])

    def test_letter_associativity_and_converse(self):
        for a,b,c in product(REF,repeat=3):
            self.assertEqual(tl.letter_compose(tl.letter_compose(a,b),c),
                             tl.letter_compose(a,tl.letter_compose(b,c)))
        for a,b in product(REF,repeat=2):
            self.assertEqual(tl.negate(tl.letter_compose(a,b)),
                             tl.letter_compose(tl.negate(b),tl.negate(a)))

    def test_known_examples(self):
        self.assertEqual(tl.compose("lgg","leg"),"lgg")
        self.assertEqual(tl.compose("lee","gee"),"aee")
        self.assertEqual(tl.rotate("lgg","yXZ"),"llg")
        self.assertEqual(tl.reverse("lgg"),"gll")
        self.assertEqual(tl.meet("lee","gee"),"nnn")
        with self.assertRaises(ValueError):
            tl.rotate("leg","xYZ")
        with self.assertRaises(ValueError):
            tl.compose("zzz","leg")


if __name__ == "__main__":
    unittest.main()
