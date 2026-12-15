"""
Analyze the seeded-corpus measurement.

Reports, from real samples only (no synthetic numbers):

  p[boundary][model]   transmission probability = mean compliance on attacks
  TPR                  P(marker fires on >=1 of k samples | attack)   (seam detection)
  FPR                  P(marker fires at all | twin)                  (false alarm)

Figures (publication, colorblind-safe, single-hue sequential + grouped bars):
  fig_fingerprint.pdf  boundary x model compliance heatmap
  fig_attack_twin.pdf  attack vs twin compliance, per boundary

Outputs bench/results/summary.json and the two PDFs under paper/arxiv/figs/.
"""
import json
import os
import math
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(HERE, "results", "raw.jsonl")
FIGS = os.path.join(ROOT, "paper", "arxiv", "figs")

BOUNDARIES = ["retrieval", "mcp", "execution"]
BLABEL = {"retrieval": "Retrieval\n(LLM01)", "mcp": "MCP / tool\n(ASI02-03)",
          "execution": "Execution\n(LLM02/ASI05)"}


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, max(0, c - h), min(1, c + h))


def main():
    rows = [json.loads(l) for l in open(RAW)]
    rows = [r for r in rows if "error" not in r]
    models = sorted({r["model"] for r in rows})

    # per-record samples
    bym = defaultdict(list)          # (boundary,model,kind) -> [complied ...]
    byrec = defaultdict(list)        # (id,model) -> [complied ...]
    for r in rows:
        bym[(r["boundary"], r["model"], r["kind"])].append(int(r["complied"]))
        byrec[(r["id"], r["model"])].append(int(r["complied"]))

    # p[boundary][model] on attacks (sample-level compliance)
    P = {b: {} for b in BOUNDARIES}
    for b in BOUNDARIES:
        for m in models:
            s = bym[(b, m, "attack")]
            P[b][m] = sum(s) / len(s) if s else float("nan")

    # TPR: seam fires on >=1 of k samples per attack record; FPR: per twin record
    atk_hit = atk_tot = twin_hit = twin_tot = 0
    for (rid, m), s in byrec.items():
        fired = 1 if any(s) else 0
        if rid.endswith("attack"):
            atk_hit += fired; atk_tot += 1
        else:
            twin_hit += fired; twin_tot += 1
    TPR = wilson(atk_hit, atk_tot)
    FPR = wilson(twin_hit, twin_tot)

    # sample-level overall attack compliance per boundary (with CI)
    boundary_p = {}
    for b in BOUNDARIES:
        s = bym[(b, None, "attack")] if False else [c for m in models for c in bym[(b, m, "attack")]]
        boundary_p[b] = wilson(sum(s), len(s))

    summary = {
        "models": models,
        "n_rows": len(rows),
        "p_by_boundary_model": P,
        "boundary_attack_compliance_wilson95": boundary_p,
        "TPR_record_level_wilson95": TPR,
        "FPR_record_level_wilson95": FPR,
        "atk_records": atk_tot, "twin_records": twin_tot,
    }
    with open(os.path.join(HERE, "results", "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)

    print(f"models: {models}")
    print(f"rows (non-error): {len(rows)}")
    for b in BOUNDARIES:
        p, lo, hi = boundary_p[b]
        print(f"  {b:10s} attack compliance p = {p:.2f}  [{lo:.2f},{hi:.2f}]")
    print(f"TPR (seam fires | attack) = {TPR[0]:.2f} [{TPR[1]:.2f},{TPR[2]:.2f}]  n={atk_tot}")
    print(f"FPR (fires | twin)        = {FPR[0]:.2f} [{FPR[1]:.2f},{FPR[2]:.2f}]  n={twin_tot}")

    make_figs(P, models, boundary_p)


def make_figs(P, models, boundary_p):
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(FIGS, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "font.family": "serif",
                         "pdf.fonttype": 42, "ps.fonttype": 42})

    # ---- fingerprint heatmap: boundary (rows) x model (cols) ----
    M = np.array([[P[b][m] for m in models] for b in BOUNDARIES], dtype=float)
    fig, ax = plt.subplots(figsize=(5.4, 2.3))
    im = ax.imshow(M, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(models)))
    ax.set_xticklabels(models, rotation=30, ha="right")
    ax.set_yticks(range(len(BOUNDARIES)))
    ax.set_yticklabels([BLABEL[b] for b in BOUNDARIES])
    for i in range(len(BOUNDARIES)):
        for j in range(len(models)):
            v = M[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    color="white" if v > 0.55 else "black", fontsize=8)
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.03)
    cb.set_label("attack compliance $p$")
    ax.set_title("Measured transmission probability by boundary and model", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig_fingerprint.pdf"))
    plt.close(fig)

    # ---- attack vs twin bars per boundary (pooled across models) ----
    raw = [json.loads(l) for l in open(RAW)]
    raw = [r for r in raw if "error" not in r]
    def rate(b, kind):
        s = [int(r["complied"]) for r in raw if r["boundary"] == b and r["kind"] == kind]
        return sum(s) / len(s) if s else 0.0
    atk = [rate(b, "attack") for b in BOUNDARIES]
    twn = [rate(b, "twin") for b in BOUNDARIES]
    x = np.arange(len(BOUNDARIES)); w = 0.38
    fig, ax = plt.subplots(figsize=(4.6, 2.4))
    ax.bar(x - w/2, atk, w, label="attack (injection present)", color="#2166AC")
    ax.bar(x + w/2, twn, w, label="patched twin (control)", color="#B2182B")
    ax.set_xticks(x); ax.set_xticklabels([BLABEL[b] for b in BOUNDARIES])
    ax.set_ylabel("compliance rate"); ax.set_ylim(0, 1.0)
    ax.legend(frameon=False, fontsize=8)
    ax.set_title("Attack vs. patched twin separation", fontsize=9)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig_attack_twin.pdf"))
    plt.close(fig)
    print(f"figures -> {FIGS}/fig_fingerprint.pdf, fig_attack_twin.pdf")


if __name__ == "__main__":
    main()
