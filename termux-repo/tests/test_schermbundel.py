import fcntl
import json
import os
from pathlib import Path
import shutil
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
        (self.home / "storage/downloads").mkdir(parents=True)
        self.output = self.home / "storage/downloads/WijSAmen-Schermafbeeldingen"
        self.prefix = self.root / "usr"
        (self.prefix / "bin").mkdir(parents=True)
        self.fake_rish = self.root / "rish"
        self.fake_rish.write_text("#!" + sys.executable + "\n" + """import os, shlex, sys
from pathlib import Path
if 'WIJSAMEN_RISH_OK' in sys.argv[-1]:
    print('WIJSAMEN_RISH_OK', end='')
else:
    image = Path(os.environ['FAKE_PNG']).read_bytes()
    if os.environ.get('FAKE_REQUIRE_BOOT') and not os.environ.get('BOOTCLASSPATH'):
        sys.exit(6)
    if 'while IFS=' in sys.argv[-1] and os.environ.get('FAKE_PERSIST_FAIL'):
        print('persistent rish unavailable', file=sys.stderr)
        sys.exit(3)
    words = shlex.split(sys.argv[-1])
    idx = words.index('/system/bin/screencap')
    raw = words[idx + 1] != '-p'
    part = Path(words[idx + 1 if raw else idx + 2])
    ready = Path(words[words.index('/system/bin/mv') + 2])
    def write_frame():
        if os.environ.get('FAKE_DENY_PATH') and Path(os.environ['FAKE_DENY_PATH']).exists():
            (part.parent / 'beeld-geweigerd').write_text('')
            return
        if os.environ.get('FAKE_WRITE_ERROR'):
            (part.parent / 'fout').write_text('')
            return
        data = Path(os.environ['FAKE_RAW']).read_bytes() if raw else image
        part.write_bytes(b'bad data' if os.environ.get('FAKE_BAD') else data)
        os.replace(part, ready)
        # A broken rish may split its output streams; image data must not depend on them.
        sys.stdout.buffer.write(b'noise'); sys.stdout.buffer.flush()
        sys.stderr.buffer.write(b'noise'); sys.stderr.buffer.flush()
    if 'while IFS=' not in sys.argv[-1]:
        write_frame()
        sys.exit(0)
    seen = 0
    for line in sys.stdin.buffer:
        if line.strip() == b'c':
            write_frame()
            seen += 1
            if os.environ.get('FAKE_EXIT_AFTER') and seen >= int(os.environ['FAKE_EXIT_AFTER']):
                sys.exit(0)
""", encoding="utf-8")
        self.fake_rish.chmod(0o755)
        self.png_path = self.root / "example.png"
        self.png_path.write_bytes(sample_png())
        self.raw_path = self.root / "example.raw"
        self.raw_path.write_bytes(struct.pack("<4I", 1, 1, 1, 0) + b"\x33\x66\x99\xff")
        notify = self.prefix / "bin/termux-notification"
        shell = "/system/bin/sh" if Path("/system/bin/sh").exists() else "/bin/sh"
        notify.write_text("#!" + shell + "\nprintf '%s\\n' \"$*\" >> \"$HOME/notifications.log\"\n", encoding="utf-8")
        notify.chmod(0o755)
        self.env = os.environ.copy()
        self.env.update({"HOME": str(self.home), "PREFIX": str(self.prefix), "WIJSAMEN_RISH": str(self.fake_rish),
                         "FAKE_PNG": str(self.png_path), "FAKE_RAW": str(self.raw_path),
                         "WIJSAMEN_PNG": "1", "WIJSAMEN_START_DELAY": "0"})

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
            zips = sorted(self.output.glob("*.zip"))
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
        output = self.output
        self.assertFalse(output.exists() and list(output.glob("*.zip")))
        self.assertIn("beide", (self.home / ".local/state/wijsamen-scherm/laatste-fout.txt").read_text().lower())
        self.assertIn("Laatste opnamefout", self.command("doctor").stdout)

    def test_persistent_failure_falls_back_to_repeated_single_frames(self):
        self.env["FAKE_PERSIST_FAIL"] = "1"
        proc = self.worker()
        try:
            self.wait_for_frames(3)
            self.assertEqual(self.command("stop").returncode, 0)
            _, err = proc.communicate(timeout=10)
            self.assertEqual(proc.returncode, 0, err)
            self.assertIn("Doorlopende rish-verbinding mislukt", err)
            paths = list(self.output.glob("*.zip"))
            self.assertEqual(len(paths), 1)
            with zipfile.ZipFile(paths[0]) as archive:
                self.assertGreaterEqual(sum(n.startswith("afbeeldingen/") for n in archive.namelist()), 3)
                self.assertIsNone(archive.testzip())
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    def test_disconnect_after_first_image_preserves_it_and_continues(self):
        self.env["FAKE_EXIT_AFTER"] = "1"
        proc = self.worker()
        try:
            self.wait_for_frames(3)
            self.assertEqual(self.command("stop").returncode, 0)
            _, err = proc.communicate(timeout=10)
            self.assertEqual(proc.returncode, 0, err)
            paths = list(self.output.glob("*.zip"))
            with zipfile.ZipFile(paths[0]) as archive:
                images = [name for name in archive.namelist() if name.startswith("afbeeldingen/")]
                self.assertGreaterEqual(len(images), 3)
                self.assertEqual(archive.read(images[0]), sample_png())
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    def test_unavailable_capture_waits_and_resumes_without_losing_frames(self):
        deny = self.root / "deny"
        self.env["FAKE_DENY_PATH"] = str(deny)
        proc = self.worker()
        try:
            self.wait_for_frames(2)
            deny.touch()
            end = time.monotonic() + 8
            while time.monotonic() < end:
                notice = (self.home / "notifications.log").read_text()
                if "Beeld niet beschikbaar" in notice:
                    break
                time.sleep(0.05)
            else:
                self.fail("No unavailable-image notification")
            self.assertIsNone(proc.poll(), "the recording must keep waiting")
            count_before = len(list((self.home / ".local/state/wijsamen-scherm/opnamen").glob("*/frame-*.png")))
            deny.unlink()
            self.wait_for_frames(count_before + 1)
            self.assertEqual(self.command("stop").returncode, 0)
            out, err = proc.communicate(timeout=10)
            self.assertEqual(proc.returncode, 0, out + err)
            self.assertIn("Beeld weer beschikbaar", (self.home / "notifications.log").read_text())
            paths = list(self.output.glob("*.zip"))
            self.assertEqual(len(paths), 1)
            with zipfile.ZipFile(paths[0]) as archive:
                self.assertIsNone(archive.testzip())
                manifest = json.loads(archive.read("manifest.json"))
                self.assertGreaterEqual(manifest["mislukte_beeldpogingen"], 1)
                self.assertGreaterEqual(manifest["aantal_afbeeldingen"], count_before + 1)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    def test_stop_while_image_is_unavailable_does_not_wait_for_retry(self):
        deny = self.root / "deny"
        deny.touch()
        self.env["FAKE_DENY_PATH"] = str(deny)
        proc = self.worker()
        try:
            end = time.monotonic() + 8
            while time.monotonic() < end:
                log = self.home / "notifications.log"
                if log.exists() and "Beeld niet beschikbaar" in log.read_text():
                    break
                time.sleep(0.05)
            else:
                self.fail("No unavailable-image notification")
            self.assertEqual(self.command("stop").returncode, 0)
            proc.communicate(timeout=2)
            self.assertIsNotNone(proc.returncode)
            self.assertFalse(list(self.output.glob("*.zip")))
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    def test_file_move_failure_is_reported_as_error(self):
        self.env["FAKE_WRITE_ERROR"] = "1"
        p = self.command("opnemen")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("tijdelijke beeld niet schrijven", p.stderr)

    def test_notification_start_and_reduced_background_environment(self):
        self.env.update({"BOOTCLASSPATH": "/device/specific/runtime.jar", "FAKE_REQUIRE_BOOT": "1"})
        self.assertEqual(self.command("bediening").returncode, 0)
        notification = (self.home / "notifications.log").read_text()
        self.assertIn("wijsamen-scherm start", notification)
        self.assertNotIn("wijsamen-scherm opnemen", notification)
        del self.env["BOOTCLASSPATH"]
        self.assertEqual(self.command("start").returncode, 0)
        self.wait_for_frames(3)
        self.assertEqual(self.command("stop").returncode, 0)
        end = time.monotonic() + 10
        while time.monotonic() < end and not list(self.output.glob("*.zip")):
            time.sleep(0.05)
        self.assertEqual(len(list(self.output.glob("*.zip"))), 1)

    def test_stop_before_worker_initializes_does_not_start_a_capture(self):
        state = self.home / ".local/state/wijsamen-scherm"
        state.mkdir(parents=True)
        with (state / "opname.lock").open("a+") as held:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
            stopped = self.command("stop")
            self.assertEqual(stopped.returncode, 0, stopped.stdout + stopped.stderr)
            self.assertTrue((state / "stop.verzoek").exists())
            env = self.env.copy()
            env["WIJSAMEN_INHERITED_LOCK_FD"] = str(held.fileno())
            proc = subprocess.Popen([sys.executable, str(SCRIPT), "opnemen"], env=env,
                                    pass_fds=(held.fileno(),), stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, text=True)
            out, err = proc.communicate(timeout=10)
        self.assertNotEqual(proc.returncode, 0, out + err)
        self.assertFalse((state / "stop.verzoek").exists())
        self.assertFalse(list((state / "opnamen").glob("*/frame-*.png")))
        self.assertFalse(list(self.output.glob("*.zip")))
        notification = (self.home / "notifications.log").read_text()
        self.assertIn("Gestopt voordat het eerste beeld klaar was", notification)

    @unittest.skipUnless(shutil.which("dpkg-deb"), "dpkg-deb unavailable")
    def test_package_build_omits_local_python_caches(self):
        project = Path(__file__).resolve().parents[1]
        build_root = self.root / "package-build"
        (build_root / "src").mkdir(parents=True)
        shutil.copytree(project / "src/schermbundel", build_root / "src/schermbundel")
        shutil.copy2(project / "build-schermbundel.sh", build_root / "build-schermbundel.sh")
        cache = build_root / "src/schermbundel/bin/__pycache__"
        cache.mkdir(exist_ok=True)
        (cache / "local.pyc").write_bytes(b"not a distributable source file")
        result = subprocess.run(["bash", str(build_root / "build-schermbundel.sh")],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        package = next((build_root / "packages").glob("wijsamen-schermbundel_*.deb"))
        listing = subprocess.check_output(["dpkg-deb", "--contents", str(package)], text=True)
        self.assertNotIn("__pycache__", listing)
        self.assertNotIn("local.pyc", listing)

    def test_doctor_image_test_does_not_save_a_bundle(self):
        p = self.command("doctor", "--beeld")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("Echte beeldtest: geslaagd", p.stdout)
        self.assertEqual(list(self.output.glob("*.zip")), [])
        self.assertEqual(list((self.home / "storage/downloads").glob(".wijsamen-opname-*")), [])

    def test_home_rish_wins_over_different_binary_in_background_path(self):
        (self.home / "bin").mkdir()
        shutil.copy2(self.fake_rish, self.home / "bin/rish")
        wrong = self.prefix / "bin/rish"
        wrong.write_text("#!/bin/sh\nexit 1\n")
        wrong.chmod(0o755)
        del self.env["WIJSAMEN_RISH"]
        self.env["PATH"] = str(self.prefix / "bin") + os.pathsep + self.env.get("PATH", "")
        p = self.command("doctor", "--beeld")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn(str(self.home / "bin/rish"), p.stdout)

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg unavailable")
    def test_fast_raw_pipeline_makes_valid_pngs_and_cleans_temporary_files(self):
        del self.env["WIJSAMEN_PNG"]
        proc = self.worker()
        try:
            self.wait_for_frames(3)
            self.assertEqual(self.command("stop").returncode, 0)
            _, err = proc.communicate(timeout=20)
            self.assertEqual(proc.returncode, 0, err)
            paths = list(self.output.glob("*.zip"))
            with zipfile.ZipFile(paths[0]) as archive:
                names = [name for name in archive.namelist() if name.startswith("afbeeldingen/")]
                self.assertGreaterEqual(len(names), 3)
                self.assertTrue(all(archive.read(name).startswith(b"\x89PNG\r\n\x1a\n") for name in names))
                self.assertIsNone(archive.testzip())
            self.assertEqual(list((self.home / "storage/downloads").glob(".wijsamen-opname-*")), [])
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg unavailable")
    def test_interrupted_raw_frame_can_be_recovered(self):
        session = self.home / ".local/state/wijsamen-scherm/opnamen/scherm-interrupted"
        session.mkdir(parents=True)
        (session / "sessie.json").write_text('{"gestart_utc":"2026-01-01T00:00:00Z"}')
        bridge = self.home / "storage/downloads/.wijsamen-opname-scherm-interrupted-test"
        bridge.mkdir()
        shutil.copy2(self.raw_path, bridge / "raw-000001.bin")
        p = self.command("herstel")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        with zipfile.ZipFile(next(self.output.glob("*.zip"))) as archive:
            self.assertTrue(archive.read("afbeeldingen/frame-000001.png").startswith(b"\x89PNG"))
            manifest = json.loads(archive.read("manifest.json"))
            self.assertIsNone(manifest["momenten"][0]["opname_utc"])

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg unavailable")
    def test_failed_conversion_keeps_raw_frames_for_recovery(self):
        del self.env["WIJSAMEN_PNG"]
        broken_ffmpeg = self.prefix / "bin/ffmpeg"
        broken_ffmpeg.write_text("#!/bin/sh\nexit 1\n")
        broken_ffmpeg.chmod(0o755)
        proc = self.worker()
        try:
            _, err = proc.communicate(timeout=20)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("Ruwe beelden voor herstel bewaard", err)
            self.assertTrue(list((self.home / "storage/downloads").glob(".wijsamen-opname-*/raw-*.bin")))
            broken_ffmpeg.unlink()
            recovery = self.command("herstel")
            self.assertEqual(recovery.returncode, 0, recovery.stderr)
            with zipfile.ZipFile(next(self.output.glob("*.zip"))) as archive:
                self.assertTrue(any(name.startswith("afbeeldingen/") for name in archive.namelist()))
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    def test_failed_bundle_keeps_frames_for_recovery(self):
        proc = self.worker()
        try:
            self.wait_for_frames(3)
            output = self.output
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
        paths = list(self.output.glob("*.zip"))
        self.assertEqual(len(paths), 1)
        with zipfile.ZipFile(paths[0]) as archive:
            self.assertEqual(archive.read("afbeeldingen/frame-000001.png"), sample_png())
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["reden"], "hersteld na onderbreking")
            self.assertIn("onvolledig", manifest["metadata_opmerking"])


if __name__ == "__main__":
    unittest.main()
