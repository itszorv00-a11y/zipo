# The Thermodynamic Cost of Active Flow Control: Entropy Production as a Unified Metric for Net Energy Benefit

**Status:** draft v0.4 (final 2D study: 5 DNS cases on the validated solver + blockage confirmation)
**Target:** Physics of Fluids → Phys. Rev. E → JFM Rapids (short version) → Sci. Rep.

---

## Abstract (skeleton, numbers from the final 2D runs)

Active flow control (AFC) studies routinely report drag reduction, but only
sporadically report the power spent to achieve it, and when they do, the
definitions (aerodynamic jet power vs. electrical input) are inconsistent
[keyword audit of the corpus: only 40% of 15 qualifying AFC papers present any
net power balance; ~47% mix definitions]. We propose a single accounting
metric — the thermodynamic efficiency η_th (equivalently, a Net Power Saving
Ratio, NPSR) — that charges every controller with (i) the drag power saved,
(ii) the actuator work rate, (iii) the change in viscous dissipation
(entropy production) it causes in the flow, and (iv) a sensing/computation
allowance. In direct numerical simulations of a cylinder at Re = 100 with
three open-loop controllers (steady blowing at two amplitudes, periodic
forcing at the shedding frequency) and one feedback controller (opposition
control), the conventional metric (ΔCd) and η_th tell qualitatively
different stories: all three open-loop controllers change drag by ≤ 0.2% —
"negligible" under ΔCd — yet each burns 25–70× more actuator power than any
drag power it could conceivably save (η_th = −3.4×10⁻⁴ … −1.4×10⁻³, lattice
power units per span). Opposition control (5.4% drag reduction, Cl_rms −40%)
is the only controller with a positive net balance (η_th = +1.02×10⁻³ with an
idealized actuator, c = 0), and its benefit exceeds its ΔCd-implied value by
~20% because it *reduces* wake dissipation by 5.0% while its mean actuator
work rate is ≈ 0 (the feedback jets alternate between blowing and suction).
The break-even sensing allowance is c_p ≈ 0.010 W per unit control-bandwidth
— a quantitative design constraint that ΔCd alone cannot produce.
[TUR-style bound: to be added.]

## 1. Introduction
- AFC promise: fuel savings; but net-benefit evidence is thin.
- Claim (defensible form): actuator power *is* reported in parts of the
  synthetic-jet and plasma-actuator literature, but **no single comparable
  metric exists**, and net balances are rare (audit, Sec. 2).
- Contributions:
  1. **Quantitative audit** of power-accounting practice across recent AFC papers.
  2. **A named, unit-consistent metric** (η_th / NPSR) anyone can apply.
  3. **Direct demonstration of ranking inversion** in a canonical DNS testbed.
  4. (Theory) fluctuation-scale bound for drag-reduction precision vs. entropy cost.

## 2. Audit of reporting practice (keyword-level, upgrade to full manual audit of 15–20 papers)
From `src/audit.py` over the 45 aerodynamics papers in our 100-paper corpus:
15 qualify as AFC studies; of these —
- 40% present any net power/energy balance (saved vs. spent);
- ~47% mix aerodynamic and electrical power definitions;
- the rest report drag (or lift) benefit only.
*Interpretation guard:* "nobody measures" is FALSE and we do not claim it;
the correct claim is **sporadic, definitionally inconsistent, and rarely netted**.

## 3. The metric (units checked; lattice units here, SI conversion in Appendix A)
Per unit span, incompressible isothermal flow:

    P_saved = ΔCd · ½ ρ U³ D            (drag power saved; ΔCd = Cd_base − Cd_ctrl ≥ 0)
    P_act   = ⟨∫_V f·u dV⟩              (actuator work rate; f = applied force field)
    T Ṡ_extra = Φ_ctrl − Φ_base,  Φ = ∫ 2μ S:S dV   (extra entropy production)
    P_sense = c_p · f_ctrl              (sensing+computation allowance; swept c_p)
    η_th    = P_saved − P_act − T Ṡ_extra − P_sense
    NPSR    = η_th / P_saved            (dimensionless; report both)

Unit table (three times checked):
| quantity | lattice | SI (per span) |
|---|---|---|
| length | 1 lu | Δx |
| time | 1 ts | Δx/U_lattice... | (convert via chosen Δx, Δt; U_lattice = U_SI·Δt/Δx) |
| force/span | lu²/ts² | N/m |
| power/span | lu³/ts³ | W/m |

Conversion recipe in Appendix A; all code paths in `src/thermo.py` annotated.

## 4. Testbed
- D2Q9 LBM, halfway bounce-back cylinder, Re = 100, D = 20 lu, 400×240,
  far-field Dirichlet top/bottom, reconstructing inflow, zero-gradient outflow.
- Solver validation (this session): Poiseuille channel with the same
  half-way BB code path reproduces the exact profile to 0.2% and the exact
  wall shear to 0.01% (momentum-exchange vs. G·H/2); actuator forcing uses
  exact momentum injection (Σ_k c_k Δf_k = F per cell per step, τ-independent).
- Shedding triggered by a small physical wake disturbance at t = 0; statistics
  over the last 30,000 of 60,000 steps.
- Validation (this geometry): Cd = 1.567 ± 0.009, Cl_rms = 0.284,
  St = 0.180 (refs. unconfined 2D: Cd ≈ 1.33–1.40, Cl_rms ≈ 0.25–0.33,
  St ≈ 0.165–0.17 at Re = 100). The Cd offset is consistent with the
  8.3% blockage ratio (D/H) and the inlet 4D upstream; a 4.2%-blockage,
  10D-inlet confirmation run (600×480) gives Cd = 1.447 ± 0.019,
  Cl_rms = 0.301, St = 0.170 — i.e. halving the blockage removes ~55% of the
  Cd offset and brings St within 3% of the unconfined reference 0.165,
  quantifying the geometry trend. *All cross-case comparisons share one geometry, so these
  offsets cancel in every Δ-quantity reported.*
- Controllers: steady base blowing (F0 = 2×10⁻⁴, and F0/4 via `--amp 0.25`),
  periodic forcing at the shedding period, opposition feedback (transverse
  base jets, gain K = 5×10⁻⁴), PPO policy (2 jets; Colab pipeline).

## 5. Results (2D, 60,000-step runs; statistics over last 30,000)
| controller | Cd ± σ | Cl_rms | St | ΔCd | P_saved | P_act | TṠ_extra | η_th (c=0) | η_th (c=10⁻²) |
|---|---|---|---|---|---|---|---|---|---|
| baseline | 1.567 ± 0.009 | 0.284 | 0.180 | — | — | — | — | — | — |
| steady (F0/4) | 1.567 ± 0.007 | 0.283 | 0.180 | −0.0005 | 4.8e-6 | 3.28e-4 | +1.4e-5 | **−3.37e-4** | −1.34e-3 |
| steady (F0) | 1.565 ± 0.004 | 0.284 | 0.180 | −0.0023 | 2.3e-5 | 1.35e-3 | +6.3e-5 | **−1.39e-3** | −2.39e-3 |
| periodic (St) | 1.564 ± 0.012 | 0.280 | 0.180 | −0.0027 | 2.7e-5 | 6.67e-4 | +2.7e-5 | **−6.67e-4** | −1.67e-3 |
| opposition | 1.483 ± 0.016 | 0.171 | 0.167 | +0.0841 | 8.41e-4 | −3.6e-6 | −1.71e-4 | **+1.02e-3** | +1.6e-5 |

**Findings:**
1. **ΔCd is nearly blind here; η_th is not.** All three open-loop controllers
   *increase* drag (ΔCd < 0, ≤ 0.17%) — under ΔCd they are "negligible
   perturbations". η_th shows each is strictly wasteful: steady blowing at
   F0 spends 1.35×10⁻³ of actuator power (58× the drag change it causes);
   periodic forcing spends 24× its drag saving; even the quarter-amplitude
   case spends 68× its tiny drag effect. Under ΔCd these controllers look
   harmless and publishable; under η_th they are engineering dead ends.
2. **Opposition control is net-positive — and ΔCd *understates* it.** Its
   5.4% drag reduction understates the thermodynamic benefit: wake
   dissipation drops 5.0% (TṠ_extra < 0, an extra 1.7×10⁻⁴ of power
   recovered) while the mean actuator work rate is ≈ 0 — the opposition jets
   alternate blowing/suction and on balance extract as much as they inject
   (P_act = −3.6×10⁻⁶; we report it as 0 with this idealized actuator model).
   Cl_rms falls 40% (0.284 → 0.171) and shedding slows (St 0.180 → 0.167),
   consistent with wake stabilization.
3. **The break-even sensing allowance is measurable.** Sweeping the
   sensing/computation cost c_p: opposition stays positive up to
   c_p ≈ 1.0×10⁻² per unit control-bandwidth (η_th = +1.6×10⁻⁵ there), then
   goes negative — a concrete energy budget for the sensing hardware, which
   ΔCd cannot express. All open-loop controllers are negative for any c_p ≥ 0.
4. P_act scales linearly with amplitude; P_saved does not (it reverses sign
   here) — η_th has an interior optimum in amplitude; locating it *requires*
   the metric (Fig. eta_budget.png).
5. *Geometry note:* absolute Cd/Cl_rms carry blockage/inlet offsets (§4);
   every cross-case Δ above shares one geometry. The 4.2%-blockage
   confirmation run (`baseline_wide`) is included in `results/`.

## 6. Discussion / limitations
- 2D, single Re, idealized momentum actuators (no plasma/synthetic-jet
  efficiency factor). Electrical input would multiply P_act by (1/η_elec − 1);
  for the open-loop controllers every realistic η_elec makes them worse. For
  opposition control the margin is structural: with P_act ≈ 0 the balance is
  dominated by P_saved + (−TṠ_extra), so the conclusion "opposition is the
  only net-positive controller" survives any actuator efficiency, while the
  break-even *sensing* budget c_p ≈ 10⁻² becomes the binding constraint.
- Absolute Cd/Cl_rms carry blockage (+8.3% D/H) and inlet-proximity offsets,
  quantified by the 4.2%-blockage confirmation run (Cd 1.567 → 1.447 when
  D/H is halved); all reported Δ-quantities share one geometry and are
  immune to these offsets.
- Opposition P_act came out slightly negative (−3.6×10⁻⁶): with idealized
  momentum actuators the feedback jets net-extract energy. Real actuators
  cannot extract; we therefore report η_th both with P_act = 0 and with
  |P_act| — the sign of the conclusion is unchanged.
- RL: environment + PPO pipeline released; full training trajectories in v2.

## 7. Data & code availability
Everything (solver, controllers, metric, audit, plots, Colab notebook) in the
repository; single-command reproduction: `python3 experiments/run_case.py baseline --resume`.

## Appendix A — unit conversion (fill with chosen Δx, Δt)
## Appendix B — audit keyword lists and per-paper rows (results/corpus_audit.json)
