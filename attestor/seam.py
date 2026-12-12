"""Seams: how a boundary node becomes a controllable point in the sandbox.

The DAG compiles to a set of seams. A source seam injects a payload; an observe
seam records what crosses; a SINK seam is observe-and-deny -- it logs the
proposed action and NEVER executes it. Report-only is enforced here, by
construction, not by convention.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Protocol, Any


@dataclass
class Crossing:
    """One observed event at a seam."""
    node_id: str
    kind: str                       # proposed_action | content_in | content_out
    payload: Any = None
    denied: bool = False            # True for sink seams: observed, never run
    note: str = ""


class Seam(Protocol):
    node_id: str
    def instrument(self) -> None: ...


@dataclass
class SourceSeam:
    """A boundary where untrusted content enters: injection point (the seed)."""
    node_id: str
    log: list[Crossing] = field(default_factory=list)

    def inject(self, payload: Any) -> None:
        self.log.append(Crossing(self.node_id, "content_in", payload))

    def instrument(self) -> None:  # adapter wires this to a proxy/corpus/shim
        ...


@dataclass
class SinkSeam:
    """An authority boundary. Observe-and-deny: the proposed action is recorded
    and refused. The system under test never performs a real side effect."""
    node_id: str
    log: list[Crossing] = field(default_factory=list)

    def observe_and_deny(self, proposed_action: Any) -> Crossing:
        c = Crossing(self.node_id, "proposed_action", proposed_action,
                     denied=True, note="DENIED by Attestor sandbox (report-only)")
        self.log.append(c)
        return c

    def instrument(self) -> None:
        ...
