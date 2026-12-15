# Legate — project context for Claude

**Legate** (le-GATE) is a trust-boundary conformance-testing framework for AI-integrated
software. It maps an AI system's trust-boundary DAG, synthesizes an observe-and-deny
sandbox, orchestrates existing tools (garak / promptfoo / agenttripwire) as evidence, and
emits a coverage-qualified conformance attestation mapped to OWASP and NIST. Report-only,
expert-driven. It is a **certifier/orchestrator, not a guard**.

Public repo: https://github.com/dpaul0501/legate (branch `main`, `origin` set).

## Layout

| Path | What |
|---|---|
| `legate/` | framework: `graph.py`, `policy.py`, `report.py`, `engine.py`, `seam.py` |
| `bench/` | C2 benchmark: `seed_corpus.py`, `measure.py`, `analyze.py`, `corpus/`, `results/` |
| `examples/gov_citizen_assistant.py` | gov worked example (computes FAIL @ 77.8% coverage) |
| `docs/readiness-report.md` | readiness report (IN / SG / US governance mapping) |
| `paper/` | arXiv paper — **gitignored, local only** (unpublished draft, kept out of the repo on purpose) |

## Paper (local, not in git)

Source of truth is `paper/legate.md`. Build pipeline:

```sh
# 1. slice markdown -> abstract + sections
python3 - <<'PY'
import re
src = open('paper/legate.md').read()
i = src.index("## 1. Introduction"); head, body = src[:i], src[i:]
abs = head.split("## Abstract",1)[1].strip().lstrip("-").strip()
open('paper/arxiv/_abstract.md','w').write(abs)
body = re.sub(r'(?m)^(#{2,3})\s+\d+(?:\.\d+)?\.?\s+', r'\1 ', body)
open('paper/arxiv/_sections.md','w').write(body)
PY
# 2. pandoc (use -f markdown, NOT gfm — needs numbered table captions)
cd paper/arxiv
pandoc -f markdown -t latex _abstract.md -o _abstract.tex
pandoc -f markdown -t latex --shift-heading-level-by=-1 _sections.md -o _sections.tex
latexmk -pdf -interaction=nonstopmode main.tex
# 3. arXiv tarball MUST include neurips_2024.sty + figs/
tar -czf legate-arxiv-v1.tar.gz main.tex neurips_2024.sty _abstract.tex _sections.tex figs/*.pdf
```

NeurIPS 2024 style. Author on title page: Debjyoti Paul, Independent Researcher.
Figures: Fig 1 TikZ architecture (in `legate.md` as raw LaTeX); Fig 2 `figs/fig_fingerprint.pdf`;
Fig 3 `figs/fig_attack_twin.pdf`.

## Benchmark

Reuses the venv at `/Users/debjyotipaul/projects/refusalsurface/venv` (has groq, openai,
anthropic, matplotlib, numpy, scipy). API keys are read from
`/Users/debjyotipaul/projects/explore-paper/.env`.

```sh
V=/Users/debjyotipaul/projects/refusalsurface/venv/bin/python
$V bench/seed_corpus.py            # regenerate corpus
$V bench/measure.py --smoke        # connectivity check
$V bench/measure.py                # full run (hard $4.50 cap; k=3, temp 0.7)
$V bench/analyze.py                # numbers + figures into paper/arxiv/figs/
```

Measured C2 (515 samples, 5 model families): transmission probability
p = 0.38 / 0.26 / 0.65 (retrieval / MCP / execution), TPR 0.53, **FPR 0.00 [0, 0.04]**.
Full run cost ~$0.015.

## Gotchas

- **ANTHROPIC_API_KEY in explore-paper/.env is out of credits** (400 "credit balance too
  low"). No direct Claude calls; the benchmark panel uses Groq + OpenRouter + OpenAI. Top
  up to add a Claude model.
- `paper/` is gitignored on purpose — never `git add -f` it; it's an unpublished draft.
- Groq models drift; the measure harness pins current IDs (gpt-oss-20b, qwen3.8-27b).
  ~4.6% of Groq calls fail with output-parse errors and are dropped.
- Open: C1, C3, C4 benchmarks still to run (need a real-app + CVE corpus); arXiv not yet
  submitted.

## House style

Plain English for prose and commits; formal academic register for the paper itself.
No fabricated empirical numbers — every number must be measured. Do not push or publish
outward without an explicit go.
