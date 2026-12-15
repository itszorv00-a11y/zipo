# Full Research Plan
## Topic: The Thermodynamic Cost of Active Flow Control
**Proposed paper:** *"The Thermodynamic Cost of Active Flow Control: Entropy Production as a Unified Metric for Net Energy Benefit"*
**Duration:** ~6 months | **Target:** PR Fluids / JFM Rapids / PRE | **Backup topic:** G10 (anomalous transport with memory-dependent resetting)

---

## 1. Objective and core question

**Core question:** what is the physically correct yardstick for judging whether an active flow control strategy "succeeds", when the power spent on actuation, sensing and computation, and the extra dissipation caused in the flow are all charged?

**Sub-questions:**
- Q1. How can a thermodynamic efficiency η_th of flow control be defined formally?
- Q2. How do the literature's popular controllers (RL, opposition control, periodic forcing) rank under the new metric — does that agree with the old metric's ranking?
- Q3. Is there a TUR-style bound between the "certainty" of drag reduction (fluctuation suppression) and the minimum entropy cost?

**Hypothesis:** the controller that "wins" under the old metric (drag reduction only) can lose under a net-power accounting — especially RL-based controllers, which reward-hack (evidence: arXiv 2606.06227 in the corpus).

---

## 2. Theoretical basis (starting points)

| Source | What we take from it |
|---|---|
| arXiv 2606.06227 (reward hacking) | 3 failure modes of incomplete cost accounting; the dropped signed-pressure-covariance problem |
| arXiv 2609.37149, 2612.04346 | TUR and its quantum violation — templates for bound construction |
| arXiv 2608.03619 | Entropy-production lower bound from two-time correlations — a testable accounting method |
| arXiv 2606.30484 | Opposition control + wall sensors: a realistic sensor-limited setup |
| arXiv 2604.26481, 2512.03613 | Jet-actuator configurations and evaluation methods |
| Classics: Bewley (proportional control), Choi 1994, Roussopoulos 1993 | Opposition-control baseline |

---

## 3. Method — step by step

### Step 0: Preparation (weeks 1–2)
- [ ] Deep reading of 20 core papers (table above + cylinder-wake RL literature)
- [ ] Toolchain: OpenFOAM (or SU2 / JAX-CFD) + Python (NumPy, JAX) + Stable-Baselines3 (PPO)
- [ ] Reproduce 2D cylinder Re=100 DNS reference (Cd ≈ 1.33, St ≈ 0.164) — validation gate

### Step 1: Metric formalization (month 1)
**Thermodynamic efficiency:**
```
η_th = P_saved − P_act − P_sense/comp − T·Ṡ_extra
```
where:
- P_saved = (Cd,base − Cd,ctrl) · ½ρU³·A — saved drag power
- P_act = actual actuator power (jets: ∮p u·n dA + kinetic-energy flux; plasma: electrical input)
- P_sense/comp = sensor sampling + controller computation allowance (a construction parameter; swept in sensitivity analysis)
- T·Ṡ_extra = resolved extra dissipation of the controlled flow: ∫(2μS:S + k|∇T|²/T) dV − baseline

**Deliverable:** definition note + cost-model parameter list. **Gate:** metric defined dimensionally correct, with non-negative penalties.

### Step 2: Controller experiments (months 2–3)
Four strategies, one setup (cylinder Re=100 and 3900; NACA0012 Re≈1000):
1. **Steady blowing/suction** — cheapest baseline
2. **Periodic forcing** — sine jet locked to St
3. **Opposition control** — real-time, sensor-limited (as in 2606.30484)
4. **RL (PPO)** — jet-blowing action space, trained on the old reward

**Measured per case:** Cd, Cl-RMS, P_act (integrated directly), resolved dissipation field (time-averaged), entropy-production spectrum.
**Deliverable:** dataset of 4 strategies × 3 flows = 12 cases. **Gate:** ≥50 shedding periods of statistics per case; 2-grid convergence.

### Step 3: Thermodynamic ranking (month 4)
- Compute η_th for all cases → comparison table of old vs new ranking
- **Key surprise test:** does RL lose under η_th?
- Cost-model sensitivity: vary the P_sense/comp and Ṡ_extra weights by an order of magnitude; test ranking robustness
**Gate:** a ranking flip in at least one case pair, or clear robustness — both are publishable outcomes.

### Step 4: Theory — TUR-style bound (months 4–5)
- Establish the relation between the relative fluctuation of the drag-reduction current, Var[J]/⟨J⟩², and the minimum entropy cost
- Bring the signed-covariance observation of 2606.06227 inside the bound
- Verify the bound's tightness with simulation data
**Gate:** the proposed bound is violated in no case and tight in at least one family.

### Step 5: Writing and submission (months 5–6)
- Structure: Intro → metric theory → setup → results (ranking + bound) → discussion
- All code and data open on Zenodo (reproducibility reads well with reviewers)
- Journal ladder: **PR Fluids** → if rejected, **PRE** → short version in **JFM Rapids** → fallback **Sci. Rep.**

---

## 4. Timeline and milestones

| Time | Work | Milestone / gate |
|---|---|---|
| Weeks 1–2 | Reading + tool setup | Reference DNS validated |
| Month 1 | Metric theory | Definition note |
| Months 2–3 | 12-case simulations | Dataset + convergence |
| Month 4 | η_th analysis + sensitivity | Ranking table |
| Months 4–5 | TUR-style bound | Proof + verification plots |
| Months 5–6 | Writing + submission | Submission |

---

## 5. Resources and skills

- **Compute:** 2D DNS — a few hours to 1–2 days per case; personal workstation + university/cloud cluster (even Google Colab Pro suffices)
- **Software:** OpenFOAM, SU2, JAX-CFD (all free); Python implementation
- **Skill list:** CFD basics, Python, stochastic-thermodynamics basics (reading TUR), RL library usage (no need to invent new algorithms)
- **Advisor/collaborator:** ideally 1 fluid dynamicist + 1 stat-mech person (as review gates)

---

## 6. Risk management

| Risk | Likelihood | Mitigation |
|---|---|---|
| All controllers keep the same rank under η_th | Medium | The result is still new: first quantitative energy budget; the TUR bound becomes the main result |
| RL training unstable | Medium | Use the corpus's FluidGym (2601.15015) baseline; if it fails, periodic forcing suffices |
| Measuring Ṡ_extra contested | Low | Sensitivity analysis is mandatory in Step 3 |
| Someone submits first | Low | Pre-print (arXiv) right after Step 1 — priority timestamp |

## 7. Success criteria (what makes a paper)
1. A consistent η_th definition + ranking over 12 cases (a ranking flip is best)
2. Proof of a TUR-style bound + verification in simulation
3. Both together are PR Fluids-level; either alone is PRE-worthy

## 8. Follow-up paper roadmap (optional extensions)
- **Paper 2:** 3D + wind-turbine application, experimental collaboration (with a plasma-actuator group — in the style of corpus paper 2512.03613's team)
- **Paper 3:** pure theory — generalizing the fluctuation bound to flow control (a bridge to the quantum-TUR community)

---

*This plan is mirrored from `/workspace/papers/RESEARCH_PLAN_BANGLA.md`; companion documents: `RESEARCH_GAPS.md` and `REPORT_EN.md`.*
