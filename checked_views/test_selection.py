import unittest
from itertools import product
from .selection import Cost, Edge, Finding, Option, laws, routes, select
from .selection_demo import dial


class Tests(unittest.TestCase):
    def test_laws(self):
        self.assertEqual(laws(range(2), lambda x,y:x+y)['commutative'].status, 'unknown')
        f = laws(range(3), lambda x,y:(x-y)%3)
        for name in ('associative','commutative'):
            self.assertEqual(f[name].status, 'refuted')
            self.assertTrue(f[name].witness)
        self.assertEqual(laws([0,1], lambda x,y:False)['closure'].status, 'refuted')
        self.assertEqual(laws([None], lambda x,y:x)['associative'].status, 'verified')
        with self.assertRaises(ValueError):
            laws([True,1], max)

    def test_reuse(self):
        pair, local = dial()
        self.assertEqual(pair.steps, ('fold','read'))
        self.assertEqual(pair.permissions, frozenset({'calibration'}))
        self.assertFalse(local.permissions)
        self.assertTrue(all(pair.loss))
        for i in range(12):
            key = pair.translate((i,))
            self.assertEqual(key,local.translate((i,)))
            for t in range(20):
                self.assertEqual(pair.answer(key), (i+t)%2)
                _,key = pair.step(key,'tick')
        with self.assertRaises(KeyError):
            pair.translate((True,))

    def test_typed(self):
        v = {'raw': {0:(True,),1:(1,)},'same': {0:(None,),1:(None,)}}
        edge = Edge('e','raw','same')
        def single(a,b,obs,ops):
            return next(routes(v,[Edge('e',a,b)],a,b,obs,ops))
        for bad in [single('raw','same',lambda i: [False,0][i],{}),
                    single('raw','same',lambda i: None,{'go':lambda i:([False,0][i],i)}),
                    single('same','raw',lambda i: None,{})]:
            self.assertTrue(bad.failure)
            self.assertEqual(bad.option(None).evidence.status,'refuted')
            with self.assertRaises(ValueError):
                bad.translate((None,))
        self.assertFalse(list(routes(v,[edge],'raw','same',lambda i:0,{},depth=0)))
        with self.assertRaises(ValueError):
            list(routes(v,[edge],'raw','same',lambda i:0,{'x':lambda i:(0,2)}))

    def test_snapshot_across_yields(self):
        src = {0:(0,), 1:(1,)}
        mid = {0:('a',), 1:('b',)}
        dst = {0:(False,), 1:(True,)}
        views = dict(src=src, mid=mid, dst=dst)
        edges = [Edge('first','src','dst'), Edge('to_mid','src','mid'),
                 Edge('to_dst','mid','dst')]
        results = routes(views,edges,'src','dst',bool,{'flip':lambda i:(None,1-i)})
        first = next(results)
        dst[0], dst[1] = dst[1], dst[0]
        mid.clear()
        src.clear()
        views.clear()
        second = next(results)
        for route in (first, second):
            self.assertIsNone(route.failure)
            for i in range(2):
                k = route.translate((i,))
                self.assertIs(k[0], bool(i))
                self.assertIs(route.answer(k), bool(i))
                self.assertEqual(route.step(k,'flip'), (None,(not i,)))
        self.assertEqual(list(results), [])

    def test_exhaustive(self):
        for src,dst,obs in product(product(range(2),repeat=3),repeat=3):
            views={k:{i:(a,) for i,a in enumerate(v)} for k,v in [('a',src),('b',dst)]}
            r,=routes(views,[Edge('x','a','b')],'a','b',obs.__getitem__,{})
            expected=all((src[i]!=src[j] or dst[i]==dst[j]) and
                         (dst[i]!=dst[j] or obs[i]==obs[j]) for i,j in product(range(3),repeat=2))
            self.assertEqual(r.failure is None,expected)

    def test_constraints(self):
        pair, single = dial()
        opts={'direct':single.option(Cost(0,0,0,5,0,0,0,1)),
              'fast':pair.option(Cost(2,1,1,1,3,7,2,1))}
        kwargs=dict(queries=2,updates=0,repairs=0,memory=2,quality=1,permissions=pair.permissions)
        def choose(**kw):
            return select(opts,**{**kwargs,**kw}).choice
        self.assertEqual(choose(),'fast')
        for change in (dict(queries=1),dict(memory=1),dict(permissions=frozenset()),dict(repairs=1)):
            self.assertEqual(choose(**change),'direct')
        for status in ('refuted','assumed','unknown'):
            opts['fast']=Option(Finding(status),frozenset(),Cost(0,0,0,0,0,0,0,2))
            self.assertEqual(choose(),'direct')
        opts['direct']=single.option(None)
        self.assertIsNone(choose())
        with self.assertRaises(ValueError):
            choose(queries=True)
