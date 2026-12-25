---
title: 'AADP Tool: an offline decision and refusal engine for aggregation-audit contracts'
tags:
  - decision audit
  - refusal semantics
  - preregistration
  - reproducibility
authors:
  - name: '杨宇'
    affiliation: 1
    orcid: '0009-0000-1360-9120'
affiliations:
  - name: '太平养老保险股份有限公司'
    index: 1
date: 25 December 2026
bibliography: paper.bib
---

> **STATUS: TEMPLATE_SKELETON — NOT SUBMITTABLE.**
> This file exists so the manuscript scaffolding is publication-ready, not so that
> a submission can be claimed. As of 2026-12-26 the JOSS 2026 pre-review hard
> gates "public development history ≥ 6 months" and "demonstrated research impact"
> are `NOT_MET`. The SoftwareX mandatory GitHub repository now exists at
> `https://github.com/yangyu8891/aadp-tool`; the `Licence.txt` alias is provided and
> the Zenodo concept DOI is `10.5281/zenodo.25635436`. Author metadata is real, but
> this file remains a skeleton with bracketed section placeholders and a
> `paper.bib` that has not been written. Do not submit.

# Summary

`aadp_tool` is a dependency-free Python package that turns an aggregation-audit
decision contract into an executable, checkable record. Its nine commands cover
exact-rational decision making, offline fixture regression and cross-implementation
mutual recognition, a five-condition admission gate, alpha control over existing
bounds, escalation policy execution, a three-layer cost-ledger interface,
claim-discipline checks, and a systematic evidence-search register.

# Statement of need

[SoftwareX §1 "Motivation and significance" / JOSS "A statement of need".]
Describe the refusal-first design: because broad utility is not established, the
tool makes boundaries, declared assumptions, sharp bounds over a declared feasible
set and unverified states first-class outputs. Cite the negative-result manuscript
and AADP v0.1 specification. Do **not** claim that the tool is a deployed service
or that adoption has been demonstrated (MUST-NOT-12).

# Software description

[SoftwareX §2 / JOSS functionality.] Architecture: `core/decision.py`,
`core/contracts.py`, `core/admission.py`, `core/toolkit.py`, `core/evidence.py`,
`core/reporting.py`; single CLI `python -m aadp_tool`; fixtures and SHA-256 MANIFEST.

# Illustrative examples

[SoftwareX §3, mandatory at least one.] `python -m aadp_tool decide
aadp_tool/fixtures/example_contract.json` and `python -m aadp_tool verify`.
Expected: full decision record; 37 contracts / 687 leaf fields / 0 discrepancies.

# Impact

[SoftwareX §4.] Limit claims to: preventing erroneous declarations, clarifying
refusal boundaries, reproducible search-and-admission procedure. State explicitly
that `measured_incremental_utility`, `real_cost_ledger` and
`stage3_matched_intervention` remain `NOT_MEASURED` / `NOT_STARTED`.

# Conclusions

[SoftwareX §5.] The tool is a packaging milestone, not an AADP specification
version bump; `L4.claimed` remains `false`.

# Acknowledgements / AI usage

See `AI_USAGE_DISCLOSURE.md` (JOSS 2026 requires tool/model/version disclosure).
