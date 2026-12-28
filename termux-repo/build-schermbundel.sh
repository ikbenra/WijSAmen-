#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-1797534000}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
src="src/schermbundel"
version="$(sed -n 's/^Version: //p' "$src/DEBIAN/control")"
stage="$tmp/package"
prefix="$stage/data/data/com.termux/files/usr"
mkdir -p "$prefix" packages
cp -a "$src/DEBIAN" "$stage/"
cp -a "$src/bin" "$src/share" "$prefix/"
# Local test runs may create Python bytecode beside the executable. It is not
# source, must not be distributed, and would make clean builds differ.
find "$prefix" -type d -name __pycache__ -prune -exec rm -rf {} +
find "$prefix" -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete
chmod 755 "$prefix/bin/wijsamen-scherm"
chmod 644 "$stage/DEBIAN/control"
find "$stage" -type d -exec chmod 755 {} +
find "$stage" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
dpkg-deb --root-owner-group -Zxz --build "$stage" "packages/wijsamen-schermbundel_${version}_all.deb"
