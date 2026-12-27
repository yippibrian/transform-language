import unittest
from .first_word import encode, phase, combine, word, read, join


class FirstWord(unittest.TestCase):
    def test_composition(self):
        states = [word([1]*i) for i in range(30)]
        self.assertEqual({phase(encode(w)) for w in states}, set(range(30)))
        for a in states:
            for b in states:
                c = combine(encode(a), encode(b))
                self.assertEqual(c, encode(join(a, b)))
                self.assertEqual(phase(c), read(word([1]*(a[2]+b[2])))[-1])

    def test_lost(self):
        a, b, c = [word([1]*i) for i in (0, 6, 30)]
        self.assertEqual(read(a)[:4], read(b)[:4])
        self.assertNotEqual(phase(encode(a)), phase(encode(b)))
        self.assertEqual(encode(a), encode(c))
        self.assertNotEqual(read(a)[4], read(c)[4])
