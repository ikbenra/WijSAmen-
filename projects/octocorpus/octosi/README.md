# OctoSi | Generational Knowledge Line

**Open research prototype. Python standard library only.** Part of [WijSAmen / OctoCorpus](../README.md).

OctoSi explores a simple question: **can a traceable, revisable, external knowledge archive help successive simulated generations learn without overwriting their own observations?**

This is **not** silicon-based animal neurology, a living organism, a trained AI model, a claim of animal consent, or a method for modifying octopus reproduction. At present, it is reproducible software using invented data.

## Start in under a minute

Install Python 3.10+ and run these commands from this directory. No accounts, packages, API keys, or network access required.

```bash
python octosi.py
python sinetwork.py
python -m unittest discover -s . -p 'test_*.py' -v
```

Expected: two JSON demo reports and **13 passing tests**. Demo 1 offers older fictional generation records only if the software flag `opt_in=True`. Demo 2 shows associative recall and subsequent updating with new local evidence without rewriting the original record. **Software opt-in is not informed animal consent.**

## What works today

| Module | Demonstrated | Not proven |
|---|---|---|
| `octosi.py` | In-memory append-only record sequence, SHA-256 chain, provenance fields, older-generation filtering and JSON export | Tamper-proof storage, authentic signatures, living neural memory or animal behavior |
| `sinetwork.py` | Simple associative memory, source references, local corrections and optional knowledge offers | Biological neurons, calibrated confidence, general intelligence or learning by octopuses |
| `test_*.py` | 13 standard-library software checks | Physical or biological validation |

The archive **exports JSON but does not yet support validated import or restart**. Hashes detect simple edits but not malicious reconstruction of an entire chain. See [RESEARCH.md](RESEARCH.md).

## Build with us, without gatekeeping

Anyone can fork, modify, experiment with a different model and propose improvements. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [STARTER_TASKS.md](STARTER_TASKS.md). Reports of failures, smaller test cases, translations, documentation and reproducible comparisons are all welcome.

Good first contributions include verified save/load, matched synthetic benchmark conditions, an independent learner policy for accepting or rejecting suggestions, and JSON interfaces between independent simulated processors.

The [C / Si / SiC+N triad research](https://github.com/ikbenra/WijSAmen-/pull/15) is a **separate** development branch. OctoSi neither overwrites that branch nor imports private PlanUS continuity data.

## Research principles

- Preserve original records. Add corrections; never silently rewrite history.
- Local simulated learners can reject offers and form their own conclusions.
- Document both improvements and failures; evaluate with unseen test cases.
- No live-animal interaction, hormonal intervention, reproduction manipulation or unsupervised deployment.
- No private chat transcripts, credentials, personal records or copyrighted third-party material in public commits.

**Nederlands:** Dit is een openbaar en zelfstandig uitvoerbaar onderzoeksprototype voor kenniscontinuïteit tussen gesimuleerde generaties. Anderen mogen zelf onderzoek doen, uitbreidingen bouwen, fouten melden en bijdragen voorstellen. Werkelijk dieronderzoek valt buiten dit project.

**License:** [MIT for this OctoSi subproject](LICENSE) only. No license grant is made for unrelated WijSAmen components.
