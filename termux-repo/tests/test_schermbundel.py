import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
import zlib

SCRIPT = Path(__file__).resolve().parents[1] / "src/schermbundel/bin/wijsamen-scherm"


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def sample_png():
    return (b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + png_chunk(b"IDAT", zlib.compress(b"\x00\x33\x66\x99")) + png_chunk(b"IEND", b""))


class ScreenBundleTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.prefix = self.root / "usr"
        (self.prefix / "bin").mkdir(parents=True)
        self.fake_rish = self.root / "rish"
        self.fake_rish.write_text("""#!/usr/bin/env python3
import os, sys
from pathlib import Path
if 'WIJSAMEN_RISH_OK' in sys.argv[-1]:
    print('WIJSAMEN_RISH_OK', end='')
else:
    image = Path(os.environ['FAKE_PNG']).read_bytes()
    for line in sys.stdin.buffer:
        if line.strip() == b'c':
            sys.stdout.buffer.write(b'bad data' if os.environ.get('FAKE_BAD') else image)
            sys.stdout.buffer.flush()
""", encoding="utf-8")
        self.fake_rish.chmod(0o755)
        self.png_path = self.root / "example.png"
        self.png_path.write_bytes(sample_png())
        notify = self.prefix / "bin/termux-notification"
        notify.write_text("#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$HOME/notifications.log\"\n", encoding="utf-8")
        notify.chmod(0o755)
        self.env = os.environ.copy()
        self.env.update({"HOME": str(self.home), "PREFIX": str(self.prefix), "WIJSAMEN_RISH": str(self.fake_rish),
                         "FAKE_PNG": str(self.png_path), "WIJSAMEN_START_DELAY": "0"})

    def tearDown(self):
        self.temp.cleanup()

    def command(self, *args, timeout=15):
        return subprocess.run([sys.executable, str(SCRIPT), *args], env=self.env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True, timeout=timeout)

    def worker(self):
        return subprocess.Popen([sys.executable, str(SCRIPT), "opnemen"], env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def wait_for_frames(self, count):
        end = time.monotonic() + 8
        while time.monotonic() < end:
            frames = list((self.home / ".local/state/wijsamen-scherm/opnamen").glob("*/frame-*.png"))
            if len(frames) >= count:
                return frames
            time.sleep(0.05)
        self.fail("No frames arrived within the timeout")

    def test_two_sessions_stop_into_separate_valid_zips_and_lock(self):
        self.assertEqual(self.command("doctor").returncode, 0)
        for index in range(2):
            proc = self.worker()
            try:
                self.wait_for_frames(3)
                duplicate = self.command("opnemen")
                self.assertEqual(duplicate.returncode, 2)
                self.assertEqual(self.command("stop").returncode, 0)
                out, err = proc.communicate(timeout=10)
                self.assertEqual(proc.returncode, 0, err)
                self.assertIn("Bewaard:", out)
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
            zips = sorted((self.home / "WijSAmen-Schermafbeeldingen").glob("*.zip"))
            self.assertEqual(len(zips), index + 1)
        for path in zips:
            with zipfile.ZipFile(path) as archive:
                self.assertIsNone(archive.testzip())
                names = archive.namelist()
                images = [x for x in names if x.startswith("afbeeldingen/")]
                manifest = json.loads(archive.read("manifest.json"))
                self.assertGreaterEqual(len(images), 3)
                self.assertEqual(manifest["aantal_afbeeldingen"], len(images))
                self.assertEqual(manifest["doelfrequentie_per_seconde"], 2.0)
                self.assertEqual(archive.read(images[0]), sample_png())

    def test_bad_frame_does_not_create_successful_bundle(self):
        self.env["FAKE_BAD"] = "1"
        p = self.command("opnemen")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("geen zuivere PNG", p.stderr)
        output = self.home / "WijSAmen-Schermafbeeldingen"
        self.assertFalse(output.exists() and list(output.glob("*.zip")))

    def test_failed_bundle_keeps_frames_for_recovery(self):
        proc = self.worker()
        try:
            self.wait_for_frames(3)
            output = self.home / "WijSAmen-Schermafbeeldingen"
            output.write_text("block directory creation", encoding="utf-8")
            self.assertEqual(self.command("stop").returncode, 0)
            _, err = proc.communicate(timeout=10)
            self.assertEqual(proc.returncode, 1, err)
            self.assertIn("Bundelen mislukt", err)
            self.assertGreaterEqual(len(self.wait_for_frames(3)), 3)
            output.unlink()
            recovery = self.command("herstel")
            self.assertEqual(recovery.returncode, 0, recovery.stderr)
            paths = list(output.glob("*.zip"))
            self.assertEqual(len(paths), 1)
            with zipfile.ZipFile(paths[0]) as archive:
                self.assertIsNone(archive.testzip())
                images = [name for name in archive.namelist() if name.startswith("afbeeldingen/")]
                self.assertGreaterEqual(len(images), 3)
                self.assertEqual(archive.read(images[0]), sample_png())
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    def test_recover_preserves_existing_png(self):
        session = self.home / ".local/state/wijsamen-scherm/opnamen/scherm-interrupted"
        session.mkdir(parents=True)
        (session / "sessie.json").write_text('{"gestart_utc":"2026-01-01T00:00:00Z"}')
        (session / "frame-000001.png").write_bytes(sample_png())
        (session / "momenten.jsonl").write_text('{"bestand":"frame-000001.png"}\n{"incomplete":')
        p = self.command("herstel")
        self.assertEqual(p.returncode, 0, p.stderr)
        paths = list((self.home / "WijSAmen-Schermafbeeldingen").glob("*.zip"))
        self.assertEqual(len(paths), 1)
        with zipfile.ZipFile(paths[0]) as archive:
            self.assertEqual(archive.read("afbeeldingen/frame-000001.png"), sample_png())
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["reden"], "hersteld na onderbreking")
            self.assertIn("onvolledig", manifest["metadata_opmerking"])


if __name__ == "__main__":
    unittest.main()
