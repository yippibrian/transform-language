import unittest
from itertools import product
from typed_relations import (BOOL, truth, bool_op, bool_converse, bool_polarity,
                             SIG, CONVERSE, RULES, Node, Fact, reduce_path, Grant, authorize)

class TypedTests(unittest.TestCase):
    def test_truth_table_oracle(self):
        # Independent bit-index arithmetic, all masks and joint Boolean valuations.
        accept = lambda m,x,y: bool(m & (1 << (2*x+y)))
        for i,j in product(range(16), repeat=2):
            out = BOOL.index(bool_op(BOOL[i],BOOL[j],"compose"))
            inter = BOOL.index(bool_op(BOOL[i],BOOL[j],"meet"))
            for x,z in product(range(2),repeat=2):
                self.assertEqual(accept(out,x,z), any(accept(i,x,y) and accept(j,y,z) for y in range(2)))
                self.assertEqual(accept(inter,x,z),accept(i,x,z) and accept(j,x,z))
        for i in range(16):
            for x,y,u,v in product(range(2), repeat=4):
                self.assertEqual(accept(BOOL.index(bool_polarity(BOOL[i],u,v)),x,y),accept(i,x^u,y^v))
                self.assertEqual(accept(BOOL.index(bool_converse(BOOL[i])),x,y),accept(i,y,x))
        self.assertEqual(bool_polarity(bool_converse("l"),True,True),"l")

    def check_model(self, domain, nodes, holds):
        # Check every rewrite and converse under every supplied model.
        for a,b in product(nodes, repeat=2):
            for k,sig in SIG[domain].items():
                if sig == (a.kind,b.kind):
                    self.assertEqual(holds(k,a,b),holds(CONVERSE[domain][k],b,a))
        for a,b,c in product(nodes,repeat=3):
            for path,out in RULES[domain].items():
                x,y=path
                if (a.kind,b.kind)==SIG[domain][x] and (b.kind,c.kind)==SIG[domain][y]:
                    if holds(x,a,b) and holds(y,b,c):
                        receipt=reduce_path(Fact(domain,a,x,b),Fact(domain,b,y,c))
                        self.assertEqual(receipt.conclusion,Fact(domain,a,out,c))
                        self.assertTrue(holds(out,a,c),(domain,path,a,b,c))

    def test_logic_and_time_models(self):
        for domain,kind,values in [("logic","proposition",range(2)),("time","event",range(3))]:
            nodes=[Node(kind,str(i)) for i in range(3)]
            for state in product(values,repeat=3):
                def holds(k,a,b):
                    x,y=state[int(a.name)],state[int(b.name)]
                    return {"i":x<=y,"j":x>=y,"b":x<y,"a":x>y}[k]
                self.check_model(domain,nodes,holds)

    def test_set_models(self):
        nodes=[Node("set",str(i)) for i in range(3)]+[Node("item",str(i)) for i in range(3)]
        subsets=[{i for i in range(3) if m & (1<<i)} for m in range(8)]
        for sets in product(subsets,repeat=3):
            def holds(k,a,b):
                i,j=int(a.name),int(b.name)
                if k=="m": return i in sets[j]
                if k=="v": return j in sets[i]
                if k=="s": return sets[i]<=sets[j]
                if k=="u": return sets[i]>=sets[j]
                return not sets[i]&sets[j]
            self.check_model("set",nodes,holds)

    def test_kinship_and_causal_graphs(self):
        edges=[(i,j) for i,j in product(range(3),repeat=2) if i!=j]
        for m in range(64):
            graph={e for i,e in enumerate(edges) if m & (1<<i)}
            reach=set(graph)
            while True:
                more={(i,k) for i,j in reach for l,k in reach if j==l}
                if more<=reach: break
                reach|=more
            for domain,kind in [("kin","person"),("cause","event")]:
                nodes=[Node(kind,str(i)) for i in range(3)]
                def holds(k,a,b):
                    i,j=int(a.name),int(b.name)
                    return {
                        "p":(i,j) in graph,"c":(j,i) in graph,"g":any((i,k) in graph and (k,j) in graph for k in range(3)),
                        "h":any((j,k) in graph and (k,i) in graph for k in range(3)),
                        "s":any((k,i) in graph and (k,j) in graph for k in range(3)),
                        "k":any((i,k) in graph and (j,k) in graph for k in range(3))
                    }[k] if domain=="kin" else {"c":(i,j) in graph,"r":(i,j) in reach,"u":(j,i) in graph,"v":(j,i) in reach}[k]
                self.check_model(domain,nodes,holds)

    def test_unlicensed_and_types(self):
        a,b,c=[Node("event",n) for n in "ABC"]
        self.assertIsNone(reduce_path(Fact("time",a,"b",b),Fact("time",b,"a",c)).conclusion)
        self.assertEqual(reduce_path(Fact("cause",a,"c",b),Fact("cause",b,"c",c)).conclusion.letter,"r")
        with self.assertRaises(ValueError):
            reduce_path(Fact("time",a,"b",b),Fact("cause",b,"c",c))
        with self.assertRaises(ValueError):
            reduce_path(Fact("time",a,"b",b),Fact("time",c,"b",a))
        with self.assertRaises(ValueError):
            Fact("set",Node("person","X"),"m",Node("set","Y"))

    def test_delegation_1280_cases(self):
        rights=[frozenset(r for i,r in enumerate(("read","write")) if m & (1<<i)) for m in range(4)]
        for parent,child,can,now,rev,right in product(rights,rights,(False,True),range(5),range(4),("read","write")):
            g=Grant("P","owner","A",parent,0,4,can)
            h=Grant("C","A","B",child,1,3,False)
            revoked={x for i,x in enumerate(("P","C")) if rev & (1<<i)}
            expected=can and 1<=now<3 and not revoked and child<=parent and right in child
            self.assertEqual(authorize([g,h],"P","owner","B",right,now,revoked).permitted,expected)

    def test_delegation_negative_controls(self):
        p=Grant("P","owner","A",frozenset({"r"}),0,8,True)
        cases=[
            (Grant("C","B","Z",frozenset({"r"}),1,7), "disconnected"),
            (Grant("C","A","Z",frozenset({"r","w"}),1,7), "scope-escalation"),
            (Grant("C","A","Z",frozenset({"r"}),-1,7), "time-escalation"),
            (Grant("P","A","Z",frozenset({"r"}),1,7), "duplicate-grant-id"),
        ]
        for g,why in cases:
            self.assertEqual(authorize([p,g],"P","owner","Z","r",2).status,why)
        self.assertEqual(authorize([p],"Q","owner","A","r",2).status,"untrusted-root")

if __name__=="__main__":
    unittest.main()
