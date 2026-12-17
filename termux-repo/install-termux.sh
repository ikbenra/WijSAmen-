#!/data/data/com.termux/files/usr/bin/bash
# Run only on Termux. Installs the two reviewed local/remote packages and TTS library.
set -euo pipefail
if [[ "${PREFIX:-}" != /data/data/com.termux/files/usr ]]; then
    echo "Dit installatieprogramma is bedoeld voor standaard Termux." >&2
    exit 1
fi
pkg install -y curl coreutils
base=https://raw.githubusercontent.com/ikbenra/WijSAmen-/main/termux-repo
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
mkdir packages
engine=hypnotts-wijsamen_4.0.1-3_all.deb
author=hypnotts-author-wijsamen_1.0.0-1_all.deb
curl -fL --retry 3 "$base/SHA256SUMS" -o SHA256SUMS
for name in "$engine" "$author"; do
    curl -fL --retry 3 "$base/packages/$name" -o "packages/$name"
    grep -F "  packages/$name" SHA256SUMS > "$name.sha256"
    sha256sum -c "$name.sha256"
done
pkg install -y "./packages/$engine" "./packages/$author"
# Edge-TTS is not an APT dependency; install explicitly using Python's package manager.
python -m pip install 'edge-tts>=7.3.1'
hypnotts-doctor --required --playback-required
echo "Klaar. Gebruik hypnotts-author new of hypnotts-doctor --online."
