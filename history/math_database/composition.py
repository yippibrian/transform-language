"""Exact finite geometry, chemical application; no historical decoding."""
from database import *
import ctypes as c, csv, hashlib
# Boundary word over 4 occupied terminals; compatible if local frame transported
# to common orientation before comparison. Same occupied count insufficient.
def rev4(x):return sum(((x>>i)&1)<<(3-i) for i in range(4))
for a,b in itertools.product(range(16),repeat=2):
    common=a&rev4(b);assert common.bit_count()==sum((a>>i&1)*(b>>(3-i)&1) for i in range(4))
    assert ((a^rev4(b))==0)==all((a>>i&1)==(b>>(3-i)&1) for i in range(4))
print('256 oriented seam pairs checked; 0b1001 and 0b0110 equal counts, incompatible positionwise')
# Same boundary, different interior reachability.
def reaches(grid):
    todo=[(1,0)];seen=set(todo)
    while todo:
        r,c=todo.pop()
        for i,j in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
            if 0<=i<4 and 0<=j<4 and grid[i][j] and (i,j) not in seen:seen.add((i,j));todo.append((i,j))
    return (1,3) in seen
a=[[0]*4 for _ in range(4)];b=[[0]*4 for _ in range(4)];a[1]=[1]*4;b[1]=[1,0,0,1]
assert reaches(a) and not reaches(b)
def perimeter(g):return tuple(g[i][j] for i,j in [(i,j) for i in range(4) for j in range(4) if i in (0,3) or j in (0,3)])
assert perimeter(a)==perimeter(b)
print('identical complete perimeter, different left-right connectivity; boundary connectivity partition required for reachability')
# Cube vertex rotations: determinant+1 signed coordinate permutations.
verts=list(itertools.product((-1,1),repeat=3));gps=[]
for p in itertools.permutations(range(3)):
    sign=(-1)**sum(p[i]>p[j] for i in range(3) for j in range(i+1,3))
    for s in itertools.product((-1,1),repeat=3):
        if sign*math.prod(s)==1:gps.append(tuple(verts.index(tuple(s[i]*v[p[i]] for i in range(3))) for v in verts))
assert len(set(gps))==24
assert all(tuple(p[q[i]] for i in range(8)) in gps for p in gps for q in gps)
def apply(w,p):return sum(((w>>i)&1)<<p[i] for i in range(8))
canon=lambda w:min(apply(w,p) for p in gps)
co={canon(w) for w in range(256)}
assert all(canon(apply(w,p))==canon(w) for w in range(256) for p in gps)
print('cube: 24 rotations closed, 6144 orbit invariance checks,',len(co),'binary vertex classes')
# Complete policy boundary: typed applicability and authorized read distinct.
def serve(available,allowed,target):
    if target not in available:return 'insufficient'
    return 'permitted' if target in allowed else 'denied'
assert serve({12,16,24},{12,16},24)=='denied' and serve({12,16},{24},24)=='insufficient'
# Chemistry real existing provider; auxiliary rectangular view only, not P004 distance.
bundles=pathlib.Path(__file__).resolve().parents[5]
# root .scratch/research/symbolic-machines/math_database -> bundle parents[4], bundles parents[5] verified below
chem=bundles/'reasoning-bundle-chemical-table-of-elements'
if not chem.exists():chem=next(p/'reasoning-bundle-chemical-table-of-elements' for p in pathlib.Path(__file__).resolve().parents if (p/'reasoning-bundle-chemical-table-of-elements').exists())
sys.path.insert(0,str(chem/'scripts'))
from periodic_projection import load_elements
src=chem/'data/elements-v2/source-bulk.csv';es=load_elements(src)
print('chemistry input sha256',hashlib.sha256(src.read_bytes()).hexdigest(),len(es),'elements')
db=sqlite3.connect(':memory:');db.execute('create table e(z integer primary key,q integer,occ integer,m integer)')
rows=[]
for e in es.values():
    z=e['atomic_number']; vals=[e['features']['occ'][x] for x in 'spdf'];q=sum(vals)
    rows.append((z,q,word(vals),morton(z,q)))
db.executemany('insert into e values(?,?,?,?)',rows);db.executescript('create index spatial on e(m);create index occ on e(occ);')
for z,q,w,m in rows:
    got=db.execute('select z from e indexed by occ where occ=?',(w,)).fetchall()
    assert ids(got)==sorted(r[0] for r in rows if r[2]==w)
    # range on raw Z and total occupancy, not wrapped cylindrical distance.
    rect=(max(0,z-3),max(0,q-2),z+4,q+3)
    got=[]
    for lo,hi in cover(rect):got.extend(db.execute('select z from e indexed by spatial where m between ? and ?',(lo,hi)).fetchall())
    assert ids(got)==sorted(r[0] for r in rows if rect[0]<=r[0]<rect[2] and rect[1]<=r[1]<rect[3])
print('118 exact occupancy equality and 118 auxiliary Z/total-occupancy rectangle queries;',
      len(set(r[2] for r in rows)),'distinct occupancy words; no chemical rotation assumed')
# Native indexed retrieval pipeline on 65k, aligned and larger region. Same returned words and query.
lib=c.CDLL(str(pathlib.Path(__file__).with_name('candidate.so')))
P=np.ctypeslib.ndpointer(dtype=np.uint32, flags='C_CONTIGUOUS')
lib.candidates.argtypes=[P,P,P,c.c_size_t,c.c_int];lib.candidates.restype=None
p,w=data(65536)
with tempfile.TemporaryDirectory() as td:
    db=build(pathlib.Path(td)/'c.db',p,w,'morton')
    q=int(w[0])
    for rect in [(256,256,320,320),(256,256,768,768)]:
        ran=cover(rect)
        def retrieve():
            got=[]
            for lo,hi in ran:got.extend(db.execute('select id,w from r indexed by spatial where z between ? and ?',(lo,hi)).fetchall())
            return got
        retrieve_ms,got=ms(retrieve,7)
        a=np.array([v for _,v in got],dtype=np.uint32);b=np.full(len(a),q,dtype=np.uint32);out=np.empty(len(a),dtype=np.uint32)
        truth=np.array([correlations(int(v),q) for v in a],dtype=np.uint32)
        for packed in (0,1):
            def kernel():lib.candidates(a,b,out,len(a),packed);return out
            tm,result=ms(kernel,9);assert np.array_equal(result,truth)
            def full():
                got=retrieve();aa=np.array([v for _,v in got],dtype=np.uint32);bb=np.full(len(aa),q,dtype=np.uint32);cc=np.empty(len(aa),dtype=np.uint32)
                lib.candidates(aa,bb,cc,len(aa),packed);return cc
            e2e,result=ms(full,7);assert np.array_equal(result,truth)
            print('indexed retrieval',len(a),'records','packed',packed,'retrieve_ms',round(retrieve_ms,5),'native kernel_ms',round(tm,5),'e2e_ms',round(e2e,5))
