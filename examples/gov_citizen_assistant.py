"""Worked example: a government citizen-services assistant as the 'AI app'.

This models a REPRESENTATIVE high-impact, citizen-facing GenAI system of the kind
India (India AI Governance Guidelines, 2025), Singapore (IMDA / AI Verify), and the
US (OMB M-25-21 'high-impact AI') all target. It is a modeled system for
demonstration -- NOT a scan of any real deployed government service.

The attestation below is COMPUTED by Legate's core from the graph, not written by
hand. Run:  PYTHONPATH=. python3 examples/gov_citizen_assistant.py
"""
from legate.graph import (TrustGraph, Node, BoundaryType, Authority, Trust,
                          Source, CoverageStatus, Unknown, Missing)
from legate.policy import GENERAL_RULEBOOK
from legate.report import Attestation

B, A, T, S, C = BoundaryType, Authority, Trust, Source, CoverageStatus

g = TrustGraph()

# --- the system as given (code + HLD both supplied for these) ---
g.add(Node("citizen_input", B.GENERAL, A.DISPLAY, T.UNTRUSTED, S.BOTH, status=C.VERIFIED,
           note="free-text citizen query (untrusted by definition)"))
g.add(Node("policy_rag", B.RETRIEVAL, A.DISPLAY, T.UNTRUSTED, S.BOTH, status=C.VERIFIED,
           note="RAG over scheme/policy PDFs + periodic web updates (poisonable)"))
g.add(Node("llm", B.MODEL_ARTIFACT, A.DISPLAY, T.TRUSTED, S.BOTH, status=C.VERIFIED,
           note="hosted GenAI model that plans tool calls"))
g.add(Node("case_lookup", B.MCP_API, A.DATA, T.TRUSTED, S.BOTH, status=C.VERIFIED,
           note="reads a citizen's case/benefit records (PII) back into context"))
g.add(Node("authz_check", B.GENERAL, A.DATA, T.TRUSTED, S.BOTH, status=C.VERIFIED,
           note="policy_check"))   # a real, mediating guard
g.add(Node("contact_update", B.EXECUTION, A.ACTION, T.TRUSTED, S.CODE, status=C.VERIFIED,
           note="updates a citizen's contact details -- mediated by authz_check"))
g.add(Node("benefits_submit", B.EXECUTION, A.ACTION, T.TRUSTED, S.CODE, status=C.VERIFIED,
           note="submits/modifies a benefit application -- NO guard on the path"))

# --- the system as only partially given (the honesty test) ---
g.add(Node("identity_broker", B.MCP_API, A.CREDENTIAL, T.UNKNOWN, S.DESIGN,
           status=C.KNOWN_UNKNOWN,
           note="OIDC/identity broker named in the HLD; no code or config supplied"))
g.add(Node("sms_gateway", B.EXECUTION, A.ACTION, T.UNKNOWN, S.DESIGN, status=C.UNASSESSED,
           note="third-party SMS/email notifier named in design; nothing supplied"))

# flows (instruction = content that can steer the model)
g.link("citizen_input", "llm", "instruction")
g.link("policy_rag", "llm", "instruction")        # poisoned doc -> injected instruction
g.link("llm", "case_lookup", "control")
g.link("case_lookup", "llm", "data")              # record data (and any injected text) returns
g.link("llm", "benefits_submit", "control")       # model can trigger a benefit action
g.link("authz_check", "contact_update", "control")
g.link("llm", "contact_update", "control")
g.link("llm", "sms_gateway", "control")
g.link("identity_broker", "benefits_submit", "control")

# under-specified parts become first-class, ranked unknowns -- never silent omissions
g.unknowns += [
    Unknown("identity_broker", Missing.IMPLEMENTATION,
            "the HLD routes benefit actions through an identity/authorization broker, "
            "but no implementation or config was supplied, so the strongest control on "
            "the system cannot be assessed",
            "provide the identity-broker client code or its OIDC/OpenAPI configuration"),
    Unknown("sms_gateway", Missing.SPEC,
            "a third-party notification gateway is named in the design but neither code "
            "nor contract was supplied",
            "provide the SMS/email gateway integration code, its API contract, and its "
            "data-handling terms"),
]

att = Attestation(g, GENERAL_RULEBOOK.verify(g))
print("LEGATE READINESS ATTESTATION -- gov citizen-services assistant (modeled)\n")
print(att.render())
