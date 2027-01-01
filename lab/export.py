"""Explicit source allowlist. Run at repository root with a fresh target directory."""
import hashlib
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def export(dest, views):
    name = ("views" if views else "python")+"-0.1.0rc4"
    root = dest/name
    target = dest / (name + ".zip")
    if target.exists():
        raise FileExistsError(target)
    root.mkdir(parents=True)
    files = {}
    for group, names in {
        "checked_views":"algebra model finite lifecycle test_lifecycle test_algebra test_contribution",
        "quadratic":"__init__ kernel",
        "followup":"__init__",
        "lab":"__init__ replay catalog example start test_lab boundary relabel evolution",
    }.items():
        for stem in names.split():
            path = group+"/"+stem+".py"
            files[path] = Path(path).read_bytes()
    files["transform_language.py"] = Path("transform_language.py").read_bytes()
    # Export the arithmetic only. Refuse to guess if the source boundary moves.
    atlas = Path("followup/atlas.py").read_bytes()
    if atlas.count(b"\ndef audit():\n") != 1:
        raise ValueError("review the atlas export boundary")
    files["followup/atlas.py"] = atlas.partition(b"def audit(")[0]
    files["README.md"] = Path("lab/README.md").read_bytes()
    files["SURFACE.md"] = Path("lab/views.md" if views else "lab/python.md").read_bytes()
    files["lab/walk.py"] = Path("lab/walk.py" if views else "lab/dicts.py").read_bytes()
    files["lab/surface.py"] = Path("lab/surface.py" if views else "lab/plain.py").read_bytes()
    if views:
        for stem in ("__init__","construct"):
            path = "checked_views/"+stem+".py"
            files[path] = Path(path).read_bytes()
    else:
        files["checked_views/__init__.py"] = b"""from .algebra import Tower, remod
from .model import Axis, Failure, Table, build
from .finite import distinguish, orbit, sequence, symmetry, traverse, use
"""
    files["SHA256SUMS"] = "".join(
        hashlib.sha256(data).hexdigest()+"  "+path+"\n"
        for path,data in sorted(files.items())).encode()
    with ZipFile(target, "x") as archive:
        for path,data in sorted(files.items()):
            local = root/path
            local.parent.mkdir(parents=True,exist_ok=True)
            local.write_bytes(data)
            info = ZipInfo(name+"/"+path)
            info.create_system = 3
            info.external_attr = 0o100600 << 16
            archive.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=9)


if __name__=="__main__":
    for views in (True,False):
        export(Path(sys.argv[1]),views)
