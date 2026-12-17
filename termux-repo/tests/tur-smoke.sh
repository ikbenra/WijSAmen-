#!/usr/bin/env bash
# Exercises the recipes' custom staging functions, not the complete TUR build.
set -euo pipefail
cd "$(dirname "$0")/.."
root="$PWD"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
for name in hypnotts-wijsamen hypnotts-author-wijsamen; do
    (
        source "$root/tur/$name/build.sh"
        f="$root/sources/$name-$TERMUX_PKG_VERSION-$TERMUX_PKG_REVISION.tar.gz"
        echo "$TERMUX_PKG_SHA256  $f" | sha256sum -c -
        mkdir -p "$tmp/$name/source" "$tmp/$name/prefix" "$tmp/$name/debscripts"
        tar -xzf "$f" -C "$tmp/$name/source" --strip-components=1
        export TERMUX_PKG_SRCDIR="$tmp/$name/source"
        export TERMUX_PREFIX="$tmp/$name/prefix"
        termux_step_configure
        termux_step_make
        termux_step_make_install
        test -f "$TERMUX_PREFIX/share/doc/$name/LICENSE"
        if [[ "$name" == hypnotts-wijsamen ]]; then
            test -x "$TERMUX_PREFIX/bin/hypnotts4"
            test -f "$TERMUX_PREFIX/lib/hypnotts-wijsamen/hypnotts3.py"
            cd "$tmp/$name/debscripts"
            termux_step_create_debscripts
            test -x preinst && test -x postinst && test -x prerm
        else
            test -x "$TERMUX_PREFIX/bin/hypnotts-author"
        fi
    )
done
echo 'PASS: TUR source hashes, install staging, executable permissions and maintainer scripts.'
