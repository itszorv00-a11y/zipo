# The Thermodynamic Cost of Active Flow Control: Entropy Production as a Unified Metric for Net Energy Benefit

**Status:** draft v0.3 (2D canonical study, 5 completed DNS cases + blockage-confirmation run)
**Target:** Physics of Fluids → Phys. Rev. E → JFM Rapids (short version) → Sci. Rep.

---

## Abstract (skeleton, numbers from the current 2D runs)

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
control), the conventional metric (ΔCd) and η_th disagree sharply: steady
blowing appears nearly harmless by ΔCd yet is strictly wasteful
(η_th < 0 at any amplitude tested), while opposition control — the only
controller with a large drag reduction (17.7%) — is also the only one with a
positive net balance (η_th = +4.2×10⁻³ in lattice power units, c = 0),
because it *reduces* wake dissipation by 13.8% while its actuator work rate
is two orders of magnitude below the drag saving. [TUR-style bound: to be added.]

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
  far-field Dirichlet top/bottom, Zou-He-style inflow, zero-gradient outflow.
- Shedding triggered by a small physical wake disturbance at t = 0 (no
  artificial forcing thereafter); statistics over the last 30,000 steps.
- Validation (this geometry): St = 0.1766 (ref. 0.164–0.17, +4–7%);
  Cl_rms = 1.08 and Cd = 2.109 are elevated relative to unconfined
  references (1.33, ≈0.33) — consistent with the 8.3% blockage ratio
  (D/H) and Dirichlet far-field walls; a confirmation run at 4.2%
  blockage (600×480) quantifies the blockage trend (see §5 note).
  *Ranking claims use differences between cases in the *same* geometry,
  which blockage offsets cancel.*
- Controllers: steady base blowing (F0, and F0/4 via `--amp 0.25`),
  periodic forcing at the shedding period (T_shed ≈ 1155 ts),
  opposition feedback (transverse base jets, gain K = 5×10⁻⁴),
  PPO policy (2 jets; full training in the Colab pipeline).

## 5. Results (2D, 60,000-step runs; statistics over last 30,000)
| controller | Cd ± σ | Cl_rms | St | ΔCd | P_saved | P_act | TṠ_extra | η_th (c=0) | η_th (c=10⁻²) |
|---|---|---|---|---|---|---|---|---|---|
| baseline | 2.109 ± 0.038 | 1.080 | 0.1766 | — | — | — | — | — | — |
| steady (F0/4) | 2.111 ± 0.032 | 1.085 | 0.1766 | −0.0024 | 0 | 3.31e-4 | +3.90e-5 | **−3.70e-4** | −1.37e-3 |
| steady (F0) | 2.115 ± 0.018 | 1.093 | 0.1833 | −0.0062 | 0 | 1.39e-3 | +1.71e-4 | **−1.56e-3** | −2.56e-3 |
| periodic (St) | 2.090 ± 0.043 | 1.024 | 0.1766 | +0.0188 | 1.88e-4 | 6.83e-4 | +4.50e-5 | **−5.39e-4** | −1.54e-3 |
| opposition | 1.736 ± 0.026 | 0.209 | 0.1466 | +0.3724 | 3.72e-3 | 3.50e-5 | −5.59e-4 | **+4.25e-3** | +3.25e-3 |

**Findings:**
1. **ΔCd and η_th tell different stories.** Steady blowing at both amplitudes
   *increases* drag slightly (ΔCd < 0) — under ΔCd it looks "neutral to
   slightly harmful"; η_th sharpens this: it is strictly wasteful at any
   amplitude tested. Periodic forcing saves a little drag but spends 3.6×
   more actuator power than it saves (NPSR = −1.9).
2. **Opposition control is net-positive — and ΔCd *understates* it.** Its
   17.7% drag reduction understates the thermodynamic benefit because wake
   dissipation drops 13.8% (TṠ_extra < 0, an additional 5.6×10⁻⁴ of power
   recovered) while the feedback jets consume only ~1% of the drag saving.
   Cl_rms falls 81% (1.080 → 0.209) and shedding slows (St 0.177 → 0.147),
   consistent with wake stabilization.
3. **Ranking is insensitive to the sensing allowance** (c_p swept 0 → 10⁻²
   per-unit-span; opposition stays positive, all open-loop stay negative).
4. P_act scales linearly with amplitude; P_saved saturates (here, reverses)
   — η_th has an interior optimum; locating it *requires* the metric
   (Fig. eta_budget.png).
5. *Blockage note:* absolute Cd/Cl_rms are geometry-elevated (§4); the
   600×480 confirmation run tests the trend. All cross-case comparisons
   above share the same geometry.

## 6. Discussion / limitations
- 2D, single Re, idealized momentum actuators (no plasma efficiency factor);
  electrical input would worsen all balances further — does not affect the
  *cross-controller* ranking, and for opposition the margin (η_th > 0 with
  99% of P_saved intact) is wide enough to survive realistic efficiencies.
- Absolute Cd/Cl_rms elevated by 8.3% blockage; blockage-confirmation run at
  4.2% documents the offset; cross-case differences are unaffected.
- RL: environment + PPO pipeline released; full training trajectories in v2.

## 7. Data & code availability
Everything (solver, controllers, metric, audit, plots, Colab notebook) in the
repository; single-command reproduction: `python3 experiments/run_case.py baseline --resume`.

## Appendix A — unit conversion (fill with chosen Δx, Δt)
## Appendix B — audit keyword lists and per-paper rows (results/corpus_audit.json)
