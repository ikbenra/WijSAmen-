TERMUX_PKG_HOMEPAGE=https://github.com/ikbenra/WijSAmen-/tree/main/termux-repo
TERMUX_PKG_DESCRIPTION="Session prompt architect and HypnoTTS4 import and validation"
TERMUX_PKG_LICENSE="MIT"
TERMUX_PKG_LICENSE_FILE="LICENSE"
TERMUX_PKG_MAINTAINER="@ikbenra"
TERMUX_PKG_VERSION="1.0.0"
TERMUX_PKG_REVISION=1
TERMUX_PKG_SRCURL="https://raw.githubusercontent.com/ikbenra/WijSAmen-/c319829c7905c4b8976a598a7fdffb9b1cffd718/termux-repo/sources/hypnotts-author-wijsamen-1.0.0-1.tar.gz"
TERMUX_PKG_SHA256=a1616e7a3abeaac1f4cd32f5cf7c4cf225ea7e9c3ea8f355715780086a9bed9c
TERMUX_PKG_DEPENDS="python, hypnotts-wijsamen (>= 4.0.1-3)"
TERMUX_PKG_SUGGESTS="termux-api"
TERMUX_PKG_PLATFORM_INDEPENDENT=true
TERMUX_PKG_BUILD_IN_SRC=true
TERMUX_PKG_AUTO_UPDATE=false

termux_step_configure() {
    :
}

termux_step_make() {
    :
}

termux_step_make_install() {
    local d
    for d in bin lib share; do
        if [ -d "$TERMUX_PKG_SRCDIR/$d" ]; then
            cp -a "$TERMUX_PKG_SRCDIR/$d" "$TERMUX_PREFIX/"
        fi
    done
    chmod 755 "$TERMUX_PREFIX/bin/"hypnotts-author
}
