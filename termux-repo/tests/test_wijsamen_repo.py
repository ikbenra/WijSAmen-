import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("wijsamen_repo_sync", ROOT / "wijsamen-repo-sync.py")
SYNC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SYNC)


class LocalRepoTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.pool = self.root / "pool"
        self.pool.mkdir()
        manifest = json.loads((ROOT / "packages-lijst.json").read_text())
        package = next(item for item in manifest["packages"] if item["file"].startswith("wijsamen-schermbundel_"))
        self.deb = ROOT / "packages" / package["file"]
        if not self.deb.exists():
            self.skipTest("build-schermbundel.sh moet eerst worden uitgevoerd")
        (self.pool / self.deb.name).write_bytes(self.deb.read_bytes())
        self.item = {"file": self.deb.name, "sha256": hashlib.sha256(self.deb.read_bytes()).hexdigest()}

    def tearDown(self):
        self.temp.cleanup()

    def test_signed_repo_input_and_index_reference_real_package(self):
        entries = SYNC.validate_manifest(json.dumps({"packages": [self.item]}).encode())
        out = self.root / "stage"
        out.mkdir()
        SYNC.write_index(out, entries, self.pool)
        plain = (out / "Packages").read_bytes()
        self.assertEqual(gzip.decompress((out / "Packages.gz").read_bytes()), plain)
        self.assertIn(b"Package: wijsamen-schermbundel", plain)
        self.assertIn(("Filename: pool/" + self.deb.name).encode(), plain)
        self.assertIn(self.item["sha256"].encode(), plain)
        self.assertIn(hashlib.sha256(plain).hexdigest(), (out / "Release").read_text())

    def test_reject_bad_checksum_and_paths(self):
        for invalid in ["../escape_1_all.deb", "safe_1_arm64.deb", "x_1_all.deb?evil"]:
            with self.assertRaises(RuntimeError):
                SYNC.validate_manifest(json.dumps({"packages": [{"file": invalid, "sha256": "0" * 64}]}))
        out = self.root / "stage"
        out.mkdir()
        with self.assertRaisesRegex(RuntimeError, "Pakketcontrole mislukt"):
            SYNC.write_index(out, [{"file": self.deb.name, "sha256": "0" * 64}], self.pool)

    def test_foreign_source_is_not_overwritten(self):
        source = self.root / "sources/wijsamen-local.list"
        source.parent.mkdir()
        source.write_text("deb https://elsewhere.invalid stable main\n")
        with mock.patch.object(SYNC, "SOURCE", source), self.assertRaisesRegex(RuntimeError, "ongewijzigd"):
            SYNC.write_source()
        self.assertIn("elsewhere.invalid", source.read_text())


if __name__ == "__main__":
    unittest.main()
