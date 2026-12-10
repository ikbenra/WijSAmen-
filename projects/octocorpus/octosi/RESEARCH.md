# Open research map and evidence boundaries

**Status:** synthetic software, not experimental biology and not a claim about a new living species.

## Questions worth testing

1. Can an external, versioned archive preserve knowledge across independent simulated generations without changing their original records?
2. When is inherited information useful, harmful or simply wasteful?
3. Can a local learner reject, reevaluate, correct or ignore offered recommendations while retaining their historical provenance?
4. How might heterogeneous C/Si/SiC+N processors share information without centralizing all control or destroying local state?

## Scientific method

Use matched task budgets and identical input seeds for a **no mentor**, **correct mentor**, **outdated mentor**, **contradictory mentor** and **independently correcting learner**. Report errors, memory size, runtime, recovery behavior and negative cases. Separate training cases from previously unseen evaluations. Document alternatives and failed hypotheses.

The `relative_support` metric is a deliberately simple ratio, **not a calibrated probability**. The `SiArchive` currently exists in memory and JSON export alone is not a validated recovery system. The hash chain is an integrity aid, not authentication or an external trust anchor. Before claiming continuity, implement verified import, stable checkpoints, crash/restart replay and independent anchoring of digests.

## Relationship to OctoCorpus

[PR #15](https://github.com/ikbenra/WijSAmen-/pull/15) explores an independent C / Si / SiC+N triad with a shared head. OctoSi is a standalone software baseline for inherited information. The material names are **research hypotheses / architecture labels**, not evidence that carbon, silicon, silicon carbide or nitrogen alone constitutes a biological brain.

## Biological and historical limits

An `opt_in` flag is not an animal's consent. Delaying reproduction and transferring information across generations are **different** scientific questions. No manipulation of lifespan, hormones, reproduction or live animals is included. Hypothetical ancient evolutionary trajectories are computational counterfactuals, not interventions in the geological past.

## Reproduction command

```bash
python -m unittest discover -s . -p 'test_*.py' -v
```

Every new behavioral claim needs a clear baseline, tests and a failure criterion.
