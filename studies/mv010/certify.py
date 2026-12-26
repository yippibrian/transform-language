from boundary import *
def lower(m,p):
    return p[0]==0 and all(p[v]<=p[u]+1 for u,v in arcs(m))
def witness(m,path):
    return path[0]==0 and path[-1]==5 and all((i,j) in arcs(m) for i,j in zip(path,path[1:]))
if __name__=='__main__':
    old=(0,1,3,5);spare=(0,2,3,5)
    for m in (1127,1126):
        p=bfs(6,arcs(m),0);new=m&~2
        ck(lower(m,p) and witness(m,old) and len(old)-1==p[5])
        ck(lower(new,p) and not witness(new,old))
        ck(witness(new,spare)==(m==1127))
    # Find one enabled edge whose insertion invalidates the previous bound
    # while a previously shortest path survives.
    for m in range(4096):
        p=bfs(6,arcs(m),0)
        if p[5]>=INF:continue
        for i,(u,v) in enumerate(edges):
            n=m|1<<i;z=bfs(6,arcs(n),0)
            if z[5]<p[5]:
                ck(not lower(n,p) and lower(m,p) and lower(n,z))
                print('insert',m,(u,v),p[5],z[5])
                raise SystemExit
    raise RuntimeError('none')
