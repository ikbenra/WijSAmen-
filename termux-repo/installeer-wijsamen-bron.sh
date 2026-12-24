#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
if [[ "${PREFIX:-}" != /data/data/com.termux/files/usr ]]; then
  printf '%s\n' 'Dit installatieprogramma werkt in standaard Termux.' >&2
  exit 1
fi
pkg install -y python gnupg curl
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
curl -fL --retry 3 'https://raw.githubusercontent.com/ikbenra/WijSAmen-/main/termux-repo/wijsamen-repo-sync.py' -o "$tmp"
python "$tmp"
install -m 755 "$tmp" "$PREFIX/bin/wijsamen-repo-sync"
pkg update
pkg install -y wijsamen-schermbundel
printf '%s\n' 'Klaar. Controleer Shizuku met: wijsamen-scherm doctor'
