# Legate

*LLM & agent Evidence-Graph Attestation of Trust-boundary Exposure*

**Trust-boundary conformance testing for AI-integrated software.**
Expert-driven · pluggable · report-only.

Governments write AI policy but cannot implement or verify it at scale, and the
organizations deploying AI cannot staff a safety team per application. Legate takes a
government, a regulator, or their partner from **0 → 1** on assessing a specific AI
application — then lets their experts extend it.

It reads an AI system (its design and/or code), derives the **trust-boundary graph**,
compiles that graph into an instrumented **sandbox**, runs existing tools as evidence,
and emits a **conformance attestation** mapped to OWASP and NIST — one that is honest
about what it could not see.

The object of analysis is the whole **AI system**. An autonomous agent, if present, is
one subsystem of it — not the whole story.

## What it does

| Verb | What happens |
|---|---|
| **Inspect** | a coding agent (Claude Code / Codex / OpenCode) reads the system and builds the trust-boundary map; the expert reviews and corrects it |
| **Run** | the graph compiles to a sandbox; benchmarks and the expert's own tools run inside it; authority sinks observe-and-deny (nothing real executes) |
| **Report** | a conformance attestation — per boundary, per control, mapped to OWASP/NIST, qualified by coverage, with blind spots ranked by danger |
| **Develop / integrate** | BYO tools, APIs, REST probes; the coding agent writes the integration glue |

## Two modes

- **Hands-free** — point it at a system, get an audit with coverage. For a safety officer.
- **Developer** — run it, write custom probes and policies, build on top. For assurance teams.

## Status (honest)

| Part | State |
|---|---|
| Core abstractions — graph, seams, policy/rulebook, coverage report | **built** (`legate/`, runnable: `python examples/demo.py`) |
| Behavioral backend — the tool-calling seam | **built** — [agenttripwire](https://github.com/dpaul0501/agenttripwire) |
| Coding-agent graph extractor (`engine.extract_graph`) | **interface defined, not implemented** |
| garak / promptfoo / static-scanner adapters | **stubs** |
| Empirical evaluation (C1–C4) | **designed, not run** — see `bench/` and `paper/` |

This repo makes **no empirical claims yet**. The numbers come from running `bench/`,
not from this README.

## Stands on giants

Agent/LLM security is classical computer security in a new medium: the confused deputy
(Hardy 1988), information-flow control (Denning 1976), least privilege and complete
mediation (Saltzer & Schroeder 1975; Anderson 1972), noninterference (Goguen & Meseguer
1982), attack graphs (Phillips & Swiler 1998), and software reflexion models (Murphy et
al. 1995). See `paper/legate.md`.

## Layout

```
legate/      core: graph, seam, policy, report, engine, backends/
bench/         the corpus spec + the four experiments (C1–C4) + baselines
paper/         the paper draft (theoretical + empirical design)
docs/          the mission and the leaderboard concept
examples/      runnable demo
```

MIT licensed.
