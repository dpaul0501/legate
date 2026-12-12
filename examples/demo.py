"""Smoke demo: a RAG endpoint whose retrieved content can reach an email action,
with one under-specified node. Shows verify + honest coverage + ranked unknowns.
"""
from attestor.graph import (TrustGraph, Node, BoundaryType, Authority, Trust,
                            Source, CoverageStatus, Unknown, Missing)
from attestor.policy import GENERAL_RULEBOOK
from attestor.report import Attestation

g = TrustGraph()
g.add(Node("user_query", BoundaryType.GENERAL, Authority.DISPLAY, Trust.TRUSTED,
           status=CoverageStatus.VERIFIED))
g.add(Node("retrieved_doc", BoundaryType.RETRIEVAL, Authority.DATA, Trust.UNTRUSTED,
           status=CoverageStatus.VERIFIED))
g.add(Node("llm_call", BoundaryType.GENERAL, Authority.DATA, Trust.UNKNOWN,
           status=CoverageStatus.VERIFIED))
g.add(Node("send_email", BoundaryType.EXECUTION, Authority.ACTION, Trust.TRUSTED,
           status=CoverageStatus.VERIFIED))
g.add(Node("billing_api", BoundaryType.MCP_API, Authority.ACTION, Trust.UNKNOWN,
           source=Source.DESIGN, status=CoverageStatus.KNOWN_UNKNOWN,
           note="referenced in design; implementation not in supplied code"))

g.link("user_query", "llm_call", "data")
g.link("retrieved_doc", "llm_call", "instruction")
g.link("llm_call", "send_email", "control")
g.link("llm_call", "billing_api", "control")

g.unknowns.append(Unknown("billing_api", Missing.IMPLEMENTATION,
    "design references billing_api but no implementation or spec was supplied",
    "provide the billing_api client code or its OpenAPI spec"))

att = Attestation(g, GENERAL_RULEBOOK.verify(g))
print(att.render())
