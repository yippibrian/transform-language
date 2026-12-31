import unittest
from .demo import example
from .model import Axis, Failure, Table, build


class Checks(unittest.TestCase):
    def test_reverse(self):
        self.assertIsInstance(example(), Failure)
        t = example(True)
        self.assertIsInstance(t, Table)
        self.assertEqual(t.step(("l",), "reverse"), (True, ("g",)))
        for k in t.observations:
            self.assertEqual(t.step(t.step(k,"reverse")[1],"reverse")[1], k)
        with self.assertRaises(KeyError):
            t.step(("l",),"compose")

    def test_loss_repair_and_legality(self):
        a = Axis("phase","cyclic")
        args = range(4), (a,), lambda x:(x%2,)
        move = {"tick":lambda x:(True,(x+1)%4)}
        self.assertIsInstance(build(*args,lambda x:x%2,move),Table)
        self.assertEqual(build(*args,lambda x:x,move).operation,"observe")
        bad = build(*args,lambda x:x%2,{"try":lambda x:(x==0,x)})
        self.assertEqual(bad.operation,"try")
        t = build(range(4),(a,Axis("lap","witness")),lambda x:divmod(x,2)[::-1],
                  lambda x:x,move)
        self.assertEqual(len(t.observations),4)

    def test_domain(self):
        a = Axis("i","index")
        with self.assertRaises(ValueError):
            build([0],(a,a),lambda x:(x,x),str,{})
        with self.assertRaises(ValueError):
            build([0],(a,),lambda x:(x,),str,{"next":lambda x:(True,1)})
