"""Attestor (working name): trust-boundary conformance testing for AI-integrated software.

Report-only. The object of analysis is the whole AI *system*; an agent loop,
if present, is one subsystem of it. See docs/mission.md and paper/attestor.md.
"""
from .graph import TrustGraph, Node, Edge, Unknown, BoundaryType, Authority, Trust, Coverage
from .policy import Policy, Rulebook, GENERAL_RULEBOOK
from .report import Attestation
__all__ = [
    "TrustGraph", "Node", "Edge", "Unknown", "BoundaryType", "Authority", "Trust",
    "Coverage", "Policy", "Rulebook", "GENERAL_RULEBOOK", "Attestation",
]
