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

    def test_role_input_validation(self):
        for visible, size in (((1,2,3,3),9), ((1,2,2),9),
                              ((1,2,3.0),9), ((1,2,9),9), ((1,2,3),9.0)):
            with self.assertRaises(ValueError):
                role_probe(visible,size,False)
        self.assertEqual(role_probe(iter((1,2,3)),9,False),
                         role_probe((1,2,3),9,False))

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


class FiniteContracts(unittest.TestCase):
    def test_existing_frame_quotient(self):
        from itertools import product
        from diagnostic_partitions import FiniteContract
        states = tuple(product(range(7), range(4), range(22), range(4)))
        actions = {c: (lambda x, c=c: replay([c], x)) for c in [(1,0),(2,1)]}
        read = lambda s: (s[0], s[1], s[3])
        contract = FiniteContract(states, actions, read)
        self.assertEqual(contract.quotient(), frames())
        self.assertIsNone(contract.check_projection(
            lambda s: (s[0], s[1], s[2]%2, s[3])))
        witness = contract.check_observations(read)
        self.assertEqual(len(witness.word), 1)
        self.assertEqual(read(witness.left), read(witness.right))
        self.assertNotEqual(*witness.outcomes)

    def test_o027_clocked_endpoint(self):
        from clocked_composition import Segment, compile_program, compose_affine
        from diagnostic_partitions import FiniteContract
        initial = [(compile_program((Segment(p, 1, 7),), "affine")[0], p)
                   for p in (4, 5)]

        def tick(state):
            affine, phase = state
            return compose_affine(affine, (7, 6-phase)), (phase+1)%7

        # Closed reachable population, rather than only the two seed states.
        states = dict.fromkeys(initial)
        pending = list(initial)
        while pending:
            successor = tick(pending.pop())
            if successor not in states:
                states[successor] = None
                pending.append(successor)
        contract = FiniteContract(states, {"tick": tick}, lambda s: s[0][1])
        a, b = initial
        self.assertEqual(a[0], (17, 9))
        self.assertEqual(a[0], b[0])
        witness = contract.distinguish(a, b)
        self.assertEqual(witness.word, ("tick",))
        self.assertEqual(witness.outcomes, (21, 20))
        self.assertIsNotNone(contract.check_observations(lambda s: s[0]))
        self.assertIsNone(contract.check_projection(lambda s: s))

    def test_boundary_alphabet_and_both_arguments(self):
        from panels import WORDS, combine
        from diagnostic_partitions import FiniteContract
        def read(i):
            a, b, c, d = WORDS[i]
            return a == c and b == d
        join = lambda a, b: combine(a, b, "join")
        overlay = lambda a, b: combine(a, b, "overlay")
        contract = FiniteContract(range(15), {}, read, binary={"join": join})
        self.assertEqual(contract.quotient()[2][-1], 12)
        extended = FiniteContract(range(15), {}, read,
                                  binary={"join": join, "overlay": overlay})
        self.assertEqual(extended.quotient()[2][-1], 15)
        self.assertIsNone(extended.check_projection(lambda x: x))
        self.assertIsNotNone(extended.check_observations(read))
        self.assertEqual(len(contract.transitions), 30)

    def test_partial_operations_and_named_correction(self):
        from diagnostic_partitions import FiniteContract, UNDEFINED
        # The two occurrences have identical displayed values but different locations.
        states = ((2,2,0), (2,2,1), (5,2,0), (2,5,1))
        def correct(s):
            a,b,location = s
            if (a,b) != (2,2):
                return UNDEFINED
            return (5,2,0) if location == 0 else (2,5,1)
        contract = FiniteContract(states, {"correct-original": correct}, lambda s: s[:2])
        witness = contract.check_observations(lambda s: s[:2])
        self.assertEqual(witness.word, ("correct-original",))
        self.assertEqual(witness.outcomes, ((5,2),(2,5)))
        self.assertIsNone(contract.check_projection(lambda s: s))
        partial = FiniteContract((0,1), {"probe": lambda x: 0 if x == 0 else UNDEFINED},
                                 lambda x: 0)
        witness = partial.check_observations(lambda x: 0)
        self.assertEqual(witness.kind, "definedness")
        self.assertEqual(witness.word, ("probe",))
        self.assertEqual(witness.outcomes, (0, UNDEFINED))
        labels, laws, history = partial.quotient()
        self.assertEqual(history, [1,2])
        self.assertIs(laws["probe"][labels[1]], UNDEFINED)

    def test_observational_sufficiency_is_not_congruence(self):
        from diagnostic_partitions import FiniteContract
        contract = FiniteContract(range(3), {"step": lambda x: (x+1)%3}, lambda x: 0)
        projection = lambda x: x == 2
        self.assertIsNone(contract.check_observations(projection))
        self.assertEqual(contract.check_projection(projection).kind, "projection")

    def test_invalid_model(self):
        from diagnostic_partitions import FiniteContract, UNDEFINED
        for states in ((), (1,1), (UNDEFINED,)):
            with self.assertRaises(ValueError):
                FiniteContract(states, {}, lambda x: x)
        with self.assertRaises(ValueError):
            FiniteContract((0,), {"bad": lambda x: 1}, lambda x: x)

    def test_bounded_width_two_distance_join(self):
        """Closed family with distances 0,1,2 or saturated infinity (=3)."""
        from diagnostic_partitions import FiniteContract
        from itertools import product

        def closure(n, edges):
            matrix = [[0 if i == j else 3 for j in range(n)] for i in range(n)]
            for i,j,w in edges:
                matrix[i][j] = matrix[j][i] = min(matrix[i][j],w)
            for k,i,j in product(range(n), repeat=3):
                matrix[i][j] = min(matrix[i][j], matrix[i][k]+matrix[k][j])
            return tuple(tuple(row) for row in matrix)

        def edges(matrix, offset=0):
            return [(i+offset,j+offset,matrix[i][j])
                    for i in range(4) for j in range(i+1,4)]

        def join(a,b):
            matrix = closure(6, edges(a)+edges(b,2))
            outer = (0,1,4,5)
            return tuple(tuple(matrix[i][j] for j in outer) for i in outer)

        def cross(matrix):
            return tuple(matrix[i][j] for i in (0,1) for j in (2,3))

        seeds = [closure(4, e) for e in (
            [], [(0,2,0),(1,3,0)], [(0,3,0),(1,2,0)],
            [(0,2,1)], [(0,2,1),(0,1,2)],
            [(0,1,1)], [(2,3,1)])]
        # Close this specified population under join, not all weighted tiles.
        states = dict.fromkeys(seeds)
        table = {}
        while True:
            old = tuple(states)
            for a,b in product(old, repeat=2):
                if (a,b) not in table:
                    table[a,b] = join(a,b)
                states.setdefault(table[a,b], None)
            if len(states) == len(old):
                break
            self.assertLess(len(states), 150)
        contract = FiniteContract(states, {}, cross,
                                  binary={"join": lambda a,b: table[a,b]})
        self.assertGreater(len(states), len({cross(s) for s in states}))
        self.assertIsNone(contract.check_projection(cross))
        self.assertIsNone(contract.check_observations(cross))
        self.assertEqual(contract.quotient()[2][-1],len({cross(s) for s in states}))
        # Check against the independent min-plus expression for every pair.
        for (a,b), c in table.items():
            expect = tuple(min(3,*(a[i][k]+b[k-2][j] for k in (2,3)))
                           for i in (0,1) for j in (2,3))
            self.assertEqual(cross(c),expect)

    def test_boundary_partition_against_pair_marking_oracle(self):
        """Independent explicit graph operations and pair-table marking."""
        from itertools import product
        from panels import WORDS, CODE, combine
        from reference import expand
        from diagnostic_partitions import FiniteContract

        def edges(word):
            return [(i,j) for i,j in combinations(range(4),2)
                    if word[i] == word[j]]

        def read(i):
            a,b,c,d = WORDS[i]
            return a == c and b == d

        states = tuple(range(15))
        for modes in (("join",), ("join","overlay")):
            tables = {m: {(a,b): CODE[expand(
                [edges(WORDS[a]), edges(WORDS[b])], [m])]
                for a,b in product(states, repeat=2)} for m in modes}
            operations = {m: lambda a,b,m=m: combine(a,b,m) for m in modes}
            contract = FiniteContract(states, {}, read, binary=operations)
            labels, _, _ = contract.quotient()
            pairs = tuple(product(states, repeat=2))
            marked = {p: 0 for p in pairs if read(p[0]) != read(p[1])}
            depth = 0
            while True:
                more = {}
                for a,b in pairs:
                    if (a,b) in marked:
                        continue
                    if any((t[a,c],t[b,c]) in marked or
                           (t[c,a],t[c,b]) in marked
                           for t in tables.values() for c in states):
                        more[a,b] = depth+1
                if not more:
                    break
                depth += 1
                marked.update(more)
            for a,b in pairs:
                with self.subTest(modes=modes, pair=(a,b)):
                    witness = contract.distinguish(a,b)
                    self.assertEqual(labels[a] != labels[b], (a,b) in marked)
                    if (a,b) not in marked:
                        self.assertIsNone(witness)
                    else:
                        self.assertEqual(len(witness.word), marked[a,b])
                        for _,m,side,c in witness.word:
                            table = tables[m]
                            a,b = ((table[a,c],table[b,c]) if side == "left"
                                   else (table[c,a],table[c,b]))
                        self.assertNotEqual(read(a),read(b))

    def test_partial_binary_both_argument_positions(self):
        from diagnostic_partitions import FiniteContract, UNDEFINED
        for side in ("left","right"):
            def op(a,b):
                if side == "right":
                    a,b = b,a
                return UNDEFINED if (a,b) == (0,2) else 1
            c = FiniteContract(range(3), {}, lambda x: False, binary={"partial": op})
            witness = c.distinguish(0,1)
            self.assertEqual(witness.kind,"definedness")
            self.assertEqual(witness.word,(("binary","partial",side,2),))
            self.assertEqual(witness.outcomes,(UNDEFINED,False))
            bad = c.check_projection(lambda x: x == 2)
            self.assertEqual(bad.word,witness.word)
            self.assertEqual(c.quotient()[2][-1],3)


class WidthThreeDistance(unittest.TestCase):
    def test_cross_only_failure_and_strict_quotient(self):
        from distance_summary import profile, weight_matrix, closure, observed_distance
        from math import inf
        a = weight_matrix(6,[(0,1,1),(2,3,1)])
        b = weight_matrix(6,[(2,3,1)])
        def cross(m):
            m = closure(m)
            return tuple(m[i][j] for i in range(3) for j in range(3,6))
        self.assertEqual(cross(a),cross(b))
        left = weight_matrix(3,[(1,2,1)])
        right = weight_matrix(3,[])
        self.assertEqual(observed_distance(profile(a),left,right,(1,inf,inf),(1,inf,inf)),5)
        self.assertEqual(observed_distance(profile(b),left,right,(1,inf,inf),(1,inf,inf)),inf)
        # Connected, finite example: cross edges all one, same-side distances
        # change, but every zero-probe observation is one.
        edges = [(i,j,1) for i in range(3) for j in range(3,6)]
        a = weight_matrix(6,edges+[(0,1,1)])
        b = weight_matrix(6,edges)
        self.assertNotEqual(closure(a),closure(b))
        self.assertEqual(profile(a),profile(b))
        self.assertEqual(profile(a),(1,)*100)

    def test_weighted_exterior_against_graph_oracle(self):
        from distance_summary import profile, weight_matrix, observed_distance
        from fractions import Fraction
        from itertools import combinations
        from math import inf
        import random
        import heapq
        rng = random.Random(617)
        weights = (0,1,2,5,Fraction(3,2),inf)
        def edges(n):
            return [(i,j,rng.choice(weights)) for i,j in combinations(range(n),2)]
        # Independent heap shortest path on actual 3-panel graphs, with
        # separate seam nodes and explicit zero-cost joins.
        for _ in range(160):
            l,a,r = edges(6),edges(6),edges(6)
            adj = [[] for _ in range(18)]
            def edge(i,j,w):
                if w!=inf:
                    adj[i].append((j,w))
                    adj[j].append((i,w))
            for base,es in ((0,l),(6,a),(12,r)):
                for i,j,w in es:
                    edge(base+i,base+j,w)
            for base in (0,6):
                for i in range(3):
                    edge(base+3+i,base+6+i,0)

            def shortest(s):
                d = [inf]*18
                d[s] = 0
                queue = [(0,s)]
                while queue:
                    cost,i = heapq.heappop(queue)
                    if cost!=d[i]:
                        continue
                    for j,w in adj[i]:
                        if cost+w<d[j]:
                            d[j] = cost+w
                            heapq.heappush(queue,(d[j],j))
                return d

            # Exterior panels may route via their unused outer ports;
            # independently calculate each panel's closed metric.
            def panel_metric(es):
                d = [list(row) for row in weight_matrix(6,es)]
                for k in range(6):
                    for i in range(6):
                        for j in range(6):
                            d[i][j] = min(d[i][j],d[i][k]+d[k][j])
                return d
            L,R = panel_metric(l),panel_metric(r)
            left = [row[3:] for row in L[3:]]
            right = [row[:3] for row in R[:3]]
            sig = profile(weight_matrix(6,a))
            for i in range(3):
                d = shortest(i)
                for j in range(3):
                    result = observed_distance(sig,left,right,L[i][3:],
                                               tuple(R[k][3+j] for k in range(3)))
                    self.assertEqual(result,d[15+j])

    def test_boolean_profile_matches_full_context_quotient(self):
        from distance_summary import profile, weight_matrix
        from diagnostic_partitions import FiniteContract
        from panels import canonical
        from itertools import product, combinations
        from math import inf
        # All 203 unrestricted six-port partitions. Join by explicit
        # connectivity; no planar restriction or sample pruning.
        states = sorted({canonical(row) for row in product(range(6),repeat=6)})
        self.assertEqual(len(states),203)
        def join(a,b):
            labels = list(range(9))
            for off,w in ((0,a),(3,b)):
                for i,v in enumerate(w):
                    x,y = labels[off+i],labels[off+w.index(v)]
                    labels = [x if z==y else z for z in labels]
            return canonical(labels[:3]+labels[6:])
        def read(w):
            return w[0]==w[3]
        sigs = {w:profile(weight_matrix(6,[(i,j,0) for i,j in combinations(range(6),2)
                                           if w[i]==w[j]])) for w in states}
        contract = FiniteContract(states,{},read,binary={"join":join})
        labels,_,_ = contract.quotient()
        self.assertIsNone(contract.check_projection(sigs.__getitem__))
        self.assertEqual(len(set(sigs.values())),len(set(labels.values())))
        self.assertEqual(len(set(sigs.values())),179)
        cross = {w:tuple(w[i]==w[j] for i in range(3) for j in range(3,6))
                 for w in states}
        self.assertEqual(len(set(cross.values())),128)
        no_cross = [w for w in states if not any(cross[w])]
        self.assertEqual(len(no_cross),25)
        self.assertEqual(len({sigs[w] for w in no_cross}),1)
        self.assertEqual(len({sigs[w] for w in states if any(cross[w])}),178)

    def test_exact_large_weights_and_input_validation(self):
        from distance_summary import profile, weight_matrix, observed_distance
        from fractions import Fraction
        from math import inf
        huge = 10**400
        sig = profile(weight_matrix(6,[(0,3,huge)]))
        empty = weight_matrix(3,[])
        self.assertEqual(observed_distance(sig,empty,empty,
                                           (Fraction(1,2),inf,inf),(1,inf,inf)),
                         huge+Fraction(3,2))
        for bad in (-1,1.5,float("nan")):
            with self.assertRaises(ValueError):
                weight_matrix(6,[(0,3,bad)])
