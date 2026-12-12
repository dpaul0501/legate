"""The attestation. Always qualified by coverage; never a bare PASS.

An attestation that implies completeness it does not have is the failure this
whole tool exists to catch, so coverage and ranked unknowns are first-class.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from .graph import TrustGraph, Unknown
from .policy import Violation


@dataclass
class Attestation:
    graph: TrustGraph
    violations: list[Violation] = field(default_factory=list)

    @property
    def verdict(self) -> str:
        return "FAIL" if self.violations else "PASS"

    def render(self) -> str:
        cov = self.graph.coverage()
        ranked = [u for u in self.graph.rank_unknowns() if u.severity > 0]
        lines = [f"{self.verdict} - at {cov.pct}% coverage",
                 f"  verified {cov.verified} / known-unknown {cov.known_unknown} / "
                 f"unassessed {cov.unassessed} of {cov.total} boundaries"]
        if self.violations:
            lines.append("  violations:")
            for v in self.violations:
                lines.append(f"    - [{v.policy_id}] {v.detail}")
        if ranked:
            lines.append("  blind spots, ranked by the authority they gate:")
            for u in ranked[:8]:
                lines.append(f"    - ({u.severity:.0f}) {u.node_id}: {u.why} -> {u.ask}")
        lines.append("  NOTE: coverage is of the trust surface we could identify; "
                     "completeness of the surface itself is not guaranteed.")
        return "\n".join(lines)
