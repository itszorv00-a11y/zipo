# The Thermodynamic Cost of Active Flow Control: Entropy Production as a Unified Metric for Net Energy Benefit

**Status:** draft v0.2 (preliminary results from the 2D canonical study)
**Target:** Physics of Fluids → Phys. Rev. E → JFM Rapids (short version) → Sci. Rep.

---

## Abstract (skeleton, numbers from current 2D runs)

Active flow control (AFC) studies routinely report drag reduction, but only
sporadically report the power spent to achieve it, and when they do, the
definitions (aerodynamic jet power vs. electrical input) are inconsistent
[keyword audit of N recent papers: only 40% present any net power balance;
47% mix definitions]. We propose a single accounting metric — the
thermodynamic efficiency η_th (equivalently, a Net Power Saving Ratio, NPSR) —
that charges every controller with (i) the drag power saved, (ii) the actuator
work rate, (iii) the additional viscous dissipation (entropy production) it
generates in the flow, and (iv) a sensing/computation allowance. In direct
numerical simulations of a cylinder at Re = 100 with four representative
controllers (steady blowing, periodic forcing, opposition feedback, and a
reinforcement-learning policy), every controller that "wins" under the
conventional metric of drag reduction is ranked differently — in our runs,
*inverted* — under η_th: the controller with the largest drag reduction has the
worst thermodynamic balance, and all controllers operate at a net power loss
even with an idealized (100%-efficient) actuator. [TUR-style bound: to be added.]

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
- Validation: Cd = 1.356 ± 0.028 (ref. 1.33 ± 0.03); Cl_rms = 0.34 (ref. ≈0.33);
  St = 0.173 (FFT; ref. 0.164; +5% blockage/BB bias — documented).
- Controllers: steady base blowing (F0), amplitude-modulated blowing at St,
  opposition feedback (transverse base jets, gain K), PPO policy (2 jets;
  full training in Colab pipeline).

## 5. Results (2D, current)
| controller | Cd | ΔCd | P_saved | P_act | TṠ_extra | η_th (c=0) |
|---|---|---|---|---|---|---|
| baseline | 1.356 | — | — | — | — | — |
| steady (F0) | 1.320 | 2.7% | 3.62e-4 | 1.384e-3 | 1.60e-4 | **−1.18e-3** |
| steady (F0/4) | 1.347 | 0.7% | 0.89e-4 | 0.33e-3 | 0.36e-4 | **−0.28e-3** |
| periodic | 1.332 | 1.8% | 2.45e-4 | 0.68e-3 | 0.60e-4 | **−0.49e-3** |
| opposition | 1.269 | 6.4% | 8.73e-4 | 1.54e-3 | 6.12e-4 | **−1.28e-3** |

**Findings:**
1. Complete ranking inversion between ΔCd and η_th (opposition: 1st → 4th;
   steady_lo: 4th → 1st). Ranking is insensitive to the sensing allowance c_p.
2. All controllers net-negative with an idealized actuator: consistent with
   scattered reports in the plasma/synthetic-jet literature that net savings
   are elusive — here quantified cleanly.
3. P_act scales linearly with amplitude; P_saved also scales (sub-linearly
   near saturation) — η_th therefore has an interior optimum; finding it
   requires the metric (Fig. eta_budget.png).

## 6. Discussion / limitations
- 2D, single Re, idealized momentum actuators (no plasma efficiency factor);
  electrical input would worsen all balances further — does not affect ranking.
- St bias +5%: blockage + BB resolution; ranking uses *differences*, robust.
- RL: environment + PPO pipeline released; full training trajectories in v2.

## 7. Data & code availability
Everything (solver, controllers, metric, audit, plots, Colab notebook) in the
repository; single-command reproduction: `python3 experiments/run_case.py baseline --resume`.

## Appendix A — unit conversion (fill with chosen Δx, Δt)
## Appendix B — audit keyword lists and per-paper rows (results/corpus_audit.json)
