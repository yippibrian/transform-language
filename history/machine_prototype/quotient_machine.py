"""Experimental private prototype. No registered experiment.
Typed cyclic coordinate words, nonnegative integer coefficients, width 32.
Cyclic rotate and binomial convolutions (1+z^k), with exact quotient maps.
"""
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter_ns
from ctypes import CDLL, POINTER,c_int,c_uint8,c_uint32,c_uint64
import math, sys, statistics
import numpy as np
REQ,ROT,CONV,DROP,EMIT=range(5)
GREEDY,JOIN,ORACLE,FULL=range(4)
PN=('greedy','join','oracle','full')
LIMIT=(1<<32)-1; W=32
PHASES=('construct','operate','project','recover','verify','extract')
def modulus(d): return (1<<(W*d))-1
def pack(a): return int.from_bytes(np.asarray(a,dtype='<u4').tobytes(),'little')
def unpack(v,d): return np.frombuffer(v.to_bytes(d*4,'little'),dtype='<u4').copy()
def fold_array(v,d): return v.reshape(-1,d).sum(axis=0,dtype=np.uint64).astype(np.uint32)
@dataclass(frozen=True)
class Sigil:
    allowed:frozenset
    recover:bool=True
    opmask:int=(1<<ROT)|(1<<CONV)
@dataclass(frozen=True)
class Word:
    # typed alphabet: cyclic n-coordinate space resolution d, coefficient radix 2^32.
    d:int; value:object; mass:int
def build(x,backend):
    return pack(x) if backend=='packed' else x.copy()
def quotient(v,d,backend):
    return v%modulus(d) if backend=='packed' else fold_array(v,d)
def operation(v,d,op,k,backend):
    k%=d
    if backend=='array':
        z=np.roll(v,k)
        return z if op==ROT else v+z
    if op==ROT: return (v<<(W*k))%modulus(d)
    return (v*(1+(1<<(W*k))))%modulus(d)
def run(x,events,backend,policy,sigil,trace=False,profile=False):
    n=len(x); times=[0]*6; stats=[0]*8; witnesses=[]; result=None; events_log=[]
    mark=perf_counter_ns if profile else lambda:0
    def add(j,t):
        if profile: times[j]+=perf_counter_ns()-t
    t=mark(); src=build(x,backend); mass=int(x.sum(dtype=np.uint64)); assert mass<LIMIT
    word=Word(n,src,mass); hist=[]; started=False
    oracle=math.lcm(*(k for op,k in events if op in (REQ,EMIT) and k>0 and n%k==0 and k in sigil.allowed)) if policy==ORACLE else 1
    add(0,t)
    def payload(z):return sys.getsizeof(z) if backend=='packed' else z.nbytes
    def memory():
        # unique retained data objects and approximate Python history objects, not peak RSS
        s=payload(word.value)+(0 if src is None or src is word.value else payload(src))+sys.getsizeof(hist)+sum(sys.getsizeof(e) for e in hist)
        stats[7]=max(stats[7],s)
    if profile:memory()
    for op,k in events:
        t=mark()
        if op in (REQ,EMIT):
            if k<=0 or n%k or k not in sigil.allowed:
                stats[3]+=1;add(4,t)
                if trace:events_log.append(('denied chart',k,word.d))
                continue
            want=n if policy==FULL else oracle if policy==ORACLE else math.lcm(word.d,k) if policy==JOIN and started else k
            if want not in sigil.allowed: want=k
            needs=word.d%want!=0
            if needs and src is None:
                stats[2]+=1;add(4,t)
                if trace:events_log.append(('insufficient',k,word.d))
                continue
            if needs and not sigil.recover:
                stats[3]+=1;add(4,t)
                if trace:events_log.append(('denied recovery',k,word.d))
                continue
            add(4,t); started=True
            if want!=word.d:
                t=mark()
                if not needs:
                    word=Word(want,quotient(word.value,want,backend),word.mass);add(2,t)
                    if trace:events_log.append(('project',k,want))
                else:
                    # replay retained expression at newly authorized resolution, from immutable source
                    v=quotient(src,want,backend)
                    for a,b in hist:v=operation(v,want,a,b,backend)
                    word=Word(want,v,word.mass);del v;stats[1]+=1;stats[6]+=len(hist);add(3,t)
                    if trace:events_log.append(('recover',k,want))
            if trace:
                # Trace validation only; not part of performance measurements.
                q=quotient(word.value,k,backend)
                witnesses.append((k,unpack(q,k) if backend=='packed' else q.copy()))
            if op==EMIT:
                t=mark(); q=quotient(word.value,k,backend)
                result=unpack(q,k) if backend=='packed' else q
                stats[0]=k;add(5,t)
        elif op==DROP:
            src=None;add(4,t)
            if trace:events_log.append(('drop source',0,word.d))
        else:
            if not (sigil.opmask&(1<<op)):
                stats[3]+=1;add(4,t);continue
            m=word.mass*(2 if op==CONV else 1)
            if m>=LIMIT:
                stats[4]+=1;add(4,t)
                if trace:events_log.append(('bound rejection',k,word.d))
                continue
            add(4,t);t=mark()
            word=Word(word.d,operation(word.value,word.d,op,k,backend),m)
            hist.append((op,k));add(1,t)
        if profile:memory()
    stats[5]=word.d
    return result,stats,times,witnesses,events_log
LIB=CDLL(str(Path(__file__).with_name('quotient_kernel.so')))
fn=LIB.run_machine;fn.argtypes=[POINTER(c_uint32),c_int,POINTER(c_int),c_int,c_int,POINTER(c_uint8),c_int,c_int,POINTER(c_uint32),POINTER(c_int),POINTER(c_uint64),c_int];fn.restype=c_int
def compiled_input(x,events,sigil):
    ev=np.array(events,dtype=np.int32).ravel()
    allowed=np.zeros(len(x)+1,dtype=np.uint8);allowed[list(i for i in sigil.allowed if 0<=i<=len(x))]=1
    return x,ev,allowed
def compiled(pre,policy,sigil,profile=False):
    x,ev,allowed=pre
    out=np.empty(len(x),dtype=np.uint32);info=np.zeros(8,dtype=np.int32);ph=np.zeros(6,dtype=np.uint64)
    status=fn(x.ctypes.data_as(POINTER(c_uint32)),len(x),ev.ctypes.data_as(POINTER(c_int)),len(ev)//2,policy,allowed.ctypes.data_as(POINTER(c_uint8)),int(sigil.recover),sigil.opmask,out.ctypes.data_as(POINTER(c_uint32)),info.ctypes.data_as(POINTER(c_int)),ph.ctypes.data_as(POINTER(c_uint64)),int(profile))
    assert status==0
    return out[:info[0]].copy() if info[0] else None,info.tolist(),ph.tolist()
def steps(k):
    return [(op,offset) for i in range(k) for op,offset in ((CONV,(5,7,11,13)[i%4]),(ROT,3+i%5))]
def journeys(k=4):
    return {'A':[(REQ,12)]+steps(4*k)+[(EMIT,12)],
      'B':[(REQ,12)]+steps(k)+[(REQ,16)]+steps(k)+[(REQ,12)]+steps(k)+[(REQ,24)]+steps(k)+[(EMIT,24)],
      'C':[(REQ,12)]+steps(k)+[(DROP,0)]+[(REQ,16),(REQ,6)]+steps(k)+[(EMIT,6)]}
def median(fn,reps=11):
    t=[]
    for _ in range(reps):
        a=perf_counter_ns();res=fn();t.append((perf_counter_ns()-a)/1e6)
    return round(statistics.median(t),4)
def check_trace(x,events,policy,sig):
    # Independent state reference evaluates all accepted operations on full array,
    # then checks every emitted/observed answer by literal residue folding.
    for be in ('packed','array'):
        result,stats,_,witnesses,log=run(x,events,be,policy,sig,trace=True)
        baseline=run(x,events,'array',policy,sig,trace=True)
        assert stats[:7]==baseline[1][:7];assert all(a==b and np.array_equal(u,v) for (a,u),(b,v) in zip(witnesses,baseline[3]))
        assert len(witnesses)==len(baseline[3]);assert np.array_equal(result,baseline[0])
        full=x.copy();mass=int(x.sum(dtype=np.uint64));i=0;d=len(x);src=True;started=False
        oracle=math.lcm(*(k for op,k in events if op in (REQ,EMIT) and k>0 and len(x)%k==0 and k in sig.allowed)) if policy==ORACLE else 1
        for op,k in events:
            if op==DROP:src=False
            elif op in (ROT,CONV):
                if not sig.opmask&(1<<op) or (op==CONV and 2*mass>=LIMIT):continue
                # brute coordinate index evaluation independent of packed/array kernels
                full=np.array([int(full[(j-k)%len(x)])+(int(full[j]) if op==CONV else 0) for j in range(len(x))],dtype=np.uint32)
                if op==CONV:mass*=2
            elif k>0 and len(x)%k==0 and k in sig.allowed:
                want=len(x) if policy==FULL else oracle if policy==ORACLE else math.lcm(d,k) if policy==JOIN and started else k
                if want not in sig.allowed:want=k
                if d%want and (not src or not sig.recover):continue
                d=want;started=True;a,z=witnesses[i];i+=1
                expect=np.array([sum(map(int,full[j::k])) for j in range(k)],dtype=np.uint32)
                assert a==k and np.array_equal(z,expect),(policy,be,k,z,expect)
        assert i==len(witnesses)
    cr=compiled(compiled_input(x,events,sig),policy,sig)
    assert cr[1][:7]==stats[:7] and np.array_equal(cr[0],result)
    return stats,log
def main():
    rng=np.random.default_rng(20261224)
    n=384;x=rng.integers(0,8,n,dtype=np.uint32)
    sig=Sigil(frozenset(d for d in range(1,n+1) if n%d==0))
    print('source n',n,'mass',int(x.sum()),'radix bits',W)
    for name,events in journeys().items():
        for po in (GREEDY,JOIN,ORACLE,FULL):
            if name=='C' and po in (ORACLE,FULL):continue # source-discard journey is deliberately reduced online
            stats,log=check_trace(x,events,po,sig)
            print(name,PN[po],'checks passed','stats',stats[:7],'trace',log)
    # Counterexamples and authority separate from mathematical reachability.
    c=journeys()['C'];a=run(x,c,'packed',GREEDY,sig,trace=True)
    assert a[1][2]==1 and a[1][3]==0
    denied=Sigil(sig.allowed,False)
    keep=[(REQ,12)]+steps(2)+[(REQ,16),(EMIT,6)]
    stats,log=check_trace(x,keep,GREEDY,denied)
    assert stats[3]==1 and stats[2]==0;print('denied recovery',log)
    narrow=Sigil(frozenset((12,16,6,384)))
    stats,log=check_trace(x,keep,JOIN,narrow)
    assert stats[5]==6 and not any(e[2]==48 for e in log);print('join not authorized, target replay only',log)
    # Online join reaches the full source space and must not accidentally shrink.
    xx=np.arange(48,dtype=np.uint32); sj=Sigil(frozenset((12,16,48)))
    st,lg=check_trace(xx,[(REQ,12),(CONV,1),(REQ,16),(REQ,12),(EMIT,12)],JOIN,sj)
    assert st[5]==48 and st[1]==1;print('join retains full after recovery',lg)
    st,lg=check_trace(xx,[(REQ,12),(REQ,5),(EMIT,12)],ORACLE,sj)
    assert st[3]==1 and st[5]==12;print('oracle excludes inadmissible future request',lg)
    # Bound rejection atomic; no fabricated arithmetic or auto-widen.
    huge=np.array([0x7fffffff,1],dtype=np.uint32);s2=Sigil(frozenset((1,2)))
    e2=[(REQ,1),(CONV,1),(EMIT,1)]
    stats,log=check_trace(huge,e2,GREEDY,s2);assert stats[4]==1
    print('carry-bound rejection',stats[:7],log)
    # Generalized CRT-style joint folding counterexample with d12 and d16.
    a=np.zeros(48,dtype=np.uint32);b=a.copy();a[[0,4]]=1;b[[16,36]]=1
    assert all(np.array_equal(fold_array(a,d),fold_array(b,d)) for d in (12,16)) and not np.array_equal(a,b)
    print('joint witnesses: supports [0,4] vs [16,36], equal mod12/mod16, different mod48')
    # End-to-end benchmark. Compiled call prep (event conversion/ctypes) included in time,
    # input dataset creation excluded equally. Separate instrumentation for phase timing.
    for name,events in journeys().items():
        for po in (GREEDY,JOIN,ORACLE,FULL):
            if name=='C' and po in (ORACLE,FULL):continue
            for be in ('packed','array','compiled'):
                if be=='compiled':
                    call=lambda:compiled(compiled_input(x,events,sig),po,sig)
                    detail=compiled(compiled_input(x,events,sig),po,sig,True)
                else:
                    call=lambda:run(x,events,be,po,sig)
                    detail=run(x,events,be,po,sig,profile=True)
                # per-stage instrumentation one run, no nested trace in timed path.
                print('BENCH',name,PN[po],be,'ms',median(call),'phase_ms',dict(zip(PHASES,[round(v/1e6,4) for v in detail[2]])),'retained_or_capacity_bytes',detail[1][7])
    # Reuse: fixed prepared full source and reduced chart; measure standalone conversion/build,
    # then sustained math in that chart with no per-step planning, equal operations and output.
    # This isolates the kernel, separate from machine E2E.
    for n in (384,6144):
        x=rng.integers(0,8,n,dtype=np.uint32);d=12
        pv=pack(x);av=fold_array(x,d);rv=pv%modulus(d)
        assert np.array_equal(av,unpack(rv,d))
        print('REUSE n',n,'pack+quotient ms',median(lambda:pack(x)%modulus(d)),'array fold ms',median(lambda:fold_array(x,d)))
        for k in (1,4,8,16):
            es=steps(k)
            if int(x.sum(dtype=np.uint64))*2**k>=LIMIT:continue
            def kernel(v,be):
                for op,j in es:v=operation(v,d,op,j,be)
                return unpack(v,d) if be=='packed' else v
            assert np.array_equal(kernel(rv,'packed'),kernel(av,'array'))
            print('REUSE',n,k,'rounds','prepared packed ms',median(lambda:kernel(rv,'packed')),'prepared numpy ms',median(lambda:kernel(av,'array')))
if __name__=='__main__':main()
