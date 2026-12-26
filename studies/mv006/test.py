from machine import Engine,require,oracle,fold,plan,lanes,square_width
import numpy as np
import random
from itertools import product
from math import lcm
from pathlib import Path

def equal(x,y):
    return np.array_equal(x[0],y[0]) and np.array_equal(x[1],y[1]) and x[2]==y[2]

def verify():
    r=random.Random(441)
    cases=0
    for n in (12,48,192,768):
        ds=[d for d in (1,3,4,6,12,16,24,48,192,768) if n%d==0]
        H=3*n
        cases0=[[(0,-H,1),(1,H,17)],[(0,0,3),(1,-1,4)],[(0,0,23)],[],
            [(i,r.randint(-H,H),r.randint(1,4)) for i in range(2) for _ in range(13)]]
        for events in cases0:
            machines=[Engine(p,n,events,H,ds) for p in ('simd','incremental','fft','packed','square')]
            for t in range(12):
                if t and t%3==0:
                    rows=[]
                    if events: rows.append((*events[0][:2],-events.pop(0)[2]))
                    for i in (1,0):
                        row=(i,r.randint(-H,H),3)
                        events.append(row);rows.append(row)
                    for m in machines:m.edit(np.array(rows,dtype=np.int64))
                for d in ds:
                    args=(d,1 if t&1 else -1,r.randint(-2*n,2*n),1 if t&2 else -1,r.randint(-n,n))
                    want=oracle(events,*args)
                    for m in machines:
                        got=m.query(*args)
                        require(equal(got,want),(n,args,m.policy))
                        cases+=1
                    c,w,totals=want
                    ma,ta,_=totals[0];mb,tb,_=totals[1]
                    require(sum(c)==ma*mb and int(c@np.arange(d))+d*sum(w)==mb*ta-ma*tb,'conservation')
    # Same ordinary histogram and total, different spin by lag.
    x=[(0,0,1),(0,49,1),(1,0,1)]
    y=[(0,48,1),(0,1,1),(1,0,1)]
    a,b=(oracle(t,48,1,0,1,0) for t in (x,y))
    require(a[2]==b[2] and np.array_equal(a[0],b[0]) and not equal(a,b),'missing spin')
    try:fold(np.zeros(48),5)
    except ValueError:pass
    else:raise RuntimeError('incompatible projection accepted')
    print('engine-query checks vs independent event pairs',cases)
if __name__=='__main__':verify()
