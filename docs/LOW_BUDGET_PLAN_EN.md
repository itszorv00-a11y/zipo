# Full Low-Budget Research Plan (Colab-friendly version)
## Topic: The Thermodynamic Cost of Active Flow Control
**Paper:** *"The Thermodynamic Cost of Active Flow Control: Entropy Production as a Unified Metric for Net Energy Benefit"*
**Duration:** ~3.5–4.5 months | **Total cost:** $0 (optionally Colab Pro ~$10; not mandatory)
**Target:** PR Fluids → PRE → JFM Rapids → Sci. Rep.

---

## 1. Budget-tier structure

| Tier | Machine | What runs there | Cost |
|---|---|---|---|
| **T0** | your PC (CPU) | Validation (Re=100), η_th module tests, data plotting | 0 |
| **T1** | Colab free (T4/CPU) | Large-grid simulations (Re=3900, NACA), PPO training | 0 |
| **T2** | Colab Pro (optional) | Keeping long RL training sessions alive | ~$10 |

**Principle:** every job is split into session-sized chunks (≤6 h); every stage checkpoints to Google Drive → resume after disconnect.

---

## 2. Compute budget (realistic numbers)

| Case | Grid | Runtime | Where |
|---|---|---|---|
| Cylinder Re=100 (baseline + validation) | 256×128 | 10–30 min | T0 (PC) |
| Re=100 × 4 controllers | 256×128 | 20–60 min per case | T0/T1 |
| Cylinder Re=3900 (baseline + 2 controllers) | 512×256 | 1–3 h per case | T1 |
| NACA0012 Re≈1000 (baseline + 2 controllers) | 512×128 | 1–2 h per case | T1 |
| PPO training (small state space) | — | 2–6 h (split into episodes) | T1 |

**Total compute:** ~40–60 h — entirely feasible in 10–15 days within Colab free's daily limits.

**Case priority (rollback-safe design):**
1. **P1:** Re=100 baseline + 4 controllers → this is the paper's core table
2. **P2:** Re=3900 → proves Reynolds-number robustness
3. **P3:** NACA0012 → second geometry (strengthens the paper for journals, if it happens)

P1 alone is already submittable — the paper stands even if P2/P3 fail.

---

## 3. Step-by-step work plan

### Phase 0 — Preparation (week 1) [T0]
- [ ] Read the 20 core papers (list in the main plan)
- [ ] Code bundle provided: `lite_solver/` (NumPy 2D cylinder), `colab/` (notebook), `src/thermo.py` (η_th module), `src/rl.py` (PPO skeleton)
- [ ] **Gate G0:** Re=100 reference on PC — Cd ≈ 1.33, St ≈ 0.164 ± 3%

### Phase 1 — Metric theory (weeks 2–3)
- [ ] Finalize the η_th definition: `η_th = P_saved − P_act − P_sense/comp − T·Ṡ_extra`
- [ ] Direct formulas for P_act per controller (jets: ∮p u·n dA + kinetic-energy flux)
- [ ] Cost-parameter list and limits (a fair range for P_sense/comp)
- [ ] **Gate G1:** dimensionally correct definition with non-negative penalties; write at least a definition note
- [ ] **Priority alert:** plan a fast pre-print at the end of Phase 3

### Phase 2 — P1 simulations (weeks 3–5) [T0+T1]
- [ ] Re=100 × {steady blowing, periodic forcing, opposition control, PPO}
- [ ] Per case: Cd, Cl-RMS, P_act, resolved dissipation field, entropy spectrum
- [ ] Statistics: ≥50 shedding periods; 2-grid convergence
- [ ] **Gate G2:** 12-point dataset + convergence proof

### Phase 3 — Thermodynamic ranking (weeks 6–7)
- [ ] η_th for all cases → old vs new ranking comparison table
- [ ] **Key surprise test:** does RL lose under η_th?
- [ ] Sensitivity: vary cost weights by 10×; test ranking robustness
- [ ] **Gate G3:** ranking flip or robustness — both publishable
- [ ] **First arXiv pre-print goes here (priority timestamp)**

### Phase 4 — Theory: TUR-style bound (weeks 7–9)
- [ ] Proof of the bound: Var[J]/⟨J⟩² vs minimum entropy cost
- [ ] Bring 2606.06227's signed covariance inside the bound
- [ ] Verify tightness on simulation data
- [ ] **Gate G4:** the bound is nowhere violated and tight in at least one family

### Phase 5 — P2/P3 bonus (weeks 9–11) [T1, writing proceeds in parallel]
- [ ] Re=3900 (2 controllers) → Reynolds robustness
- [ ] NACA0012 (2 controllers) → second geometry
- [ ] If they fail, drop them — the paper stands on P1 + theory

### Phase 6 — Writing and submission (weeks 11–14)
- [ ] Structure: Intro → metric theory → setup → results → discussion
- [ ] Code + data open on Zenodo
- [ ] Co-author/advisor review → submit to PR Fluids → if rejected, PRE → JFM Rapids → Sci. Rep.

---

## 4. Timeline table

| Week | Phase | Tier | Gate |
|---|---|---|---|
| 1 | Preparation | T0 | G0 (validation) |
| 2–3 | Metric theory | — | G1 (definition) |
| 3–5 | P1 simulations | T0+T1 | G2 (dataset) |
| 6–7 | Ranking | T0 | G3 + **pre-print** |
| 7–9 | TUR theory | — | G4 (bound) |
| 9–11 | P2/P3 bonus | T1 | (optional) |
| 11–14 | Writing + submission | — | Submission |

---

## 5. Agent's responsibilities vs yours

| Task | Who | When |
|---|---|---|
| Code bundle (solver, η_th, RL, plots) | **Agent, now** | ~2 h |
| Colab notebook + Drive checkpoint logic | **Agent, now** | with the above |
| Running and monitoring simulations | You | Phases 2–5 (1–2 h/day of supervision) |
| Help with result analysis | Agent (given the data) | as needed |
| TUR-theory draft proof | Agent | Phase 4 |
| Paper-draft co-writing | You + agent | Phase 6 |
| Decision-making, advisor contact | You | — |

---

## 6. Risks and mitigations (low-budget version)

| Risk | Likelihood | Mitigation |
|---|---|---|
| Colab session disconnects mid-run | High (certain!) | Drive checkpoints + resume — built into the design |
| No T4 available | Medium | All cases also run on CPU (twice the time) |
| RL training unstable | Medium | Split into episodes; if it fails, periodic forcing suffices |
| Someone submits first | Low | Fast pre-print at the end of Phase 3 |
| Everyone keeps the same rank under η_th | Medium | Still a new result; the TUR bound becomes the main result |

---

## 7. Success conditions
1. Gates G0–G4 passed
2. At least two of: η_th definition, ranking table, TUR-style bound
3. Two of them = PR Fluids-level; one = PRE-worthy

## 8. Follow-up roadmap (papers 2, 3)
- **Paper 2:** 3D + wind-turbine application + experimental collaboration (will then need Colab Pro / a university cluster)
- **Paper 3:** pure theory — generalizing the fluctuation bound (a bridge to the quantum-TUR community)

---

*Mirrored from `/workspace/papers/LOW_BUDGET_PLAN_BANGLA.md`; companion documents: `RESEARCH_PLAN_EN.md`, `REPORT_EN.md`, `RESEARCH_GAPS.md`.*
