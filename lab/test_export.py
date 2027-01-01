"""Verify both standalone builds independently of imports from the checkout."""
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from .export import export


def run(root, module, *args, data=b""):
    flags = ["-O"] if not __debug__ else []
    result = subprocess.run(
        [sys.executable, *flags, "-E", "-s", "-B", "-m", module, *args],
        cwd=root, input=data, stdout=subprocess.PIPE, timeout=30, check=True,
    )
    return result.stdout


class Export(unittest.TestCase):
    def check_build(self, tmp, views):
        export(tmp, views)
        archive, = tmp.glob("*.zip")
        with self.assertRaises(FileExistsError):
            export(tmp, views)
        with ZipFile(archive) as z:
            self.assertIsNone(z.testzip())
            z.extractall(tmp / "fresh")
        root = tmp / "fresh" / archive.stem
        pins = (root / "SHA256SUMS").read_text().splitlines()
        actual = {
            p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file() and p.name != "SHA256SUMS"
        }
        self.assertEqual(actual, {row[66:]: row[:64] for row in pins})
        self.assertEqual("checked_views/construct.py" in actual, views)
        outputs = [run(root, "lab." + name) for name in ("start", "walk", "catalog", "boundary", "relabel", "evolution")]
        packet = b""
        for generation in range(1, 5):
            packet = run(root, "lab.example", str(generation), data=packet)
            outputs.append(packet)
        return outputs

    def test_same_results(self):
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            self.assertEqual(self.check_build(tmp / "named", True),
                             self.check_build(tmp / "mapping", False))
