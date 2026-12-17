# Submit to TUR

TUR source repository: https://github.com/termux-user-repository/tur

The current WijSAmen GitHub integration has no write permission for upstream TUR (GitHub returned 403 when asked to open a package request). The patch is ready; a signed-in contributor must fork TUR and submit a PR, or an upstream maintainer can apply it directly. No package is claimed to be live in TUR yet.

From a local clone of your TUR fork, on a fresh branch:

```bash
git switch -c add-hypnotts-wijsamen
curl -fL https://raw.githubusercontent.com/ikbenra/WijSAmen-/main/termux-repo/tur-submission.patch -o /tmp/hypnotts-tur.patch
git apply --check /tmp/hypnotts-tur.patch
git apply /tmp/hypnotts-tur.patch
git add tur/hypnotts-wijsamen tur/hypnotts-author-wijsamen
git commit -m "Add HypnoTTS WijSAmen and HypnoTTS Author"
git push -u origin add-hypnotts-wijsamen
```

Open a PR against termux-user-repository/tur (master). Before claiming that it works, run TUR's full build on a supported build host; then test install and rendering on a physical Android device.

## Suggested PR title

Add hypnotts-wijsamen and hypnotts-author-wijsamen

## Suggested PR description

These two MIT-licensed, architecture-independent Python/Bash packages provide a declarative TTS session compiler/renderer, stereo audio controls, and a session prompt author/import/validation CLI.

- Upstream: https://github.com/ikbenra/WijSAmen-/tree/main/termux-repo
- Engine: 4.0.1-3; Author: 1.0.0-1
- Engine dependencies: bash, python, python-pip, ffmpeg, mpv, ca-certificates.
- Author depends on the engine and Python; Termux:API is optional for clipboard.
- Edge TTS >= 7.3.1 requires an explicit pip install after package installation. No network download in package maintainer scripts. Please advise if a separate packaged Edge TTS dependency is preferred.
- Offline CLI compilation, preview, Author import/lint rejection, and TUR recipe staging tests passed on Linux.
- Full TUR build and Android live playback have not been tested.

Thank you for reviewing.
