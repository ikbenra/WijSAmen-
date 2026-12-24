#!/data/data/com.termux/files/usr/bin/python3
"""Sync a local, locally signed APT mirror from WijSAmen's GitHub packages."""
import argparse
import email.utils
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

BASE = "https://raw.githubusercontent.com/ikbenra/WijSAmen-/main/termux-repo"
PREFIX = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr"))
HOME_DIR = Path(os.environ.get("HOME", str(Path.home())))
PARENT = PREFIX / "var/lib/wijsamen-apt"
REPO = PARENT / "repo"
KEYHOME = HOME_DIR / ".local/share/wijsamen-apt-key"
KEYRING = PREFIX / "etc/apt/keyrings/wijsamen-local.gpg"
SOURCE = PREFIX / "etc/apt/sources.list.d/wijsamen-local.list"
MANAGED = "# WijSAmen lokaal ondertekende spiegel; beheer met wijsamen-repo-sync\n"
MAX_DEB = 150 * 1024 * 1024
MAX_MANIFEST = 1024 * 1024


def fail(message):
    raise RuntimeError(message)


def fetch(url, limit):
    with urllib.request.urlopen(url, timeout=30) as response:
        value = response.read(limit + 1)
    if len(value) > limit:
        fail("Download overschrijdt de toegestane grootte: " + url)
    return value


def validate_manifest(raw):
    obj = json.loads(raw)
    entries = obj.get("packages")
    if not isinstance(entries, list) or not entries or len(entries) > 100:
        fail("De pakketlijst is ongeldig.")
    names = set()
    for item in entries:
        name, digest = item.get("file", ""), item.get("sha256", "")
        if not re.fullmatch(r"[a-z0-9][a-z0-9+.-]*_[A-Za-z0-9.+~:-]+_all\.deb", name):
            fail("Ongeldige pakketnaam: " + repr(name))
        if not re.fullmatch(r"[a-f0-9]{64}", digest) or name in names:
            fail("Ongeldige hash of dubbele pakketnaam: " + name)
        names.add(name)
    return entries


def run(args, env=None):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)


def key_env():
    KEYHOME.mkdir(parents=True, exist_ok=True, mode=0o700)
    KEYHOME.chmod(0o700)
    env = os.environ.copy()
    env["GNUPGHOME"] = str(KEYHOME)
    return env


def ensure_signing_key(env, allow_create):
    output = run(["gpg", "--batch", "--with-colons", "--list-secret-keys"], env).stdout.decode("utf-8", "replace")
    fingerprints = [line.split(":")[9] for line in output.splitlines() if line.startswith("fpr:")]
    if not fingerprints:
        if not allow_create:
            fail("De lokale ondertekeningssleutel ontbreekt; bestaande spiegel blijft ongewijzigd.")
        run(["gpg", "--batch", "--pinentry-mode", "loopback", "--passphrase", "",
             "--quick-generate-key", "WijSAmen Termux Local Mirror", "ed25519", "sign", "0"], env)
        output = run(["gpg", "--batch", "--with-colons", "--list-secret-keys"], env).stdout.decode("utf-8", "replace")
        fingerprints = [line.split(":")[9] for line in output.splitlines() if line.startswith("fpr:")]
    if len(fingerprints) != 1:
        fail("De lokale sleutelmap bevat niet precies één ondertekeningssleutel.")
    return fingerprints[0]


def package_control(path):
    text = run(["dpkg-deb", "-f", str(path)]).stdout.decode("utf-8")
    if not text.startswith("Package:") or "\nArchitecture: all\n" not in "\n" + text + "\n":
        fail("Ongeldige of niet-ondersteunde pakketmetadata: " + path.name)
    return text.rstrip() + "\n"


def checksum(data, name):
    return getattr(hashlib, name)(data).hexdigest()


def write_index(root, entries, offline_pool):
    pool = root / "pool"
    pool.mkdir()
    paragraphs = []
    for item in entries:
        name = item["file"]
        source = (offline_pool / name).read_bytes() if offline_pool else fetch(BASE + "/packages/" + name, MAX_DEB)
        if len(source) > MAX_DEB or checksum(source, "sha256") != item["sha256"]:
            fail("Pakketcontrole mislukt: " + name)
        target = pool / name
        target.write_bytes(source)
        paragraphs.append(package_control(target) + "Filename: pool/" + name + "\nSize: " + str(len(source)) +
                          "\nSHA256: " + checksum(source, "sha256") + "\n")
    package_bytes = ("\n".join(paragraphs) + "\n").encode("utf-8")
    (root / "Packages").write_bytes(package_bytes)
    (root / "Packages.gz").write_bytes(gzip.compress(package_bytes, mtime=0))
    arch = run(["dpkg", "--print-architecture"]).stdout.decode("ascii").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", arch):
        fail("Ongeldige APT-architectuur.")
    lines = ["Origin: WijSAmen", "Label: WijSAmen lokale spiegel", "Suite: stable",
             "Codename: wijsamen", "Architectures: all " + arch, "Date: " + email.utils.formatdate(usegmt=True)]
    for algorithm, title in (("sha256", "SHA256"), ("sha512", "SHA512")):
        lines.append(title + ":")
        for name in ("Packages", "Packages.gz"):
            data = (root / name).read_bytes()
            lines.append(" " + checksum(data, algorithm) + " " + str(len(data)) + " " + name)
    (root / "Release").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (root / ".wijsamen-managed").write_text("WijSAmen lokaal pakketarchief\n", encoding="utf-8")


def install_public_key(env, fingerprint):
    public = run(["gpg", "--batch", "--export", fingerprint], env).stdout
    if not public:
        fail("De openbare sleutel kon niet worden geëxporteerd.")
    if KEYRING.exists() and KEYRING.read_bytes() != public:
        fail("De bestaande openbare sleutel wijkt af; sleutelbestand blijft ongewijzigd.")
    KEYRING.parent.mkdir(parents=True, exist_ok=True)
    temporary = KEYRING.with_suffix(".gpg.tmp")
    temporary.write_bytes(public)
    os.replace(temporary, KEYRING)


def write_source():
    SOURCE.parent.mkdir(parents=True, exist_ok=True)
    if SOURCE.exists() and not SOURCE.read_text(encoding="utf-8").startswith(MANAGED):
        fail("Bestaande pakketbron is niet van deze beheerder; ongewijzigd gelaten: " + str(SOURCE))
    content = MANAGED + "deb [signed-by=" + str(KEYRING) + "] file:" + str(REPO) + " ./\n"
    temporary = SOURCE.with_suffix(".list.tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, SOURCE)


def sync(manifest, offline_pool):
    PARENT.mkdir(parents=True, exist_ok=True)
    lock = (PARENT / "sync.lock").open("a+")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        fail("Een andere synchronisatie loopt al.")
    staged = Path(tempfile.mkdtemp(prefix="spiegel-", dir=PARENT))
    backup = PARENT / "repo.vorige"
    try:
        if REPO.exists() and not (REPO / ".wijsamen-managed").is_file():
            fail("Bestaande spiegel is niet herkenbaar; ongewijzigd gelaten: " + str(REPO))
        if backup.exists():
            fail("Vorige spiegel nog aanwezig; controleer eerst: " + str(backup))
        if SOURCE.exists() and not SOURCE.read_text(encoding="utf-8").startswith(MANAGED):
            fail("Bestaande pakketbron is niet van deze beheerder; ongewijzigd gelaten: " + str(SOURCE))
        raw = Path(manifest).read_bytes() if manifest else fetch(BASE + "/packages-lijst.json", MAX_MANIFEST)
        entries = validate_manifest(raw)
        write_index(staged, entries, Path(offline_pool) if offline_pool else None)
        env = key_env()
        fingerprint = ensure_signing_key(env, allow_create=not REPO.exists())
        run(["gpg", "--batch", "--yes", "--pinentry-mode", "loopback", "--passphrase", "",
             "--local-user", fingerprint, "--output", str(staged / "InRelease"),
             "--clearsign", str(staged / "Release")], env)
        run(["gpg", "--batch", "--verify", str(staged / "InRelease")], env)
        install_public_key(env, fingerprint)
        if REPO.exists():
            os.replace(REPO, backup)
        swapped = False
        try:
            os.replace(staged, REPO)
            swapped = True
            write_source()
        except Exception:
            if swapped and REPO.exists():
                shutil.rmtree(REPO)
            if backup.exists():
                os.replace(backup, REPO)
            raise
        if backup.exists():
            shutil.rmtree(backup)
        print("WijSAmen-spiegel bijgewerkt:", REPO)
        print("Lokale ondertekeningssleutel:", fingerprint)
        print("Daarna: pkg update && pkg install wijsamen-schermbundel")
        print("Opgehaald via GitHub HTTPS; de spiegel wordt op dit toestel ondertekend.")
    finally:
        if staged.exists():
            shutil.rmtree(staged)
        lock.close()


def main():
    parser = argparse.ArgumentParser(description="Synchroniseer de lokaal ondertekende WijSAmen Termux-spiegel.")
    parser.add_argument("--manifest", help=argparse.SUPPRESS)
    parser.add_argument("--offline-pool", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not args.manifest and args.offline_pool:
        parser.error("--offline-pool vereist --manifest")
    try:
        sync(args.manifest, args.offline_pool)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print("Synchronisatie mislukt:", exc, file=sys.stderr)
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            print(exc.stderr.decode("utf-8", "replace")[:2000], file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
