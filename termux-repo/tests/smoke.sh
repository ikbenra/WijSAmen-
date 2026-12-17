#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp/home"
mkdir "$HOME"
export PREFIX="$tmp/install/data/data/com.termux/files/usr"
dpkg-deb -x packages/hypnotts-wijsamen_4.0.1-3_all.deb "$tmp/install"
dpkg-deb -x packages/hypnotts-author-wijsamen_1.0.0-1_all.deb "$tmp/install"
# Emulate Android interpreter paths on a Linux test host (never modify .deb).
mkdir "$tmp/hostbin"
for f in "$PREFIX/bin/"*; do
  name="$(basename "$f")"
  case "$(head -1 "$f")" in
    *'/bash') sed '1c#!/usr/bin/env bash' "$f" > "$tmp/hostbin/$name";;
    *'/python') sed '1c#!/usr/bin/env python3' "$f" > "$tmp/hostbin/$name";;
    *) cp "$f" "$tmp/hostbin/$name";;
  esac
  chmod +x "$tmp/hostbin/$name"
done
cp "$tmp/hostbin/hypnotts-doctor" "$PREFIX/bin/hypnotts-doctor"
export PATH="$tmp/hostbin:$PATH"
for f in "$tmp/hostbin/"*; do
  case "$(head -1 "$f")" in
    *bash*) bash -n "$f";;
    *python*) python3 -m py_compile "$f";;
  esac
done
python3 -m py_compile "$PREFIX/lib/hypnotts-wijsamen/"*.py
hypnotts4 --version
hypnotts-author --version
printf '[[meta title="Smoke test"]]\n[[pause=300ms]]\nEen korte test.\n' > "$tmp/test.hypx"
hypnotts4 "$tmp/test.hypx" --architecture --compile-only --compiled "$tmp/test.hyp"
hypnotts3 "$tmp/test.hyp" --preview
hypnotts-author import "$tmp/test.hypx" --name smoke
test -s "$HOME/hypnotts/compiled/smoke.compiled.hyp"
# A forbidden substring should be rejected by default lint.
printf '[[meta title="Negative"]]\nnaar\n' > "$tmp/bad.hypx"
if hypnotts-author import "$tmp/bad.hypx" --name bad; then
  echo 'ERROR: invalid source accepted' >&2; exit 1
fi
echo 'PASS: offline compile, preview, Author import, lint rejection.'
