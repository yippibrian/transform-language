from itertools import product
from math import prod
from checked_views.model import Axis, build
from checked_views.finite import residual


def transform(dims, codes, observe, actions, op, args):
    if op=="project":
        idx = [a.name for a in dims]
        keep = [idx.index(k) for k in args]
        dims = tuple(dims[j] for j in keep)
        codes = {x:tuple(v[j] for j in keep) for x,v in codes.items()}
    elif op=="reshape":
        sizes = [n for a,b,n in args]
        keys = dict.fromkeys(codes.values())
        if prod(sizes)!=len(keys):
            raise ValueError("incompatible size")
        address = dict(zip(keys,product(*map(range,sizes))))
        dims = tuple(Axis(a,b) for a,b,n in args)
        codes = {x:address[v] for x,v in codes.items()}
    elif op=="refine":
        extra = residual(codes,observe,actions)
        if extra:
            dims += (Axis(*args),)
            codes = {x:v+(extra[x],) for x,v in codes.items()}
    return dims,codes,build(codes,dims,codes.__getitem__,observe,actions)
