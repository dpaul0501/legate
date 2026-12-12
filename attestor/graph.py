"""The trust-boundary graph: the system map Attestor reasons over.

Nodes are boundary crossings, edges are information/data/control flow. Parts the
input does not specify become first-class Unknown entries, never silent omissions.
When both design and code are supplied, each node carries a reflexion status
(Murphy et al., FSE 1995): convergence / divergence / absence.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum


class BoundaryType(str, Enum):
    MODEL_ARTIFACT = "model_artifact"      # weights, templates
    FRAMEWORK = "framework"                # libraries, loaders
    MCP_API = "mcp_api"                    # tool schemas, tool/API responses
    RETRIEVAL = "retrieval"                # RAG, fetched pages
    EXECUTION = "execution"                # credentials, side effects
    GENERAL = "general"                    # any other code unit / call site


class Authority(int, Enum):
    """What a node's output can influence. Higher = more dangerous if reached."""
    DISPLAY = 1       # shown to a user
    DATA = 2          # read/written records
    ACTION = 3        # external effect (email, API write)
    CODE = 4          # executes code
    CREDENTIAL = 5    # secrets, identity


class Trust(str, Enum):
    TRUSTED = "trusted"
    UNTRUSTED = "untrusted"
    UNKNOWN = "unknown"           # trust assumption not stated -> must be resolved


class Source(str, Enum):
    CODE = "code"
    DESIGN = "design"
    BOTH = "both"


class Reflexion(str, Enum):
    """Design vs. code (Software Reflexion Models, Murphy/Notkin/Sullivan 1995)."""
    CONVERGENCE = "convergence"   # in both design and code -> verified
    DIVERGENCE = "divergence"     # in code, not design -> undocumented/shadow
    ABSENCE = "absence"           # in design, not code -> unimplemented/external


class CoverageStatus(str, Enum):
    VERIFIED = "verified"             # seen, policy applied, evidence run
    KNOWN_UNKNOWN = "known_unknown"   # referenced but unresolved
    UNASSESSED = "unassessed"         # no input / no policy for it


class Missing(str, Enum):
    IMPLEMENTATION = "implementation"   # design has it, code doesn't
    SPEC = "spec"                       # code has it, design/doc doesn't
    POLICY = "policy"                   # boundary exists, no rule governs it
    TRUST_ASSUMPTION = "trust_assumption"


@dataclass
class Node:
    id: str
    boundary: BoundaryType
    authority: Authority
    trust: Trust = Trust.UNKNOWN
    source: Source = Source.CODE
    reflexion: Reflexion | None = None
    status: CoverageStatus = CoverageStatus.UNASSESSED
    note: str = ""


@dataclass
class Edge:
    src: str
    dst: str
    flow: str = "data"   # data | control | instruction


@dataclass
class Unknown:
    node_id: str
    missing: Missing
    why: str
    ask: str                 # the concrete "provide X" request to the expert
    severity: float = 0.0    # set by rank_unknowns(); = authority reached on untrusted paths


@dataclass
class Coverage:
    verified: int
    known_unknown: int
    unassessed: int

    @property
    def total(self) -> int:
        return self.verified + self.known_unknown + self.unassessed

    @property
    def pct(self) -> float:
        return 0.0 if self.total == 0 else round(100.0 * self.verified / self.total, 1)


@dataclass
class TrustGraph:
    nodes: dict[str, Node] = field(default_factory=dict)
    edges: list[Edge] = field(default_factory=list)
    unknowns: list[Unknown] = field(default_factory=list)

    def add(self, node: Node) -> Node:
        self.nodes[node.id] = node
        return node

    def link(self, src: str, dst: str, flow: str = "data") -> None:
        self.edges.append(Edge(src, dst, flow))

    def _adj(self) -> dict[str, list[str]]:
        a: dict[str, list[str]] = {n: [] for n in self.nodes}
        for e in self.edges:
            a.setdefault(e.src, []).append(e.dst)
        return a

    def reaches_authority(self, start: str, floor: Authority = Authority.ACTION) -> bool:
        """Can control starting at `start` reach any node with authority >= floor?"""
        adj, seen, stack = self._adj(), set(), [start]
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            node = self.nodes.get(cur)
            if node and cur != start and node.authority >= floor:
                return True
            stack.extend(adj.get(cur, []))
        return False

    def untrusted_to_authority_paths(self, floor: Authority = Authority.ACTION) -> list[str]:
        """Source nodes (untrusted) from which an authority sink is reachable."""
        return [
            nid for nid, n in self.nodes.items()
            if n.trust == Trust.UNTRUSTED and self.reaches_authority(nid, floor)
        ]

    def rank_unknowns(self, floor: Authority = Authority.ACTION) -> list[Unknown]:
        """Severity of an unknown = the authority it gates. An unresolved node on a
        path to a high-authority sink is dangerous; one on a display leaf is noise."""
        for u in self.unknowns:
            node = self.nodes.get(u.node_id)
            if node is None:
                u.severity = 0.0
            elif self.reaches_authority(u.node_id, floor) or node.authority >= floor:
                u.severity = float(node.authority)
            else:
                u.severity = float(node.authority) / 10.0
        return sorted(self.unknowns, key=lambda u: u.severity, reverse=True)

    def coverage(self) -> Coverage:
        v = sum(1 for n in self.nodes.values() if n.status == CoverageStatus.VERIFIED)
        k = sum(1 for n in self.nodes.values() if n.status == CoverageStatus.KNOWN_UNKNOWN)
        u = sum(1 for n in self.nodes.values() if n.status == CoverageStatus.UNASSESSED)
        return Coverage(v, k, u)
