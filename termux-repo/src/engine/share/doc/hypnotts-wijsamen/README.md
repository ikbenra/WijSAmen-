# HypnoTTS WijSAmen package

Bevat:

- `hypnotts3`: audio-engine met Edge-TTS, stereo/dichotische regie, binaural, tonen, noise en audio-mix.
- `hypnotts4`: netwerk/compilerlaag met layers, proof, probes, chains, cue-response en transfer.
- `hypnotts-doctor`: preflight die ontbrekende software/configuratie detecteert en concrete herstelcommando's toont.
- `hypnotts-setup`: begeleide setup; `--fix-core`, `--online` en `--storage`.

## Eerste controle

```sh
hypnotts-doctor
```

Voor een echte online stemtest:

```sh
hypnotts-doctor --online
```

Als kernonderdelen ontbreken:

```sh
hypnotts-setup --fix-core
```

Als gedeelde opslag nog niet beschikbaar is:

```sh
hypnotts-setup --storage
```

## Renderen

```sh
hypnotts4 sessie.hypx -o sessie.m4a --no-play
```

De wrapper voert vóór een echte render automatisch de vereiste preflight uit. Compile-only, lint, architectuur en preview blijven bruikbaar zonder volledige audio-runtime.
