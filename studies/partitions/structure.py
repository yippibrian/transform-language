"""Tiny encoding comparison. Same pre-encoded inputs, no SQLite."""
from check import bits, multiply, need
from itertools import product
import timeit
import json

def packed(a,b):
    # Replicate each column of A across its row, and each row of B down its column.
    x = a & 5
    y = (a >> 1) & 5
    return ((x*3) & ((b&3)*5)) | ((y*3) & ((b>>2)*5))

def swap(x):
    return sum(1 << (3-i) for i in range(4) if x & (1<<i))

pairs = list(product(range(16),repeat=2))
table = bytes(multiply(a,b) for a,b in pairs)
def lookup(a,b):
    return table[16*a+b]

for a,b in pairs:
    need(packed(a,b)==lookup(a,b), 'packed')
    need(swap(packed(a,b))==packed(swap(a),swap(b)), 'simultaneous lane exchange')
    need((a & 9 == 9)==(swap(a) & 9 == 9), 'observable')
for kind, data in json.load(open('certificate.json')).items():
    codes = {bits(r) for r in data['states']}
    print(kind,'lane orbits',len({min(x,swap(x)) for x in codes}))
    print('raw ids: isolated, 1 to 0, overlay constant',
          [data['states'].index(r) for r in ([[1,2,4,8],[3,3,4,8],[13,2,13,13]] if kind=='U'
                                            else [[1,2,4,8],[1,3,4,8],[13,2,4,8]])])
for f in (multiply,packed,lookup):
    print(f.__name__,round(min(timeit.repeat(lambda:sum(f(a,b) for a,b in pairs),number=500,repeat=5))*1e9/(500*256),1),'ns/pair')
