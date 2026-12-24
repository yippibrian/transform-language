from database import *
p,w=data(65536)
with tempfile.TemporaryDirectory() as td:
    c=build(pathlib.Path(td)/'r.db',p,w,'morton')
    o=orbit(int(w[0]));query='SELECT id FROM r INDEXED BY orb WHERE o=?'
    rec='SELECT id,w FROM r INDEXED BY orb WHERE o=?'
    for name,sql,args in [('covered orbit',query,(o,)),('authorized row orientation recovery',rec,(o,)),('Morton hierarchical region','WITH q(lo,hi) AS (VALUES (?,?)) SELECT r.id FROM q CROSS JOIN r INDEXED BY spatial WHERE r.z BETWEEN q.lo AND q.hi',cover((256,256,320,320))[0]),('compound region+orbit','WITH q(lo,hi) AS (VALUES (?,?)) SELECT r.id FROM q CROSS JOIN r INDEXED BY compound WHERE r.z BETWEEN q.lo AND q.hi AND r.o=?',(*cover((256,256,320,320))[0],o))]:
        print(name,'plan',c.execute('EXPLAIN QUERY PLAN '+sql,args).fetchall())
        t,out=ms(lambda:c.execute(sql,args).fetchall(),9);print('rows',len(out),'warm_ms',round(t,4))
        if name.startswith('authorized'):assert all(v==int(w[i]) and orbit(v)==o for i,v in out)
    # Every orbit class describes a set of original spellings, not one raw word.
    assert len(rotations(o))>1
    print('orbit only cannot resolve physical orientation; raw row recovery requires row identity, availability and authorization')
    c.close()
