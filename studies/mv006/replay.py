"""Deterministic paired replay. One query returns all lag masses, windings and two summaries."""
from machine import *
from test import equal
from time import perf_counter_ns as now
from statistics import median
import random,csv,platform,sys

def stream(n,steps,batch,gap,ds):
    rng=random.Random(5000+n+batch)
    H=3*n
    initial=[(side,rng.randint(-H,H),rng.randint(1,4)) for side in (0,1) for _ in range(2*n)]
    live=initial[:]
    trace=[]
    for step in range(steps):
        edits=[]
        if step%gap==0:
            for _ in range(batch):
                i=rng.randrange(len(live))
                side,x,w=live[i]
                # Same-weight replacement, so mass per channel stays fixed.
                edits.append((side,x,-w))
                live[i]=(side,rng.randint(-H,H),w)
                edits.append(live[i])
        d=ds[step%len(ds)]
        args=(d,rng.choice([-1,1]),rng.randrange(-n,n),rng.choice([-1,1]),rng.randrange(-n,n))
        trace.append((np.array(edits,dtype=np.int64).reshape(-1,3),args))
    return initial,trace

def run(policy,n,ds,initial,trace,expected=None,H=None):
    H=H or 3*n
    start=now()
    model=Charts(ds,initial,H) if policy=='charts' else Engine(policy,n,initial,H,ds)
    build=(now()-start)/1000
    updates=0;queries=0;results=[];mem=model.payload()
    for edits,args in trace:
        t=now();model.edit(edits);q=now()
        out=model.query(*args);z=now()
        updates+=q-t;queries+=z-q
        mem=max(mem,model.payload())
        if expected is not None:require(equal(out,expected[len(results)]),(n,policy,len(results)))
        results.append(out)
    scale=1e3*len(trace)
    return results,(build,updates/scale,queries/scale,(updates+queries)/scale,mem)

def replay():
    print(platform.machine(),sys.version.split()[0],np.__version__)
    rows=[]
    for n,batch,gap,ds,steps in [(48,1,1,[48,12,16],96),(192,1,1,[192,48,16],96),
          (768,1,1,[768,192,48,16],96),(768,1,12,[768,192,48,16],96),
          (768,96,1,[768,192,48,16],96),(768,1,1,[12,16],96),
          (3072,1,1,[3072,768,192,48],48),(3072,256,1,[3072,768,192,48],48)]:
        initial,trace=stream(n,steps,batch,gap,ds)
        mass=max(sum(v for i,x,v in initial if i==s) for s in (0,1))
        choice=plan(ds,3*n,mass)
        # Check bounds and selected queries on an independent geometry.
        canonical=run('simd',n,ds,initial,trace)[0]
        methods=[('incremental',n),('simd',n),('fft',n),('square',n)]
        if n<=768 and gap==1 and batch==1:methods.append(('packed',n))
        if choice['carrier']!=n:methods.extend([('incremental',choice['carrier']),('simd',choice['carrier'])])
        if max(ds)<=192:methods.append(('table',choice['carrier']))
        if len(choice['maximal'])>1:methods.append(('charts',sum(choice['maximal'])))
        times={key:[] for key in methods}
        for r in range(4):
            for key in methods[r:]+methods[:r]:
                p,k=key
                # Ticks keep the original bound even when a projected carrier is selected.
                expected=canonical
                _,stats=run(p,k,ds,initial,trace,expected,H=3*n)
                if r:times[key].append(stats)
        for (p,k),vals in times.items():
            rec=[n,k,batch,gap,'/'.join(map(str,ds)),steps,p]+[round(median(x),3) for x in zip(*vals)]
            rows.append(rec);print(*rec,flush=True)
    with open('replay.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('source_N carrier replacements query_gap resolutions steps method build_us edit_us_per_step query_us_per_step total_us_per_step peak_arrays_bytes'.split())
        w.writerows(rows)

if __name__=='__main__':replay()
