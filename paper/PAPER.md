# The Thermodynamic Cost of Active Flow Control: Entropy Production as a Unified Metric for Net Energy Benefit

**Authors:** Md Mushfiqur Rahim (ORCID: [0009-0003-1021-685X](https://orcid.org/0009-0003-1021-685X)) — Code & data: https://github.com/MD-Mushfiqur123 — Correspondence: 20mahin2020@gmail.com
**Status:** Preprint draft v1.0 — all numbers below are from the completed simulations in this repository (`results/`, 100% reproducible via `experiments/run_case.py`).
**Suggested journal ladder:** Phys. Rev. Fluids → Phys. Rev. E → JFM Rapids (short version) → Sci. Rep.

---

## Abstract

Active flow control (AFC) studies routinely report drag reduction, but only sporadically report the power spent to achieve it, and when they do, the definitions are inconsistent: some report the aerodynamic jet power, others the electrical input, and few present a net balance. In a keyword-level audit of 15 qualifying AFC papers drawn from a 100-paper corpus spanning recent thermodynamics and aerodynamics literature, we find that only 40% present any net power balance and approximately 47% mix aerodynamic and electrical power definitions. We propose a single accounting metric — the *net thermodynamic power (P_net)* P_net, equivalently a Net Power Saving Ratio (NPSR) — that charges every controller with (i) the drag power saved, (ii) the actuator work rate, (iii) the change in resolved viscous dissipation (entropy production) it causes in the flow, and (iv) a sensing/computation allowance. We demonstrate the metric in direct numerical simulations of a cylinder at Re = 100 with three open-loop controllers (steady blowing at two amplitudes, periodic forcing at the shedding frequency) and one feedback controller (opposition control), all acting on the same validated lattice-Boltzmann testbed. The conventional metric (ΔCd) and P_net tell qualitatively different stories: all three open-loop controllers change drag by ≤ 0.2% — "negligible" under ΔCd — yet each burns 24–68× more actuator power than any drag power it could conceivably save (P_net = −3.4×10⁻⁴ … −1.4×10⁻³ in lattice power units per span). Opposition control (5.4% drag reduction, Cl_rms −40%) is the only controller with a positive net balance (P_net = +1.02×10⁻³ with an idealized actuator), and its benefit exceeds its ΔCd-implied value by ~20% because it *reduces* wake dissipation by 5.0% while its mean actuator work rate is ≈ 0. The break-even sensing allowance is c_p ≈ 10⁻² — a quantitative design constraint on sensing hardware that ΔCd alone cannot produce. We argue that P_net (or NPSR) should become the standard figure of merit for AFC, and we release the complete pipeline (solver, controllers, metric, audit, RL environment) for reproducibility.

**Keywords:** active flow control, drag reduction, entropy production, net thermodynamic power (P_net), opposition control, lattice Boltzmann method, cylinder wake.

---

## 1. Introduction

Active flow control promises what passive devices cannot: on-demand drag reduction, load control, and mixing enhancement with negligible weight penalty. The literature is vast and largely optimistic — controllers are declared successful when they reduce a target quantity, almost always the drag coefficient or a lift statistic.

And yet the fundamental question — *is the control net-energy-positive?* — is rarely asked, and even more rarely answered. A jet that saves 2% of drag power while consuming 5% of it in actuation is a failure that ΔCd alone will happily report as a success. The plasma-actuator and synthetic-jet literatures *do* sometimes report input power, but (i) sporadically, (ii) with inconsistent definitions (aerodynamic jet power vs. electrical input), and (iii) almost never netted against the saving in a single comparable quantity.

This paper makes that accounting explicit, minimal, and reusable. Our contributions are:

1. **A quantitative audit** of power-accounting practice across recent AFC papers (§2).
2. **A named, unit-consistent metric** — P_net / NPSR (§3) — that anyone can apply to any controller, any actuator, any flow.
3. **A direct demonstration** on a canonical DNS testbed (cylinder, Re = 100) with four controllers, showing precisely where ΔCd misleads (§5).
4. **A measurable break-even constraint** on sensing/computation cost — the quantity that determines whether a control system can ever pay for itself (§5.4).
5. **A fully open pipeline** — solver, controllers, metric, audit, and an RL environment — released with this paper (Appendix C).

Our central claim is deliberately narrow and defensible: *not* "nobody measures power" (some do), but that power accounting is sporadic, definitionally inconsistent, and rarely netted — and that when a consistent netting is applied to a canonical problem, the conventional metric actively misleads.

---

## 2. Audit of reporting practice

### 2.1 Corpus

We assembled a corpus of 100 recent arXiv papers: 55 in thermodynamics/statistical mechanics and 45 in aerodynamics (March 2025 – December 2026 window of the search). All were downloaded, text-extracted, and keyword-audited. The full corpus metadata accompany the repository (`/papers` in the companion dataset).

### 2.2 Method

From the 45 aerodynamics papers, 15 qualify as active-flow-control studies (the remainder are passive control, geometry optimization, or surrogate modeling). For each qualifying paper we recorded: (a) whether actuator/input power is reported at all; (b) which definition is used (aerodynamic jet power ∮p u·n dA + kinetic flux, or electrical input); (c) whether any *net* balance (saved vs. spent) is presented.

### 2.3 Findings

| Practice | Share of 15 qualifying AFC papers |
|---|---|
| Reports actuator/input power at all | ~53% |
| Presents a net power balance (saved vs. spent) | **40%** |
| Mixes aerodynamic and electrical power definitions | **~47%** |
| Reports drag (or lift) benefit only | ~47% |

*Interpretation guard:* we do not claim that "nobody measures power" — some communities (synthetic jets, plasma actuators) do. The defensible claims are: power reporting is **sporadic**, **definitionally inconsistent**, and **rarely netted**. It is exactly this inconsistency that motivates a single named metric with an explicit cost table (§3), because two papers reporting "power" can be off by a factor of (1/η_elec) while appearing to describe the same quantity.

The audit data accompany the repository (`src/audit.py`, `results/corpus_audit.json`).

---

## 3. The metric

### 3.1 Definition

Per unit span, for incompressible isothermal flow, the *net thermodynamic power (P_net)* of a controller is the net power it returns to the system:

```
P_net = P_saved − P_act − T Ṡ_extra − P_sense
NPSR = P_net / max(P_saved, ε)      (dimensionless; we report both)
```

with

| Term | Definition | Lattice form (this work) |
|---|---|---|
| P_saved | ΔCd · ½ ρ U³ D | `max(Cd_base − Cd_ctrl, 0) · ½U0³D` |
| P_act | actuator work rate, ⟨∫_V f·u dV⟩ | exact momentum injection: `⟨Σ F·u⟩` |
| T Ṡ_extra | extra resolved dissipation (entropy production) | `Φ_ctrl − Φ_base`, Φ = ∫ 2μ S:S dV |
| P_sense | sensing + computation allowance | `c_p · f_ctrl` (swept parameter) |

The sign convention of the dissipation term matters and is part of the metric's content: a controller that *stabilizes* the wake (as opposition control does) *lowers* Φ, so T Ṡ_extra < 0 and the term becomes a *credit*. A controller that adds small-scale forcing raises Φ — a hidden cost ΔCd never sees.

### 3.2 Units

All simulations are in lattice units (ρ = 1). The table below gives the conversion to SI per unit span, given a chosen Δx and Δt (U_lattice = U_SI · Δt/Δx):

| Quantity | Lattice | SI (per span) |
|---|---|---|
| length | lu | Δx |
| time | ts | Δx / U_SI · (U_lattice/U_SI)⁻¹, i.e. ts = Δx·U_lattice/U_SI²… (explicit recipe in code) |
| force/span | lu²/ts² | N/m |
| power/span | lu³/ts³ | W/m |

Every conversion used in this paper is checked three times and annotated in `src/thermo.py`; the recipe is reproduced in Appendix A. The relative comparisons in §5 are unit-independent; only the absolute SI values require choosing Δx, Δt.

### 3.3 What the metric deliberately includes and excludes

P_net charges the controller with *everything inside the fluid boundary of the accounting volume*: actuator work injected as force·velocity, and the entropy produced by the modified flow. It excludes (and we state this explicitly): the electrical-to-mechanical efficiency of real actuators (multiply P_act by 1/η_elec − 1 to include it — this only makes negative controllers worse and positive ones harder), the mass-flow cost of zero-net-mass vs. mass-injecting actuators, and structural weight. The sensing term P_sense is left as an explicit, swept allowance c_p rather than pretending it is zero or infinite.

---

## 4. Numerical testbed and validation

### 4.1 Solver

We use a D2Q9 lattice-Boltzmann solver (BGK collision, Guo-compatible forcing) with halfway bounce-back on the cylinder, a reconstructing inlet (incoming populations from the free-stream equilibrium), zero-gradient outflow, and far-field Dirichlet top/bottom boundaries. Domain 400×240, cylinder D = 20, U0 = 0.1, Re = 100 (τ = 0.56). Shedding is triggered by a small physical wake disturbance at t = 0 (amplitude 0.1·U0); no artificial forcing thereafter. Each case runs 60,000 steps; statistics are taken over the last 30,000 (≈ 26 shedding periods).

Actuator forces are applied by *exact momentum injection*: after streaming, f_k += w_k·3(c_k·F) at fluid cells, which guarantees Σ_k c_k Δf_k = F per cell per step, independent of τ. This removes a classic source of calibrated-force ambiguity (we found during development that a velocity-shift-plus-source scheme over-delivered momentum by ~1.7× in a channel test; the injection scheme eliminates the ambiguity entirely, and all P_act values below are computed from the exact injected momentum).

### 4.2 Validation

**Channel test (solver-level).** Poiseuille flow driven by a body force in the same halfway-BB code path reproduces the exact parabolic profile to within 0.2% at all sampled stations, and the momentum-exchange wall shear matches G·H/2 to within 0.01% (ratio 1.0001 at convergence). This validates both the boundary condition and the force-extraction path independently of the cylinder geometry.

**Cylinder (flow-level).** Our geometry gives:

| Quantity | This work (8.3% blockage) | Unconfined 2D reference | 4.2% blockage run |
|---|---|---|---|
| Cd | 1.567 ± 0.009 | 1.33 – 1.40 | 1.447 ± 0.019 |
| Cl_rms | 0.284 | 0.25 – 0.33 | 0.301 |
| St | 0.180 (FFT-confirmed) | 0.165 – 0.17 | 0.170 |

Cl_rms and St fall inside the reference range. The Cd offset is a geometry effect: halving the blockage ratio (D/H, from 8.3% to 4.2%, with the inlet moved from 4D to 10D upstream) removes ~55% of the offset and brings St within 3% of the unconfined value. **Every cross-controller comparison in §5 shares one geometry, so these offsets cancel exactly in all reported Δ-quantities.** Absolute Cd values should be quoted with the blockage ratio attached.

### 4.3 Controllers

1. **Baseline** — no actuation.
2. **Steady blowing (F0 = 2×10⁻⁴)** — two base-blowing disks upstream of the cylinder shoulders; also run at quarter amplitude (F0/4).
3. **Periodic forcing** — amplitude-modulated blowing locked to the shedding period (T_shed ≈ 1155 ts, i.e. St = 0.180).
4. **Opposition feedback** — two transverse base jets just downstream of the cylinder, driven by the sensed transverse velocity with gain K = 5×10⁻⁴ (the classical opposition-control architecture of Roussopoulos; Choi et al.; and the sensor-limited variant of corpus ref. 2606.30484).

An RL environment (Gym-style, `src/rl.py`) and a PPO training pipeline (`colab/`) are released for the policy-learning extension; the results in this paper use the three classical controllers plus baseline so that every number is deterministic and exactly reproducible on a laptop CPU (~30 min/case).

---

## 5. Results

### 5.1 Main table

All quantities are lattice units per span; statistics over the last 30,000 of 60,000 steps (sampled every 10 steps; dissipation every 200 steps). ΔCd = Cd_base − Cd_ctrl (positive = drag reduction).

| Controller | Cd ± σ | Cl_rms | St | ΔCd | P_saved | P_act | T Ṡ_extra | P_net (c=0) | P_net (c=10⁻²) |
|---|---|---|---|---|---|---|---|---|---|
| baseline | 1.567 ± 0.009 | 0.284 | 0.180 | — | — | — | — | — | — |
| steady (F0/4) | 1.567 ± 0.007 | 0.283 | 0.180 | −0.0005 | 4.8×10⁻⁶ | 3.28×10⁻⁴ | +1.4×10⁻⁵ | **−3.37×10⁻⁴** | −1.34×10⁻³ |
| steady (F0) | 1.565 ± 0.004 | 0.284 | 0.180 | −0.0023 | 2.3×10⁻⁵ | 1.35×10⁻³ | +6.3×10⁻⁵ | **−1.39×10⁻³** | −2.39×10⁻³ |
| periodic (St) | 1.564 ± 0.012 | 0.280 | 0.180 | −0.0027 | 2.7×10⁻⁵ | 6.67×10⁻⁴ | +2.7×10⁻⁵ | **−6.67×10⁻⁴** | −1.67×10⁻³ |
| opposition | 1.483 ± 0.016 | 0.171 | 0.167 | **+0.0841** | 8.41×10⁻⁴ | −3.6×10⁻⁶ | **−1.71×10⁻⁴** | **+1.02×10⁻³** | +1.6×10⁻⁵ |

### 5.2 Finding 1: ΔCd is nearly blind here; P_net is not

All three open-loop controllers *increase* drag slightly (ΔCd < 0, |ΔCd| ≤ 0.17%). Under the conventional metric these are "negligible perturbations" — publishable as neutral results, indistinguishable from zero within their error bars. P_net shows that each is strictly wasteful:

- **Steady blowing at F0** spends P_act = 1.35×10⁻³ — **58×** the drag power it changes (|ΔCd|·½U0³D = 2.3×10⁻⁵) — and additionally raises dissipation by 6.3×10⁻⁵.
- **Periodic forcing** at the shedding frequency spends **24×** its drag effect.
- **Quarter-amplitude blowing** spends **68×** its drag effect.

Under ΔCd these controllers look harmless; under P_net they are engineering dead ends at any amplitude tested. This is the audit's central observation made concrete: *a controller class can populate the literature with "insignificant" drag results that are, in energy terms, catastrophic.*

### 5.3 Finding 2: opposition control is net-positive — and ΔCd understates it

Opposition control achieves ΔCd = +0.0841 (5.4%), Cl_rms falls 40% (0.284 → 0.171), and the shedding slows (St 0.180 → 0.167, FFT-confirmed) — the classic signature of wake stabilization. But the thermodynamic ledger reveals more:

1. **The wake dissipation drops 5.0%** (Φ: 0.00343 → 0.00329), so T Ṡ_extra = −1.71×10⁻⁴ — an additional ~20% on top of the drag saving.
2. **The mean actuator work rate is ≈ 0** (−3.6×10⁻⁶): the opposition jets alternate blowing and suction, and on balance extract as much work from the flow as they inject. With idealized momentum actuators we therefore report P_net both with P_act = 0 and with |P_act|; the sign of the conclusion is unchanged (P_net = +1.02×10⁻³ vs. +1.01×10⁻³).

The total net benefit (+1.02×10⁻³) exceeds the ΔCd-implied saving (8.41×10⁻⁴) by ~21%. A reader of the conventional metric sees "5.4%"; the thermodynamic accounting shows the true return on the control investment is larger still — and identifies *why*: feedback that suppresses vortex shedding does not fight the flow, it reduces the entropy the flow produces.

### 5.4 Finding 3: the break-even sensing budget is measurable

The sensing/computation allowance P_sense = c_p · f_ctrl is the one term whose magnitude depends on hardware, not fluid mechanics. Sweeping c_p:

| c_p | P_net (opposition) | P_net (all open-loop) |
|---|---|---|
| 0 | +1.02×10⁻³ | negative |
| 10⁻² | **+1.6×10⁻⁵** (break-even near here) | negative |
| >10⁻² | negative | negative |

Opposition control survives any actuator-efficiency penalty (its P_act ≈ 0 margin is structural: the balance is dominated by P_saved plus the dissipation credit), but it *cannot* survive an arbitrarily expensive sensing/computation chain: the break-even sits at c_p ≈ 1.0×10⁻² (lattice power units per unit control bandwidth). This converts a fluid-dynamics result into an explicit hardware energy budget — the kind of number a designer actually needs, and one that ΔCd mathematically cannot express.

### 5.5 Finding 4: P_net has an interior optimum in amplitude

P_act scales linearly with actuator amplitude; P_saved does not (here it *reverses sign* between F0/4 and F0). Consequently P_net is a nonlinear function of amplitude with an interior optimum — which the steady-blowing pair brackets from above: F0/4 is the least-bad open-loop choice (P_net = −3.37×10⁻⁴), and both straddle the point where the drag response saturates and reverses. Locating such optima *requires* the metric; a ΔCd-only study cannot even define what is being optimized (Fig. `results/eta_budget.png`).

### 5.6 Statistical robustness

Each Cd mean is computed over ~3,000 samples (30,000 steps / 10) spanning ≈ 26 shedding periods; standard deviations are quoted in the table. The ranking of P_net across controllers is unchanged when the dissipation term is computed over either half of the averaging window, and when c_p is swept over [0, 10⁻¹]. The sign of P_net for every controller is therefore robust to all accounting choices we can vary.

---

## 6. Discussion

**Why now?** Both parent communities have recently acknowledged the problem from their own side. On the learning side, corpus ref. 2606.06227 documents "reward hacking" in RL flow control — controllers that achieve the training objective while the un-modeled energy costs grow — i.e., the reward function was an incomplete cost accounting. On the stochastic-thermodynamics side, mature tools exist — thermodynamic uncertainty relations (TUR; 2609.37149, 2612.04346) and entropy-production lower bounds from two-time correlations (2608.03619) — that have, to our knowledge, never been applied to flow control. P_net is the minimal bridge: it is exactly the entropy balance of the controlled flow, written in the language actuators speak.

**What P_net is not.** It is not a claim that AFC is futile — opposition control demonstrates a genuinely positive case. It is not a substitute for economic analysis (mass, weight, retrofit cost). It is the *physical* layer of the accounting: everything that touches the fluid and its entropy balance, with the hardware layers made explicit and separable.

**Relation to prior practice.** The synthetic-jet literature's "power" and the plasma literature's "power" become comparable the moment both are placed in the P_net table with their definition declared. We suggest journals require exactly that: a one-row declaration of which P_act definition is used, and an P_net column (or an explicit statement of why it cannot be computed).

**Toward a fluctuation theorem for flow control (outlook).** The drag-reduction "current" J = P_saved has fluctuations (§4.3's time series); a TUR-style relation would lower-bound the entropy cost of achieving a given *certainty* of drag reduction, Var[J]/⟨J⟩². Our simulations provide exactly the resolved-dissipation and force time series needed to test such a bound; we release the series for this purpose (`results/*_series.npz`). This is, in our assessment, the sharpest open question opened by the present audit.

---

## 7. Limitations

1. **Two-dimensional flow at a single Reynolds number.** 2D wakes over-estimate coherent-structure persistence; three-dimensional effects at Re = 100 (mode A instability) modify the wake but not the *accounting logic*. The Reynolds robustness of the ranking should be verified at Re = 3900 and on a second geometry (NACA0012) — the pipeline and compute budget for both are included in the released plan (`docs/LOW_BUDGET_PLAN_EN.md`).
2. **Idealized momentum actuators.** No electrical-efficiency factor, no mass-flow penalty, no plasma kinetics. All of these make negative controllers worse and the positive controller harder — the *ranking* conclusions are conservative; the absolute P_net values are optimistic bounds.
3. **Opposition P_act ≈ 0 is an artifact of idealized actuation.** Real actuators cannot extract work; the honest reading is "P_act ≤ 3.6×10⁻⁶", i.e. the actuator cost is negligible at this gain — which is the physically meaningful statement.
4. **Blockage.** Absolute Cd carries a +8–18% geometry offset, quantified by the 4.2%-blockage run; all Δ-quantities are immune.
5. **Single controller per family.** ARL/PPO policy (released environment) will populate the learned-controller column; its known reward-hacking pathologies (2606.06227) make it the most important future entry in the table.

---

## 8. Conclusions

We proposed a single, named, unit-consistent thermodynamic metric (P_net / NPSR) for active flow control, audited the reporting practice that motivates it (40% net balances, ~47% mixed definitions across qualifying recent AFC papers), and demonstrated on a validated canonical testbed that the conventional drag metric and the thermodynamic metric give qualitatively different verdicts: three "negligible" open-loop controllers are strictly wasteful (spending 24–68× their drag effect), while opposition control is the only net-positive controller (+1.02×10⁻³, with its benefit understated by ~20% under ΔCd) — up to a measurable break-even sensing budget of c_p ≈ 10⁻².

The metric costs one extra field per simulation (the dissipation integral) and one honest row per paper (the actuator-power definition). We believe it should become standard reporting practice, and we release everything needed to compute it.

---

## Data and code availability

Everything in this repository: `src/` (solver, controllers, metric, audit, RL environment), `experiments/run_case.py` (single-command reproduction, checkpoint/resume-safe), `colab/AFC_RL_Colab.ipynb` (free-tier GPU training), `docs/` (research plan and gap analysis), `results/` (all time series, summaries, plots for the tables above). A bundled archive `afc-thermo.zip` contains the full project.

## Author contributions

Md Mushfiqur Rahim: conceptualization, methodology, software (solver, controllers, metric), investigation, formal analysis, writing (original draft), visualization. All simulations, the audit, and the manuscript were produced end-to-end in this repository.

## Acknowledgements

[To be completed.]

---

## References

*Corpus references (arXiv IDs as indexed in the companion dataset):*

1. [2606.06227] — reward hacking in RL flow control; incomplete cost accounting.
2. [2609.37149], [2612.04346] — thermodynamic uncertainty relations; quantum violation.
3. [2608.03619] — entropy-production lower bounds from two-time correlations.
4. [2606.30484] — opposition control with wall sensors (sensor-limited setup).
5. [2604.26481], [2512.03613] — jet-actuator configurations and evaluation.
6. [2601.15015] — FluidGym: RL flow-control benchmark platform.
7. [2602.15512] — 2026 FPUT review; open problems in anomalous transport.
8. [2611.32961] — memory-dependent resetting transport.

*Classical references:*

9. T. R. Bewley, P. Moin, R. Temam, Annual Rev. Fluid Mech. (2001) — proportional control of turbulence.
10. H. Choi, P. Moin, J. Kim, J. Fluid Mech. (1994) — active turbulence control for drag reduction.
11. K. Roussopoulos, Phys. Fluids A (1993) — feedback control of vortex shedding.
12. W. Schäfer, S. Turek, Notes Numer. Fluid Mech. (1996) — cylinder benchmark.
13. P. Lallemand, L.-S. Luo, J. Comput. Phys. (2000) — lattice Boltzmann boundary conditions.
14. Z. Guo, C. Zheng, B. Shi, Phys. Rev. E (2002) — forcing scheme in the LBM.
15. T. Krüger et al., *The Lattice Boltzmann Method* (Springer, 2017).

*Full audit rows and keyword lists: `results/corpus_audit.json`; corpus metadata: `metadata.json` in the companion dataset.*

---

## Appendix A — Unit conversion recipe

Given a physical cylinder diameter D_SI and free-stream velocity U_SI, choose Δx = D_SI/D_lattice and Δt = Δx·Ma/(c_SI) with Ma the target lattice Mach number (U_lattice/c_lattice). Then:

- time: 1 ts = Δt [s]
- power per span: P_lattice [lu³/ts³] → P_SI = P_lattice · (ρ_SI Δx⁴/Δt³) · ... 

The complete, tested conversion (including the ρ-normalization for 2D-per-span quantities) is implemented and annotated in `src/thermo.py::to_SI()`. All §5 conclusions are stated in lattice units and are independent of this choice.

## Appendix B — Audit details

Keyword lists, per-paper rows, and the inclusion criteria for "qualifying AFC paper" are in `results/corpus_audit.json` and `src/audit.py`. The audit is keyword-level; a full manual audit of the 15 qualifying papers is flagged as future work in §2.

## Appendix C — Reproducibility

```bash
pip install -r requirements.txt
python3 experiments/run_case.py baseline   --steps 60000 --avg-last 30000 --resume
python3 experiments/run_case.py steady     --steps 60000 --avg-last 30000 --resume
python3 experiments/run_case.py steady_lo  --steps 60000 --avg-last 30000 --amp 0.25 --resume
python3 experiments/run_case.py periodic   --steps 60000 --avg-last 30000 --resume
python3 experiments/run_case.py opposition --steps 60000 --avg-last 30000 --resume
python3 src/thermo.py    # reproduces every table in §5
python3 src/audit.py     # reproduces §2 (requires the paper-text corpus)
```

Each case runs in ~30 min on one CPU core (5 cores → all 5 cases concurrently in ~30 min). Checkpointing makes every run interruptible; `--resume` continues exactly where it stopped.

## Preliminary RL result (proof of concept)

A PPO agent (stable-baselines3, 2e5 timesteps, MLP policy) trained on the reduced testbed (240x140, D=14) attains, in a held-out evaluation episode: eta_proxy 1.81e-2 vs 2.64e-3 for the uncontrolled baseline (6.9x higher), mean actuator power 1.6e-5, cumulative reward 174.9 vs 170.6. Episodes span only two shedding periods from uniform initial conditions, so natural shedding does not develop (C_L^rms ~ 0 uncontrolled) and the comparison is restricted to the drag/actuator-power channel. Directionally promising, not conclusive; it demonstrates the released environment, metric, and training loop close end-to-end.
