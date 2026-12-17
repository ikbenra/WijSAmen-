#!/usr/bin/env bash
# Build architecture-independent Termux packages with standard dpkg-deb.
set -euo pipefail
cd "$(dirname "$0")"
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-1797534000}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p packages sources
for component in engine author; do
  src="src/$component"
  name="$(sed -n 's/^Package: //p' "$src/DEBIAN/control")"
  version="$(sed -n 's/^Version: //p' "$src/DEBIAN/control")"
  dest="$tmp/$name"
  prefix="$dest/data/data/com.termux/files/usr"
  mkdir -p "$prefix"
  cp -a "$src/DEBIAN" "$dest/"
  for d in bin lib share; do
    if [ -d "$src/$d" ]; then cp -a "$src/$d" "$prefix/"; fi
  done
  chmod -R a+rX,u+w "$dest"
  chmod 755 "$dest"/DEBIAN/*inst "$dest"/DEBIAN/prerm 2>/dev/null || true
  chmod 644 "$dest/DEBIAN/control"
  find "$prefix/bin" -type f -exec chmod 755 {} +
  find "$dest" -type d -exec chmod 00755 {} +
  find "$dest" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
  dpkg-deb --root-owner-group -Zxz --build "$dest" "packages/${name}_${version}_all.deb"

  # Source archive for TUR: exactly the staged, versioned source files.
  archive="$tmp/${name}-${version}"
  mkdir -p "$archive"
  cp -a "$src/." "$archive/"
  find "$archive" -type d -exec chmod 00755 {} +
  tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 --numeric-owner \
     -C "$tmp" -cf - "${name}-${version}" | gzip -n > "sources/${name}-${version}.tar.gz"
done
sha256sum packages/*.deb archive/*.deb sources/*.tar.gz > SHA256SUMS
