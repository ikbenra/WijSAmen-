TERMUX_PKG_HOMEPAGE=https://github.com/ikbenra/WijSAmen-/tree/main/termux-repo
TERMUX_PKG_DESCRIPTION="HypnoTTS3/4 audio compiler, renderer and diagnostics"
TERMUX_PKG_LICENSE="MIT"
TERMUX_PKG_LICENSE_FILE="LICENSE"
TERMUX_PKG_MAINTAINER="@ikbenra"
TERMUX_PKG_VERSION="4.0.1"
TERMUX_PKG_REVISION=3
TERMUX_PKG_SRCURL="https://raw.githubusercontent.com/ikbenra/WijSAmen-/c319829c7905c4b8976a598a7fdffb9b1cffd718/termux-repo/sources/hypnotts-wijsamen-4.0.1-3.tar.gz"
TERMUX_PKG_SHA256=7bcb774120283e099d3a28e271182d602d75b5b824efe788c6636c4bd3844e0e
TERMUX_PKG_DEPENDS="bash, python, python-pip, ffmpeg, mpv, ca-certificates"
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
    chmod 755 "$TERMUX_PREFIX/bin/"hypnotts{3,4,-doctor,-setup}
}

termux_step_create_debscripts() {
    local script
    for script in preinst postinst prerm; do
        install -m755 "$TERMUX_PKG_SRCDIR/DEBIAN/$script" "./$script"
    done
}
