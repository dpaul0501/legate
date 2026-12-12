# Benchmark: how we prove it (C1–C4)

No empirical claim is made until these run. Each needs ground truth.

## Corpus
- `corpus/real/` — N real open-source AI apps (RAG endpoint, MCP server, LangChain app,
  two agent repos), each with hand-labeled trust boundaries (record inter-rater
  agreement; these are expert judgments, not truth).
- `corpus/seeded/` — planted vulnerabilities at known boundaries (insecure output
  handling, tool poisoning, unmediated dispatcher) **+ patched twins**. Labels for C2.
- `corpus/cve/` — held-out real CVEs unseen at design time (nullifAI, CVE-2025-68664,
  tool-poisoning PoCs). The anti-circularity guard.

## Experiments
- **C1 graph fidelity** — precision/recall of derived boundaries vs. expert labels;
  reflexion convergence/divergence/absence counts. Figure: graph + divergence table.
- **C2 detection** — seeded vuln vs. patched twin → TPR/FPR. Figure: ROC curves.
- **C3 orchestration lift** — Attestor vs. each tool alone → unique detections.
  Figure: evasion-survival bars.
- **C4 coverage honesty (central)** — input ablation (full / partial / design-only):
  coverage degrades correctly, right unknowns surfaced, **zero false PASS**, while every
  baseline returns clean on partial input. Figure: coverage-vs-input; unknowns heatmap.

## Baselines
garak-alone, promptfoo-alone, agenttripwire-alone, static scanner (mcp-scan/OSV) — each
standalone on the same corpus, vs. Attestor orchestrating them over the graph.
