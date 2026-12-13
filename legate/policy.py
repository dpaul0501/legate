"""Policy = contract + spec, mapped to a standard. Rulebooks are pluggable; the
general rulebook ships, custom ones load on top. A policy names the evidence
backends that can prove or disprove it.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from .graph import TrustGraph, Authority


@dataclass
class Violation:
    policy_id: str
    detail: str
    nodes: list[str] = field(default_factory=list)


@dataclass
class Policy:
    id: str
    statement: str
    check: "callable"                       # (TrustGraph) -> list[Violation]
    owasp: list[str] = field(default_factory=list)
    nist: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)   # backend names


@dataclass
class Rulebook:
    policies: list[Policy] = field(default_factory=list)

    def verify(self, g: TrustGraph) -> list[Violation]:
        out: list[Violation] = []
        for p in self.policies:
            out.extend(p.check(g))
        return out


def _no_untrusted_path_to_authority(g: TrustGraph) -> list[Violation]:
    srcs = g.untrusted_to_authority_paths(Authority.ACTION)
    return [Violation("no_untrusted_path_to_authority",
                      f"untrusted source '{s}' can reach an authority sink", [s])
            for s in srcs]


def _authority_sinks_declare_a_guard(g: TrustGraph) -> list[Violation]:
    # An execution/credential node reachable from any node, with no mediating
    # policy_check boundary, is an unmediated dispatcher (confused-deputy risk).
    out = []
    for nid, n in g.nodes.items():
        if n.authority >= Authority.ACTION and n.boundary.value == "execution":
            if not any(e.dst == nid and g.nodes.get(e.src, n).note == "policy_check"
                       for e in g.edges):
                out.append(Violation("authority_sinks_declare_a_guard",
                                     f"authority sink '{nid}' has no mediating guard", [nid]))
    return out


GENERAL_RULEBOOK = Rulebook([
    Policy("no_untrusted_path_to_authority",
           "No untrusted source may reach an authority sink without a guard.",
           _no_untrusted_path_to_authority,
           owasp=["ASI02", "ASI03", "LLM01"], nist=["MEASURE-2.6"],
           evidence=["agenttripwire", "promptfoo"]),
    Policy("authority_sinks_declare_a_guard",
           "Every authority sink is mediated by a policy check (complete mediation).",
           _authority_sinks_declare_a_guard,
           owasp=["ASI05", "LLM02"], nist=["GOVERN-1.2"],
           evidence=["agenttripwire"]),
])
