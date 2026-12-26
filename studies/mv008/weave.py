from math import gcd,lcm,prod
from itertools import product
import sqlite3,time,statistics
def check(ok):
    if not ok:raise RuntimeError('failed')
sizes=[24,36,48,72,144,216,360]
print('common subdivision',lcm(*sizes),'shared points',gcd(*sizes))
for n,m in product(sizes,repeat=2):
    v=lcm(n,m)
    check(sum((x*m)%n==0 for x in range(n))==gcd(n,m))
    check(all((x*v//n)*n==x*v for x in range(n)))
    check(len({(i%n,i%m) for i in range(v)})==v)
def keys(n,b=3):
    # coordinate order is column then row
    for y in range(n):
        u,v=y,(-b*y)%n
        for x in range(n):
            check((u,v)==((x+y)%n,(2*x-b*y)%n))
            yield u,v,x,y
            u,v=(u+1)%n,(v+2)%n
def invert(n,u,v,b=3):
    g=gcd(2+b,n);w=2*u-v
    if w%g:return []
    m=n//g
    y=w//g*pow((2+b)//g,-1,m)%m
    return [((u-y-i*m)%n,y+i*m) for i in range(g)]
for n in sizes:
    for b in (3,5):
        K=set()
        for u,v,x,y in keys(n,b):
            check((x,y) in invert(n,u,v,b));K.add((u,v))
        check(len(K)*gcd(n,2+b)==n*n)
        print(n,b,len(K),n*n//len(K))
# Compact selector search for a literal mixed-radix table
def action(n,m,s,x):
    q,r=divmod(x,6);g=gcd(n//6,m//6);k=(s+5*r)%12
    return (s+r)%6+6*((q%g*(m//6//g)*(1+k%3)+s+2*r)%(m//6)),k%3-1,k%2
def fits(T,n,m,g):
    if n%g or m%g:return False
    for r in range(g):
        rows=T[r::g];v=m//g
        a=(rows[1][0]//g-rows[0][0]//g)%v if len(rows)>1 else 0
        if a*len(rows)%v:return False
        if any(w[1:]!=rows[0][1:] or w[0]!=(rows[0][0]+g*a*j)%m for j,w in enumerate(rows)):return False
    return True
counts={}
for i,n in enumerate(sizes):
    m=sizes[(i+1)%7]
    for s in range(47):
        T=[action(n,m,s,x) for x in range(n)]
        g=next(d for d in range(1,n+1) if fits(T,n,m,d))
        counts[g]=counts.get(g,0)+1
print('least admissible selector sizes',counts)
T=[action(360,360,7,x) for x in range(360)]
T[0]=(T[0][0],9,0)
check(not any(fits(T,360,360,d) for d in range(1,360)))
print('isolated exception needs 360 in this family')
# Read-only grid index, materialize all preimages; compare a covering index to direct inversion.
def db(n,b):
    con=sqlite3.connect(':memory:')
    t=time.perf_counter_ns
    start=t()
    con.execute('create table grid(u,v,x,y,primary key(u,v,x,y)) without rowid')
    con.executemany('insert into grid values(?,?,?,?)',keys(n,b))
    con.commit()
    build=(t()-start)/1e6
    memory=con.execute('pragma page_size').fetchone()[0]*con.execute('pragma page_count').fetchone()[0]
    qs=[(i*19%n,(i*37)%n) for i in range(4096)]
    def query(u,v):return con.execute('select x,y from grid where u=? and v=?',(u,v)).fetchall()
    def run(f):
        start=t();res=[sorted(f(*q)) for q in qs]
        return res,(t()-start)/len(qs)
    a,sql=run(query);c,math=run(lambda u,v:invert(n,u,v,b))
    check(a==c)
    print('sqlite',n,b,'build_ms pages_bytes sql_ns arithmetic_ns hits',round(build,2),memory,round(sql),round(math),sum(map(len,a)))
    con.close()
db(360,3);db(360,5)
# Independent prime-power thread moves. Idempotent weights preserve other residues.
for n in sizes:
    mods=[]
    for p in [2,3,5]:
        v=1
        while n%(v*p)==0:v*=p
        if v>1:mods.append(v)
    weights=[(n//v)*pow(n//v,-1,v)%n for v in mods]
    for x in range(n):
        check(sum((x%v)*w for v,w in zip(mods,weights))%n==x)
        for j,w in enumerate(weights):
            check(all((x+w)%v==(x+int(i==j))%v for i,v in enumerate(mods)))
    print(n,mods,weights)
# Versioned entry and exit relation for every one-step domain
for b in (3,5):
    collisions=lost=0
    for i,n in enumerate(sizes):
        for s in range(47):
            keys_seen=set()
            for x in range(n):
                y=action(n,sizes[(i+1)%7],s,x)[0]
                # common carrier, use exact angle embeddings
                X=x*(2160//n);Y=y*(2160//sizes[(i+1)%7])
                key=((X+Y)%2160,(2*X-b*Y)%2160)
                check((X,Y) in invert(2160,*key,b))
                collisions+=key in keys_seen;keys_seen.add(key)
                lost+=len(invert(2160,*key,b))>1
    print('actual single-step records b,duplicates,ambiguous without grid metadata',b,collisions,lost)
