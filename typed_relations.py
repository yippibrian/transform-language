"""Experiment 002: typed relational words, exact Boolean algebra, scoped delegation.

The alphabet is local to each domain. Unknown is not false. These are bounded
modern models, not a natural language interpreter or authorization engine.
"""
from dataclasses import dataclass
from itertools import product

BOOL = "abcdefghijklmnop"  # one letter for each 4-bit binary relation on {0,1}
PAIRS = tuple(product(range(2), repeat=2))


def truth(letter):
    if len(letter) != 1 or letter not in BOOL:
        raise ValueError("expected one Boolean relation letter a-p")
    return frozenset(pair for i, pair in enumerate(PAIRS) if BOOL.index(letter) & (1 << i))


def encode_truth(pairs):
    return BOOL[sum(1 << PAIRS.index(pair) for pair in set(pairs))]


def bool_op(left, right, operation):
    a, b = truth(left), truth(right)
    if operation == "compose":
        result = {(x,z) for x,y in a for u,z in b if y == u}
    elif operation == "meet":
        result = a & b
    else:
        raise ValueError("unknown Boolean operation")
    return encode_truth(result)


def bool_converse(letter):
    return encode_truth((y,x) for x,y in truth(letter))


def bool_polarity(letter, left=False, right=False):
    """Relabel either proposition by its negation, preserving truth conditions."""
    return encode_truth((x ^ left,y ^ right) for x,y in truth(letter))


# Every signature is (left kind, right kind). Letters are domain-local.
SIG = {
    "logic": {"i": ("proposition","proposition"), "j": ("proposition","proposition")},
    "set": {"s": ("set","set"), "u": ("set","set"), "d": ("set","set"),
            "m": ("item","set"), "v": ("set","item")},
    "kin": {c: ("person","person") for c in "pcghsk"},
    "time": {c: ("event","event") for c in "ba"},
    "cause": {c: ("event","event") for c in "cruv"}
}
CONVERSE = {
    "logic": dict(zip("ij","ji")),
    "set": dict(zip("sudmv","usdvm")),
    "kin": dict(zip("pcghsk","cphgsk")),
    "time": dict(zip("ba","ab")),
    "cause": dict(zip("cruv","uvcr"))
}
# Two-letter path -> one-letter consequence. Absent rules mean abstain.
RULES = {
    "logic": {"ii":"i", "jj":"j"},
    "set": {"ss":"s", "uu":"u", "ms":"m", "uv":"v", "sd":"d","du":"d"},
    "kin": {"pp":"g", "cc":"h", "cp":"s", "pc":"k"},
    "time": {"bb":"b", "aa":"a"},
    "cause": {a+b:"r" for a,b in product("cr",repeat=2)}
             | {a+b:"v" for a,b in product("uv",repeat=2)}
}

@dataclass(frozen=True)
class Node:
    kind: str
    name: str


@dataclass(frozen=True)
class Fact:
    domain: str
    left: Node
    letter: str
    right: Node

    def __post_init__(self):
        sig = SIG.get(self.domain, {}).get(self.letter)
        if sig != (self.left.kind, self.right.kind):
            raise ValueError("unknown letter or incompatible endpoint types")

    def converse(self):
        return Fact(self.domain, self.right, CONVERSE[self.domain][self.letter], self.left)


@dataclass(frozen=True)
class Inference:
    premises: tuple[Fact, Fact]
    conclusion: Fact | None
    rule: str
    # None is an undecided endpoint, not a negated claim.


def reduce_path(a, b):
    if a.domain != b.domain or a.right != b.left:
        raise ValueError("path must share a domain and identical intermediate node")
    path = a.letter+b.letter
    result = RULES[a.domain].get(path)
    return Inference((a,b), Fact(a.domain,a.left,result,b.right) if result else None,
                     f"{a.domain}:{path}->{result or '?'}")


@dataclass(frozen=True)
class Grant:
    id: str
    issuer: str
    recipient: str
    rights: frozenset[str]
    start: int
    end: int  # exclusive
    delegate: bool = False

@dataclass(frozen=True)
class Decision:
    permitted: bool
    status: str
    path: tuple[str, ...]


def authorize(grants, trusted_id, root_issuer, recipient, right, now, revoked=frozenset()):
    """Verify one supplied chain, not search the world or prove no other path exists.

    Inputs are assumed authenticated by a caller. No signature, revocation
    freshness, object-level policy or real system enforcement is provided.
    """
    grants = tuple(grants)
    ids = tuple(g.id for g in grants)
    def deny(reason):
        return Decision(False, reason, ids)
    if not grants or grants[0].id != trusted_id or grants[0].issuer != root_issuer:
        return deny("untrusted-root")
    if len(set(ids)) != len(ids):
        return deny("duplicate-grant-id")
    for i,g in enumerate(grants):
        if g.id in revoked:
            return deny("revoked")
        if not g.start <= now < g.end:
            return deny("out-of-time")
        if i:
            p = grants[i-1]
            if p.recipient != g.issuer:
                return deny("disconnected")
            if not p.delegate:
                return deny("not-delegable")
            if not g.rights <= p.rights:
                return deny("scope-escalation")
            if not p.start <= g.start <= g.end <= p.end:
                return deny("time-escalation")
    if grants[-1].recipient != recipient or right not in grants[-1].rights:
        return deny("recipient-or-right-mismatch")
    return Decision(True, "verified-supplied-chain", ids)


def demo():
    print("Boolean implication: l+l =", bool_op("l","l","compose"))
    print("Contraposition of implication:", bool_polarity(bool_converse("l"), True, True))
    for domain, kind, a,b in [("kin","person","p","p"),("kin","person","c","p"),
                                ("time","event","b","b"),("cause","event","c","c")]:
        x,y,z = (Node(kind,n) for n in "ABC")
        print(reduce_path(Fact(domain,x,a,y),Fact(domain,y,b,z)).rule)
    x,y,z = Node("item","X"),Node("set","Y"),Node("set","Z")
    print(reduce_path(Fact("set",x,"m",y),Fact("set",y,"s",z)).rule)
    root = Grant("root","owner","Alice",frozenset({"read","write"}),0,10,True)
    child = Grant("child","Alice","Bob",frozenset({"read"}),2,8)
    for right, revoked in [("read",frozenset()),("write",frozenset()),("read",{"root"})]:
        print(right,authorize([root,child],"root","owner","Bob",right,3,revoked))

if __name__ == "__main__":
    demo()
