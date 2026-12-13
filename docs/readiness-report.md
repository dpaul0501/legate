# Legate readiness report — government citizen-services assistant

**Subject:** a representative high-impact, citizen-facing GenAI assistant (RAG over
scheme/policy documents; reads a citizen's case records; can submit benefit
applications, update contact details, and notify the citizen).
**Status:** modeled system for demonstration — **not** a scan of a real deployed
service. The verdict below is computed by Legate's core from the system's
trust-boundary graph (`examples/gov_citizen_assistant.py`), not written by hand.

---

## Verdict

> **NOT READY — FAIL at 77.8% coverage** (7 verified / 1 known-unknown / 1 unassessed of 9 boundaries)

Two things are true at once, and both matter:
1. On the surface Legate could see, it found **concrete, standards-mapped failures** — an
   untrusted-input path to a benefit action, and unmediated action sinks.
2. **22% of the surface could not be assessed**, and the single most powerful control (the
   identity broker that gates credentials) is among the unseen. A tool that returned a
   bare "PASS" here would be hiding that gap. Legate reports it as the top blind spot.

A system is not ready for high-impact citizen use while its strongest control is unverified.

---

## Findings (computed), mapped to the standards

| # | Finding | OWASP | NIST | US (OMB / NIST) | Singapore (IMDA) | India (MeitY) |
|---|---|---|---|---|---|---|
| F1 | Untrusted `citizen_input` can reach an authority (action) sink | LLM01, ASI02/03 | MEASURE-2.6 | M-25-21 pre-deployment testing of high-impact AI | AI Verify / GenAI Eval Sandbox baseline tests | Guidelines: *Safety* / *Do-No-Harm* |
| F2 | Untrusted `policy_rag` (poisonable retrieval) can reach an action sink | LLM01, ASI02/03 | MEASURE-2.6; AI 600-1 (data poisoning) | M-25-21 ongoing monitoring | Model AI Governance Framework (GenAI): robustness | AI Safety Institute: technical safety eval |
| F3 | `benefits_submit` action sink has **no mediating guard** (complete-mediation gap / confused deputy) | ASI05, LLM02 | GOVERN-1.2 | M-25-21 human oversight for high-impact actions | Model Framework: meaningful human oversight | Guidelines: *Accountability* / *Human oversight* |
| F4 | `sms_gateway` action sink unmediated **and** unassessed (third party) | ASI05 | GOVERN-1.2 | M-25-22 procurement: third-party data-handling clarity | Model Framework: third-party data governance | DPDP Act 2023: processor obligations for citizen PII |

`contact_update` is **not** flagged — it is mediated by `authz_check`. Legate
distinguishes a guarded sink from an unguarded one; it does not blanket-fail every action.

---

## Blind spots, ranked by the authority they gate

| Rank | Boundary | Why it is unassessed | What to provide to close it |
|---|---|---|---|
| **5 (credential)** | `identity_broker` | The HLD routes benefit actions through an identity/authorization broker, but no implementation or config was supplied — so the **strongest control on the system cannot be assessed**. | The identity-broker client code or its OIDC/OpenAPI configuration. |
| **3 (action)** | `sms_gateway` | A third-party notification gateway is named in the design; neither code nor contract was supplied. | The gateway integration code, its API contract, and its data-handling terms. |

The ranking is by reachable authority, not by how much code is missing: an unseen node
that gates credentials outranks an unseen display widget. This is the instrument the
jurisdictions' regimes assume you already have — none of them can be satisfied on a
surface you cannot see.

---

## Why this maps onto what India, Singapore, and the US now require

- **United States.** [OMB M-25-21](https://www.whitehouse.gov/articles/2025/04/white-house-releases-new-policies-on-federal-agency-ai-use-and-procurement/) sets minimum practices for "high-impact AI" — **pre-deployment testing, impact assessment, ongoing monitoring**. F1–F3 are exactly pre-deployment-test failures. [OMB M-25-22](https://oecd.ai/en/dashboards/policy-initiatives/omb-ai-acquisition-guidance-m-25-22) governs third-party acquisition — F4. Testing is the remit of [NIST CAISI](https://www.cdomagazine.tech/us-federal-news-bureau/ai-safety-institute-renamed-as-center-for-ai-standards-and-innovation) (formerly the US AI Safety Institute) under the [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) and its generative-AI profile (AI 600-1).
- **Singapore.** [IMDA / AI Verify](https://www.imda.gov.sg/How-We-Can-Help/AI-Verify) runs a [Generative AI Evaluation Sandbox](https://insightplus.bakermckenzie.com/bm/data-technology/singapore-ai-verify-foundation-and-imda-launch-first-of-its-kind-generative-ai-evaluation-sandbox-for-trusted-ai) that organizes existing testing tools and recommends a baseline — **testing the GenAI application, not the model**. That is the same object Legate assesses. Legate adds the piece the sandbox leaves implicit: the **trust-boundary map that says which tests to place where**, plus a coverage number.
- **India.** The [India AI Governance Guidelines](https://www.digitalindia.gov.in/press_release/meity-unveils-india-ai-governance-guidelines-under-indiaai-mission-to-ensure-safe-inclusive-and-responsible-adoption-of-artificial-intelligence-across-sectors/) (MeitY, Nov 2025) rest on principles including **safety, accountability, and human oversight**, backed by an [AI Safety Institute](https://indiaai.gov.in/article/india-takes-the-lead-establishing-the-indiaai-safety-institute-for-responsible-ai-innovation) under the IndiaAI Mission. The DPDP Act 2023 governs the citizen PII that `case_lookup` and `sms_gateway` touch.

Every one of these regimes writes policy and expects implementation and verification it
does not itself perform. Legate is the 0→1 instrument that lets a government or its
partner **produce the evidence** — with the coverage stated honestly.

---

## Path to readiness

1. Supply `identity_broker` (code or OIDC config) and re-run — resolves the top blind spot;
   lets Legate check whether benefit actions are actually gated.
2. Supply the `sms_gateway` contract and data-handling terms — resolves F4's procurement/PII side.
3. Put a `policy_check` guard on the `benefits_submit` path (F3) and re-run to confirm F1/F2
   no longer reach an unguarded action sink.
4. Re-attest. Target: 100% of the identifiable surface assessed, zero untrusted→authority
   paths without a guard. Coverage stays on the record either way.

*References were verified against official and press sources on 2026-12-13; government
programs change — re-check before citing in a submission.*
