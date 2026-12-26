"""An upper bound when a pair-only action may be a lookup."""
from itertools import combinations
from verify import need, mul, rem, transform

def main():
    # GF(64) in the basis 1,t,...,t^5. t^6+t+1 has no factor of degree <=3.
    modulus=0b1000011
    need(all(rem(modulus,d) for d in range(2,16)), 'irreducibility')
    tags=[x | (rem(mul(x,mul(x,x)),modulus)<<6) for x in range(48)]
    def code(p):
        return tags[p[0]]^tags[p[1]]
    states={code(p):p for p in combinations(range(48),2)}
    need(len(states)==1128,'pair recovery')
    maps=[{w:code(transform(p,k,s)) for w,p in states.items()} for k,s in [(1,1),(0,-1)]]
    for w,p in states.items():
        u=w
        for k in range(48):
            need(states[u]==transform(p,k,1),'turn')
            need(states[maps[1][u]]==transform(p,-k,-1),'reflect')
            u=maps[0][u]
        need(u==w,'cycle')
    # A witnessed failure of additive extension on reachable labels.
    for a,b in combinations(states,2):
        if a^b in states and maps[0][a]^maps[0][b]!=maps[0][a^b]:
            print('12-bit pair-only XOR construction, states',len(states))
            print('failure of linear extension',a,b,a^b,maps[0][a],maps[0][b],maps[0][a^b])
            return
    raise ValueError('expected nonlinearity')

if __name__=='__main__':
    main()
