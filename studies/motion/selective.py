from repair import *
# Shared transition table for every realizable path word.
words=sorted(set(map(encode_paths,range(4096))))
code={w:i for i,w in enumerate(words)}
nextid=bytes(code[w&a] for w in words for a in avoid)
answers=[answer(w) for w in words]
ck(len(nextid)==1356)
# Check sequential corrections, including stopping output propagation
# while retaining the changed leaf state.
def run():
    rng=Random(183);N=128
    state=[1127 if i%2 else 1126 for i in range(N)]
    labels=[code[encode_paths(m)] for m in state]
    from adaptive import dot,Z
    def read(v):return tuple(Z if x==INF else x for x in v)
    tree=[None]*N+[read(answers[z]) for z in labels]
    for i in range(N-1,0,-1):tree[i]=dot(tree[2*i],tree[2*i+1])
    total=hidden=nodes=0
    for j in range(1500):
        i=rng.randrange(N);bit=rng.randrange(12)
        old=labels[i];z=nextid[old*12+bit]
        labels[i]=z;state[i]&=~(1<<bit)
        ck(words[z]==encode_paths(state[i]))
        if z!=old:
            total+=1
            if answers[z]==answers[old]:hidden+=1
        k=i+N;v=read(answers[z])
        while tree[k]!=v:
            tree[k]=v;k//=2
            if not k:break
            nodes+=1
            v=dot(tree[2*k],tree[2*k+1])
        if j%50==0:
            fresh=[read(cross(obs(x))) for x in state]
            ck(fresh==tree[N:])
            while len(fresh)>1:fresh=[dot(a,b) for a,b in zip(fresh[::2],fresh[1::2])]
            ck(fresh[0]==tree[1])
    print('edits 1500 repair changes hidden changes parent recalculations',total,hidden,nodes)
if __name__=='__main__':run()
