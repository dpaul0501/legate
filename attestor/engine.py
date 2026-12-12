"""The coding-agent engine. Attestor does not ship a universal static analyzer;
it directs a coding agent (Claude Code / Codex / OpenCode) to read THIS system
and build THIS graph. Vendor-plural on purpose -- neutrality matters for adoption.

Input contract: system design (HLD/LLD) OR code -- at least one is required;
both is better, because the design-vs-code reflexion diff is itself a finding.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol
from .graph import TrustGraph


class CodeAgent(Protocol):
    name: str
    def run(self, prompt: str) -> str: ...


@dataclass
class SystemInput:
    code_path: str | None = None
    design_docs: list[str] | None = None     # HLD/LLD paths or text

    def __post_init__(self) -> None:
        if not self.code_path and not self.design_docs:
            raise ValueError(
                "Attestor needs at least one of: a codebase or a system design. "
                "Neither was provided, so there is no system to map.")

    @property
    def has_both(self) -> bool:
        return bool(self.code_path) and bool(self.design_docs)


def extract_graph(inp: SystemInput, agent: CodeAgent) -> TrustGraph:
    """Drive the coding agent to produce a TrustGraph. The agent's output is a
    HYPOTHESIS: the expert reviews it (the Inspect step) before it is trusted.

    Not yet implemented -- this is the engine seam the reference build fills.
    When both code and design are present, the agent is asked to classify each
    node convergence/divergence/absence and emit unresolved references as
    first-class Unknowns, never silent omissions.
    """
    raise NotImplementedError(
        "extract_graph drives a coding agent over the system input; wire a "
        "CodeAgent adapter (Claude Code / Codex / OpenCode) to implement it.")
