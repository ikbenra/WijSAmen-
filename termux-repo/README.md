# HypnoTTS WijSAmen — Termux packages

MIT-licensed tools for creating, validating, compiling and playing user-authored audio sessions. HypnoTTS 3 supplies speech and stereo audio controls; HypnoTTS 4 compiles the declarative session language. Author imports external AI output and validates it before optional rendering. These tools do not establish clinical efficacy; use voluntarily, with comfortable listening levels and an available stop control. Online rendering sends the text to the external Edge TTS service.

## Install from GitHub

In standard Termux (Android), not a root shell:

```bash
pkg install curl
curl -fL https://raw.githubusercontent.com/ikbenra/WijSAmen-/main/termux-repo/install-termux.sh -o install-hypnotts.sh
bash install-hypnotts.sh
```

The installer downloads both versioned packages, checks SHA-256, asks APT/pkg to resolve the Debian dependencies, then installs Edge TTS through pip. No untrusted APT repo, root access, automatic system-setting changes or disabling signature checks are required. No AI API key is required. Internet access is needed for Edge TTS rendering.

Manual install: download the two files from `packages/` and check against `SHA256SUMS`; run from their directory:

```bash
pkg install ./hypnotts-wijsamen_4.0.1-3_all.deb ./hypnotts-author-wijsamen_1.0.0-1_all.deb
python -m pip install 'edge-tts>=7.3.1'
hypnotts-doctor --online
```

Optional clipboard integration: `pkg install termux-api`, plus the compatible Termux:API Android app. Existing sessions and profiles remain in HOME. The engine's preinstall backs up existing command wrappers and legacy engine files before replacement.

## Commands

- `hypnotts-doctor`, `hypnotts-setup --fix-core`, `hypnotts-setup --online`, `hypnotts-setup --storage`
- `hypnotts3 session.hyp --preview`
- `hypnotts4 session.hypx --architecture --compile-only`
- `hypnotts4 session.hypx -o session.m4a --no-play`
- `hypnotts-author new`, `hypnotts-author import antwoord.txt --play`, `hypnotts-author clipboard --play`
- `hypnotts-author doctor`, `hypnotts-author profile`

## Packages and dependencies

| Package | Version | APT dependencies |
|---|---|---|
| hypnotts-wijsamen | 4.0.1-3 | bash, python, python-pip, ffmpeg, mpv, ca-certificates |
| hypnotts-author-wijsamen | 1.0.0-1 | python, hypnotts-wijsamen (>= 4.0.1-3) |

Edge TTS >= 7.3.1 is an explicitly installed Python dependency. A reliable online TTS connection is still required; neither the APT packages nor offline smoke tests prove it will work on every Android device.

The original 4.0.1-2 and 1.0.0 packages are in `archive/` with their original checksums, **not recommended for fresh installation**. The newer package revisions retain the original renderer and Author functionality, declare the missing APT dependencies, improve legacy backup filenames, and include MIT licensing. CLI versions remain 4.0.1 and 1.0.0.

## Build and validate

The source extracted from the originals and the revised package metadata are under `src/`. On a Linux host with Bash, GNU coreutils, dpkg-deb, tar, gzip and Python 3:

```bash
bash build.sh
sha256sum -c SHA256SUMS
bash tests/smoke.sh
```

The smoke test checks offline version reporting, compiler, preview, Author import, and lint rejection in an isolated HOME. It is not a full Android install or live rendering test.

## TUR contribution

See [SUBMIT-TUR.md](SUBMIT-TUR.md) for the ready-to-apply [submission patch](tur-submission.patch) and exact PR steps.

Copy the directories in `tur/` to the TUR repository's `tur/` directory. The recipes use SHA-256-verified source tarballs in `sources/`. From the TUR repository with its documented build environment configured:

```bash
TERMUX_INSTALL_DEPS=true ./build-package.sh -a aarch64 hypnotts-wijsamen
TERMUX_INSTALL_DEPS=true ./build-package.sh -a aarch64 hypnotts-author-wijsamen
```

Both packages are platform-independent. TUR still needs to accept, build and publish them. Only after publication is this installation available:

```bash
pkg install tur-repo
pkg update
pkg install hypnotts-wijsamen hypnotts-author-wijsamen
python -m pip install 'edge-tts>=7.3.1'
```

License: MIT (see LICENSE). Third-party dependencies retain their own licenses.


## WijSAmen Schermbundel en pakketbron

Het pakket **wijsamen-schermbundel** maakt op verzoek met een bestaande, door jou toegestane Shizuku/rish-verbinding schermafbeeldingen en bewaart elke sessie als één ZIP. Start en stop kunnen via knoppen in het Android-meldingenpaneel terwijl ChatGPT actief is. Zie de [Nederlandse handleiding](src/schermbundel/share/doc/wijsamen-schermbundel/README.md).

Eerste installatie in standaard Termux:

```bash
pkg install curl
curl -fL https://raw.githubusercontent.com/ikbenra/WijSAmen-/main/termux-repo/installeer-wijsamen-bron.sh -o "$PREFIX/tmp/wijsamen-bron.sh" && bash "$PREFIX/tmp/wijsamen-bron.sh"
```

De bron is een **lokaal ondertekende APT-spiegel** van onze pakketten op GitHub. Het installatieprogramma haalt de pakketten via HTTPS op, controleert hun SHA-256 met de lijst op GitHub en ondertekent de APT-index met een sleutel die op jouw telefoon wordt gemaakt. Die lokale ondertekening bewijst op zichzelf niet wie de GitHub-bestanden heeft gepubliceerd; daarvoor vertrouw je de GitHub-verbinding en deze repository. De privésleutel blijft in de privéopslag van Termux.

Nieuwe GitHub-versies ophalen gaat met:

```bash
wijsamen-repo-sync
pkg update
pkg upgrade
```

De bron wordt niet automatisch gesynchroniseerd bij elke gewone `pkg update`. De bestaande HypnoTTS-pakketten blijven ook in de spiegel beschikbaar.

Voor de meldingsknoppen zijn de bijpassende Termux:API Android-app en meldingsrechten nodig. Voor schermafbeeldingen moeten Shizuku en de geëxporteerde rish-shell al werken. De doelwaarde van twee beelden per seconde, schermtoegang en meldingsacties vereisen nog een proef op het eigen Android-toestel.

