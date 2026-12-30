"""Run python -m quadratic.experiment in the repository root."""
import hashlib
import json
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path

from . import reference as ref
from .kernel import A, B, LABELS, Q

CONTRACT = {"schema": "scalar-relative/1", "squares": {A: 2, B: 3},
            "axis": A, "law": "commuting", "basis": list(LABELS)}
ARMS = ("fresh", "conventional", "transform")


def discover(arm):
    """Probe a fixed question. Learn sufficient supports, not a converse."""
    accepts, rejects = [], []
    for i, j in combinations(range(4), 2):
        raw = [int(k in (i, j)) for k in range(4)]
        if arm == "transform":
            result = Q(raw).relative(A).v
        else:
            result = tuple(ref.relative(ref.poly(raw)).values())
        pair = [LABELS[i], LABELS[j]]
        if any(result[1:]):
            rejects.append([pair, list(map(str, result))])
        else:
            accepts.append(pair)
    return dict(CONTRACT, supports=accepts, counterexamples=rejects)


def encode(record):
    return json.dumps(record, sort_keys=True, indent=2).encode() + b"\n"


def load(path, pin):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != pin:
        raise ValueError("changed artifact")
    record = json.loads(data)
    if any(record.get(k) != v for k, v in CONTRACT.items()):
        raise ValueError("incompatible contract")
    return record


def apply(record, raw):
    support = {name for name, value in zip(LABELS, raw, strict=True) if value}
    return any(support <= set(pair) for pair in record["supports"])


def transfer(arm, path, pin):
    # New processes receive no source probes except via the artifact.
    record = None if arm == "fresh" else load(path, pin)
    targets = json.loads(Path(__file__).with_name("targets.json").read_text())
    rows = []
    for name, raw in targets.items():
        x = Q(raw)
        p = ref.poly(raw)
        use = record is not None and apply(record, raw)
        if use:
            # For scalar relative norm r, the remaining conjugate fixes r.
            r = x.relative(A).v[0] if arm == "transform" else ref.relative(p)[0, 0]
            value = r*r
        else:
            value = x.norm() if arm == "transform" else ref.staged_norm(p)
        rows.append([name, "reuse" if use else "full", str(value)])
    return rows


def run():
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory)/"rule.json"
        results = {}
        for arm in ARMS:
            pin = "-"
            if arm != "fresh":
                data = encode(discover(arm))
                pin = hashlib.sha256(data).hexdigest()
                path.write_bytes(data)
                if data != Path(__file__).with_name("rule.json").read_bytes():
                    raise ValueError("source replay differs from locked record")
            cmd = [sys.executable] + (["-O"] if sys.flags.optimize else [])
            cmd += ["-m", __spec__.name, arm, str(path), pin]
            results[arm] = json.loads(subprocess.check_output(cmd))
        return results


if __name__ == "__main__":
    if len(sys.argv) == 1:
        for values in [(0, 1, 1, 0), (0, -1, 1, 0), (1, 0, 1, 0)]:
            print(ref.symbolic(ref.poly(values)), "=>", Q(values).grid())
        print(json.dumps(run(), indent=2))
    else:
        print(json.dumps(transfer(*sys.argv[1:])))
