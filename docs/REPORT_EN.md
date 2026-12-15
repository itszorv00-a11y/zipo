# Research Report (Final): The Highest-Acceptability Topic
**Corpus:** 100 arXiv papers (55 thermodynamics, 45 aerodynamics), Mar 2025 – Dec 2026; all downloaded, text-extracted, and read.
**Method:** 10 initial gaps → 6 after web/news verification → **1 primary + 1 backup** after the final cutoff.

---

## Final Cutoff

**Eliminated (cutoff):**
- G3 (gradient-based optimization of located-chaotic flows) — 3+ teams competing (Chaos 2026, arXiv 2612.08344)
- G4 (OOD/UQ for neural surrogates) — flooded: Conformal Prediction (2606.09923), Structure-Aware UQ (2603.11052), etc.
- G5 (VLEO satellite shape optimization) — closed: arXiv 2612.03466 already does it (30–41% drag reduction)
- G9 (RL flow-control benchmark) — FluidGym (ICML 2026) is fixing it with large teams
- G1 (aero–thermal surrogate) — attractive but data-heavy; lower acceptance certainty
- G6 (transverse thermoelectric) — hard to implement, competition rising
- G7 (tribocharging) — still open, but high competition (ISTA, Nature Comms groups active in 2026)
- G8 (quantum thermal machines) — field over-saturated; little room for newcomers
- G10 (anomalous transport) — **kept as backup** (theory-based, low cost)

---

# ★ Primary Selection: G2 — Thermodynamic Accounting of Active Flow Control

## Proposed paper title
*"The Thermodynamic Cost of Active Flow Control: Entropy Production as a Unified Metric for Net Energy Benefit"*

## Why this topic maximizes the accept rate

1. **Zero competition (the biggest factor):** an arXiv search for `"flow control" + "entropy production"/"thermodynamic cost"` returns only one tangential paper from 2009 — the gap has been untouched for ~17 years. A reviewer cannot say "already done".
2. **Both communities' own papers admit the need:**
   - From the RL side: arXiv 2606.06227 showed controllers "reward hack" — appearing "successful" outside any energy-cost accounting.
   - From the thermodynamics side: mature tools such as TUR (2609.37149) and entropy-production lower bounds (2608.03619) exist, but nobody has applied them to flow control.
3. **Low cost, high return:** DNS/simulation of 2D canonical flows (cylinder or NACA0012, Re ≈ 100–1000) is feasible on ordinary laptop-class hardware — no GPU capital like data-heavy ML projects.
4. **A new metric = high citation potential:** papers that give a field "the way to measure what everyone was not measuring" get cited by everyone.
5. **Fits journals at every level:** modest results → Physica D / Sci. Rep.; solid → PRE / JFM Rapids; strong → PR Fluids.

## Proposed method (4 steps)
1. **Metric definition:** `η_th = (saved drag power) − (actuator power + sensing/computation allowance + extra dissipation/entropy production in the flow)` — formalized with the entropy balance of stochastic thermodynamics.
2. **Testbed:** vortex shedding behind a cylinder (Re = 100–1000) and synthetic jets on NACA0012 — the exact setups of corpus papers 2606.30484, 2604.26481, 2512.03613, enabling direct comparison.
3. **Control strategies:** (a) classic opposition control, (b) RL (PPO), (c) simple periodic jet forcing — rank all three under the new metric; expected discovery: RL "wins" under the old metric but loses under the thermodynamic one (a striking result for reviewers).
4. **Theoretical result:** prove a TUR-style bound at the fluctuation level — "what is the minimum entropy cost of a given drag-reduction certainty".

## Timeline (~5–6 months)
| Month | Work |
|---|---|
| 1 | Metric definition + cylinder DNS setup (OpenFOAM/JAX-CFD) |
| 2–3 | Baselines for three control strategies + data collection |
| 4 | Entropy-budget analysis + TUR-style bound theory |
| 5 | Quality writing + plots |
| 6 | Co-author/advisor review → submission |

## Risks and mitigations
- **Risk:** if all controllers also "win" under the new metric, the surprise is reduced. **Mitigation:** the result is still new — the first quantitative energy-budget comparison; the TUR bound itself is a result.
- **Risk:** measuring sensing/computation cost is contested. **Mitigation:** a sensitivity analysis showing the conclusions are robust to the cost model.

## Backup topic (if the primary fails for any reason)
**G10 — Anomalous transport with memory-dependent resetting** (motivated by arXiv 2611.32961, Nov 2026, a newly opened field; open-problem list in the 2026 FPUT review, arXiv 2602.15512). Pure theory + cheap simulation; target PRE/JSP.

---

### One-line summary
**"Flow control without thermodynamic accounting is blind" — write exactly this one-sentence paper: zero competition, both communities' own acknowledged need, low cost, new metric — the combination that maximizes the accept rate.**

---

*Full analysis: `RESEARCH_GAPS.md`; corpus: `metadata.json`, `digests.json`, `pdf/`, `txt/` (all in `/workspace/papers/`)*
