"""SQLite-backed balanced series of panels. One database per network."""
import argparse
import json
import sqlite3
from contextlib import closing, contextmanager

from panels import WORDS, combine, edges_checked, partition, validate
from reference import expand


@contextmanager
def transaction(db, write=False):
    db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
    with db:
        yield


def create(db, leaves, seams):
    n = len(leaves)
    if not n or n & (n-1) or len(seams) != n-1:
        raise ValueError("need 2^k leaves and one orientation per gap")
    if any(m not in ("join", "reverse_join") for m in seams):
        raise ValueError("invalid series orientation")
    with transaction(db, True):
        db.execute("CREATE TABLE network(n INTEGER, revision INTEGER)")
        db.execute("INSERT INTO network VALUES (?,0)", (n,))
        db.execute("""CREATE TABLE panel(
            id INTEGER PRIMARY KEY, code INTEGER NOT NULL CHECK(code BETWEEN 0 AND 14),
            raw TEXT, seam TEXT, CHECK((raw IS NULL) != (seam IS NULL)))""")

        def build(i, lo, hi):
            raw = seam = None
            if hi-lo == 1:
                edges = edges_checked(leaves[lo])
                raw = json.dumps(edges)
                code = partition(edges)
            else:
                mid = (lo+hi)//2
                seam = seams[mid-1]
                code = combine(build(2*i, lo, mid), build(2*i+1, mid, hi), seam)
            db.execute("INSERT INTO panel VALUES (?,?,?,?)", (i, code, raw, seam))
            return code

        build(1, 0, n)


def read(db, i):
    row = db.execute("SELECT code FROM panel WHERE id=?", (i,)).fetchone()
    if row is None:
        raise ValueError("missing panel")
    return validate(row[0])


def query(db, i=1):
    with transaction(db):
        return db.execute("SELECT revision FROM network").fetchone()[0], WORDS[read(db, i)]


def edit(db, index, edges, *, cutoff=True, op=combine):
    edges = edges_checked(edges)
    with transaction(db, True):
        n, rev = db.execute("SELECT * FROM network").fetchone()
        if not 0 <= index < n:
            raise IndexError(index)
        i = n+index
        before, after = read(db, i), partition(edges)
        db.execute("UPDATE panel SET raw=?,code=? WHERE id=?", (json.dumps(edges), after, i))
        db.execute("UPDATE network SET revision=revision+1")
        count = 1
        while i > 1 and (not cutoff or before != after):
            sibling = read(db, i ^ 1)
            left, right = (sibling, after) if i % 2 else (after, sibling)
            i //= 2
            before, seam = db.execute("SELECT code,seam FROM panel WHERE id=?", (i,)).fetchone()
            after = validate(op(left, right, seam))
            db.execute("UPDATE panel SET code=? WHERE id=?", (after, i))
            count += 1
        return dict(revision=rev+1, recomputed=count, visited=2*count-1,
                    reused=count-1, avoided=n-1, cutoff=int(i > 1))


def audit(db, repair=False):
    """Recompute every subtree from source. Only derived codes can be repaired."""
    with transaction(db, repair):
        n, rev = db.execute("SELECT * FROM network").fetchone()
        if n < 1 or n & (n-1) or db.execute("SELECT count(*) FROM panel").fetchone()[0] != 2*n-1:
            raise ValueError("invalid tree")
        bad = []

        def visit(i):
            code, raw, seam = db.execute("SELECT code,raw,seam FROM panel WHERE id=?", (i,)).fetchone()
            if i >= n:
                leaves, seams = [edges_checked(json.loads(raw))], []
            else:
                if seam not in ("join", "reverse_join"):
                    raise ValueError("invalid seam")
                a, x = visit(2*i)
                b, y = visit(2*i+1)
                leaves, seams = a+b, x+[seam]+y
            expected = WORDS.index(expand(leaves, seams))
            if code != expected:
                bad.append(i)
                if repair:
                    db.execute("UPDATE panel SET code=? WHERE id=?", (expected, i))
            return leaves, seams

        visit(1)
        if bad and not repair:
            raise ValueError(f"incorrect summaries {bad}")
        if bad:
            db.execute("UPDATE network SET revision=revision+1")
        return bad


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("database")
    sub = p.add_subparsers(dest="action", required=True)
    init = sub.add_parser("init")
    init.add_argument("size", type=int, nargs="?", default=8)
    ask = sub.add_parser("ask")
    ask.add_argument("ports", nargs=2, type=int, choices=range(4))
    ask.add_argument("--node", type=int, default=1)
    change = sub.add_parser("edit")
    change.add_argument("leaf", type=int)
    change.add_argument("edges", type=json.loads)
    sub.add_parser("audit")
    sub.add_parser("repair")
    args = p.parse_args()
    with closing(sqlite3.connect(args.database)) as db:
        if args.action == "init":
            create(db, [[(0, 2), (1, 3)]]*args.size, ["join"]*(args.size-1))
        elif args.action == "edit":
            print(edit(db, args.leaf, args.edges))
        elif args.action == "ask":
            rev, word = query(db, args.node)
            a, b = args.ports
            print("connected" if word[a] == word[b] else "disconnected", word, "revision", rev)
            return
        else:
            print("repaired", audit(db, args.action == "repair"))
        print("root", query(db))


if __name__ == "__main__":
    main()
