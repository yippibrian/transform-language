from replay import stream,now,median
from machine import Engine,require
import sqlite3,numpy as np
def orbit(v):
    a=tuple(map(int,v))
    return min((u[j:]+u[:j],s,j) for s,u in [(1,a),(-1,a[::-1])] for j in range(len(a)))
def check(n,index):
    events,_=stream(n,0,1,1,[n])
    db=sqlite3.connect(':memory:')
    t=now()
    db.execute('create table e(id integer primary key,side,x,w,r)')
    db.executemany('insert into e values(?,?,?,?,?)',[(i,a,x,w,x%n) for i,(a,x,w) in enumerate(events)])
    if index:db.execute('create index bins on e(side,r)')
    build=(now()-t)/1000
    size=db.execute('pragma page_count').fetchone()[0]*db.execute('pragma page_size').fetchone()[0]
    m=Engine('incremental',n,events,3*n,[n])
    edits=[];reads=[];counts=[];keys=[]
    for i in range(16):
        a,x,w=events[i]
        y=-x
        t=now()
        db.execute('update e set x=?,r=? where id=?',(y,y%n,i))
        edits.append((now()-t)/1000)
        m.edit(np.array([[a,x,-w],[a,y,w]],dtype=np.int64))
        lag=i*7%n
        t=now()
        hits=db.execute('select a.id,b.id,a.x-b.x,a.w*b.w from e a join e b on b.side=1 and b.r=(a.r+?-?)%? where a.side=0',(n,lag,n)).fetchall()
        c=sum(h[3] for h in hits)
        z=sum(h[3]*(h[2]//n) for h in hits)
        reads.append((now()-t)/1000)
        counts.append(len(hits))
        C,W,_=m.query(n,1,0,1,0)
        require((c,z)==(C[lag],W[lag]),'recovery')
        v=m.h[0,0]
        t=now();key,s,j=orbit(v);keys.append((now()-t)/1000)
        require(orbit(np.roll(v[::-1],i))[0]==key,'orbit')
    print(n,index,round(build,2),size,*[round(median(q),2) for q in [edits,reads,counts,keys]])
    db.close()
if __name__=='__main__':
    print('N index build_us pages_bytes update_us lag_recovery_us pairs orbit_us')
    for n in (48,768):
        for index in (False,True):check(n,index)
