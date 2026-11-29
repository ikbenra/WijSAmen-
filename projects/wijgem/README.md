# WijGem Optical Lab
Research prototype, not a gemstone certificate. Android A52s / Termux / Shizuku.
Run probe.sh locally to inventory camera capabilities. Do not publish raw dumps (may contain device metadata). Capture fixed white balance, low ISO, multiple angles, RAW if available; avoid clipped highlights. Compare known diamond, moissanite and CZ with matched cut and size. Double refraction is orientation-dependent; absence is not evidence of diamond. RGB dispersion is confounded by cut, lighting and lens aberration.
Roadmap: native Camera2 capture with explicit permission, exposure/focus brackets and torch; register frames; detect persistent doubled facet junctions; calibrate against known stones; blind held-out validation; abstain when uncertain. No cloud upload by default.
