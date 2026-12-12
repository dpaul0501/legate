"""Adapter for agenttripwire -- the one backend that is BUILT today.

agenttripwire is the behavioral probe for the tool-calling seam: it injects into
a tool response and records whether a real agent proposes the sink call, with the
sink observed-and-denied. It is the working kernel the rest of Attestor generalizes.
Repo: https://github.com/dpaul0501/agenttripwire
"""
NAME = "agenttripwire"
STATUS = "built"   # behavioral backend exists and produces real measurements

def available() -> bool:
    try:
        import agenttripwire  # noqa: F401
        return True
    except Exception:
        return False
