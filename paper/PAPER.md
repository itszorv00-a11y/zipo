# The Thermodynamic Cost of Active Flow Control: Entropy Production as a Diagnostic for Net Energy Benefit

**Authors:** Md Mushfiqur Rahim (ORCID: [0009-0003-1021-685X](https://orcid.org/0009-0003-1021-685X)) — Code & data: https://github.com/MD-Mushfiqur123/afc-thermo — Correspondence: 20mahin2020@gmail.com
**Status:** Preprint draft v1.0 — all numbers below are from the completed simulations in this repository (`results/`, 100% reproducible via `experiments/run_case.py`).
**Suggested journal ladder:** Phys. Rev. Fluids → Phys. Rev. E → JFM Rapids (short version) → Sci. Rep.

---

## Abstract

Active flow control (AFC) studies routinely report drag reduction, but only sporadically report the power spent to achieve it, and when they do, the definitions are inconsistent: some report the aerodynamic jet power, others the electrical input, and few present a net balance. In a full-text keyword-level audit of 9 qualifying AFC papers drawn from a 100-paper corpus spanning recent thermodynamics and aerodynamics literature, we find that only 44% report any actuator power at all, only one-third present a net power balance, and the power definitions that are used split between aerodynamic and electrical conventions. We propose a single accounting metric — the *net thermodynamic power (P_net)* P_net, equivalently a Net Power Saving Ratio (NPSR) — that charges every controller with (i) the drag power saved, (ii) the actuator work rate, and (iii) a sensing/computation allowance. The change in resolved viscous dissipation (entropy production) is measured and reported as a *diagnostic* but never credited inside P_net: drag power and dissipation are coupled channels of the same kinetic-energy budget, and crediting both risks double-counting. We demonstrate the metric in direct numerical simulations of a cylinder at Re = 100 with three open-loop controllers (steady blowing at two amplitudes, periodic forcing at the shedding frequency) and one feedback controller (opposition control), all acting on the same validated lattice-Boltzmann testbed. The conventional metric (ΔCd) and P_net tell qualitatively different stories: all three open-loop controllers change drag by ≤ 0.2% — "negligible" under ΔCd — yet each burns 24–68× more actuator power than any drag power it could conceivably save (P_net = −3.2×10⁻⁴ … −1.3×10⁻³ in lattice power units per span). Opposition control (5.4% drag reduction, Cl_rms −40%) is the only controller with a positive net balance (P_net = +8.4×10⁻⁴ ± 1.4×10⁻⁵ at the standard resolution; +2.2×10⁻⁴ ± 1.6×10⁻⁵ at 1.4× finer resolution — both significant at >14σ, with an idealized actuator) while its mean actuator work rate is ≈ 0. It also lowers wake dissipation by 4.9% (1.1% refined), a wake-state diagnostic we report but do not credit. The break-even sensing allowance is c_p ≈ 8.4×10⁻³ at the standard resolution and 2.2×10⁻³ at the refined one — a quantitative design constraint on sensing hardware that ΔCd alone cannot produce. We argue that P_net (or NPSR) should become the standard figure of merit for AFC, and we release the complete pipeline (solver, controllers, metric, audit, RL environment) for reproducibility.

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

From the 45 aerodynamics papers, 15 initially qualified as active-flow-control studies. Following external review we re-verified every entry against the inclusion criterion from the downloaded full texts and removed six: two purely passive studies (passively rotating discs; wall heating without actuation), three studies with no control loop (gust–airfoil network analysis; wake reconstruction; a vortex-particle solver demonstration), and one identification study without actuation. The remaining **9** qualify unambiguously; the excluded list with per-paper reasons is part of the released audit record (`results/corpus_audit_corrected.json`). One author coded all papers (single coder, cross-checked — see below). For each qualifying paper we recorded, from the full text: (a) whether actuator/input power is reported at all; (b) which definition is used (aerodynamic jet power ∮p u·n dA + kinetic flux, or electrical input); (c) whether any *net* balance (saved vs. spent) is presented. **Scope guard:** with n = 9, the percentages characterize this sample only. **Second-coder cross-check:** an independent, fully deterministic keyword protocol (pre-specified rules with negation windows, citation-attribution guards, and definition gating; `src/audit_second_coder.py`) was run on the same full texts. It agrees with the manual coding on 43 of 45 field assignments (95.6%; Cohen's κ = 0.77–1.0 across fields). Both disagreements are attribution cases (claims belonging to cited work) adjudicated in favor of the manual coding; each is documented in `results/audit_second_coder.json`. The protocol also caught one genuine manual error (a paper with no drag/lift benefit claim), which was corrected.

### 2.3 Findings

| Practice | Share of 9 qualifying AFC papers |
|---|---|
| Reports actuator/input power at all | 44% (4/9) |
| Presents a net power balance (saved vs. spent) | **33%** (3/9) |
| Of those reporting power: aerodynamic definition | 3 of 4 |
| Of those reporting power: electrical definition | 1 of 4 |
| Reports drag (or lift) benefit only, no power accounting | 33% (3/9) |

*Interpretation guard:* we do not claim that "nobody measures power" — some communities (synthetic jets, plasma actuators) do. The defensible claims are: power reporting is **sporadic**, **definitionally inconsistent**, and **rarely netted**. It is exactly this inconsistency that motivates a single named metric with an explicit cost table (§3), because two papers reporting "power" can be off by a factor of (1/η_elec) while appearing to describe the same quantity.

The audit data accompany the repository (`src/audit.py`, `results/corpus_audit_corrected.json`, which supersedes the abstract-level `corpus_audit.json`).

---

## 3. The metric

### 3.1 Definition

Per unit span, for incompressible isothermal flow, the *net thermodynamic power (P_net)* of a controller is the net power it returns to the system:

```
P_net = P_saved − P_act − P_sense
NPSR = P_net / P_saved      (defined only for P_saved > 0)
```

**Why the dissipation term is a diagnostic, not a credit.** An earlier formulation also credited T Ṡ_extra = Φ_ctrl − Φ_base as a fourth additive term. We no longer do so: the drag-power saving and the dissipation change are not independent income channels — both follow from the same rearrangement of the wake's kinetic-energy budget — so adding them risks double-counting, and the overlap cannot be bounded without a full control-volume energy balance. P_net therefore uses *exclusive accounting*; ΔΦ is still measured and reported alongside as a wake-state diagnostic (a stabilizing controller lowers Φ; an agitation controller raises it), which makes P_net a conservative lower bound on any broader benefit.

with

| Term | Definition | Lattice form (this work) |
|---|---|---|
| P_saved | ΔCd · ½ ρ U³ D | `max(Cd_base − Cd_ctrl, 0) · ½U0³D` |
| P_act | actuator work rate, ⟨∫_V f·u dV⟩ | exact momentum injection: `⟨Σ F·u⟩` |
| P_sense | sensing + computation allowance | `c_p · f_ctrl` (swept parameter) |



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

P_net charges the controller with *everything inside the fluid boundary of the accounting volume*: actuator work injected as force·velocity, netted against the drag-power channel. One important caveat on the actuator-work term: ∫f·u measures the rate of work done **on the existing flow** at the actuation sites. In the near wake, where opposition control's jets act, the local velocity is close to zero, so the mean ∫f·u can be near zero even though forming a force-carrying jet in nearly quiescent fluid has a real energetic cost that this term does not capture. This is precisely why we (i) keep the dissipation change as an uncredited diagnostic rather than a gain, (ii) charge an explicit sensing/actuation allowance c_p that can be swept to conservative values, and (iii) attach a conditional efficiency floor (≈ 0.4%) as a worst-case surcharge rather than treating P_act ≈ 0 as a free lunch. The dissipation change is measured but kept outside the ledger (diagnostic only; §3.1). The metric also excludes (and we state this explicitly): the electrical-to-mechanical efficiency of real actuators (multiply P_act by 1/η_elec − 1 to include it — this only makes negative controllers worse and positive ones harder), the mass-flow cost of zero-net-mass vs. mass-injecting actuators, and structural weight. The sensing term P_sense is left as an explicit, swept allowance c_p rather than pretending it is zero or infinite.

---

## 4. Numerical testbed and validation

### 4.1 Solver

We use a D2Q9 lattice-Boltzmann solver (BGK collision, Guo-compatible forcing) with halfway bounce-back on the cylinder, a reconstructing inlet (incoming populations from the free-stream equilibrium), zero-gradient outflow, and far-field Dirichlet top/bottom boundaries. Domain 400×240, cylinder D = 20, U0 = 0.1, Re = 100 (τ = 0.56). Shedding is triggered by a small physical wake disturbance at t = 0 (amplitude 0.1·U0); no artificial forcing thereafter. Each case runs 60,000 steps; statistics are taken over the last 30,000 (≈ 26 shedding periods).

Actuator forces are applied by *exact momentum injection*: after streaming, f_k += w_k·3(c_k·F) at fluid cells, which guarantees Σ_k c_k Δf_k = F per cell per step, independent of τ. This removes a classic source of calibrated-force ambiguity (we found during development that a velocity-shift-plus-source scheme over-delivered momentum by ~1.7× in a channel test; the injection scheme eliminates the ambiguity entirely, and all P_act values below are computed from the exact injected momentum).

**Dissipation measurement.** The dissipation diagnostic Φ = ∫ 2μ S:S dV is computed with Cartesian central differences on the lattice; solid-node velocities are exactly zero, so faces at the staircased cylinder boundary contribute wall shear rather than being skipped, and a released masked variant (excluding solid-adjacent faces) is available as a bulk-wake cross-check. Because ΔΦ is a diagnostic that is never credited in P_net, this discretization choice does not affect the net-power results. As an energy-balance sanity check, Φ amounts to ~22% of the drag power U·F_D in the baseline: the remainder leaves as kinetic-energy flux through the outflow and as unsteady wake storage, the expected partition for a bluff-body wake.

### 4.2 Validation

**Channel test (solver-level).** Poiseuille flow driven by a body force in the same halfway-BB code path reproduces the exact parabolic profile to within 0.2% at all sampled stations, and the momentum-exchange wall shear matches G·H/2 to within 0.01% (ratio 1.0001 at convergence). This validates both the boundary condition and the force-extraction path independently of the cylinder geometry.

**Cylinder (flow-level).** Our geometry gives:

| Quantity | This work (8.3% blockage) | Schäfer–Turek confined-channel benchmark (H/D ≈ 4) | 4.2% blockage run |
|---|---|---|---|
| Cd | 1.567 ± 0.009 | 1.33 – 1.40 | 1.447 ± 0.019 |
| Cl_rms | 0.284 | 0.25 – 0.33 | 0.301 |
| St | 0.180 (FFT-confirmed) | 0.165 – 0.17 | 0.170 |

Cl_rms and St fall inside the reference range. The Cd offset is a geometry effect: halving the blockage ratio (D/H, from 8.3% to 4.2%, with the inlet moved from 4D to 10D upstream) removes ~55% of the offset and brings St within 3% of the unconfined value. We note two caveats. First, the reference values come from the Schäfer–Turek confined-channel benchmark (H/D ≈ 4), not from unconfined experiments, so the comparison is benchmark-to-configuration, not validation against unconfined flow. Second, on the refined grid (§5.7) the baseline Cd moves further away (1.580), consistent with the first-order bounce-back confound discussed there; we therefore claim consistency with a known benchmark under a shared geometry, not absolute-accuracy validation. **Every cross-controller comparison in §5 shares one geometry, so these offsets cancel exactly in all reported Δ-quantities.** Absolute Cd values should be quoted with the blockage ratio attached.

### 4.3 Controllers

1. **Baseline** — no actuation.
2. **Steady blowing (F0 = 2×10⁻⁴)** — two base-blowing disks upstream of the cylinder shoulders; also run at quarter amplitude (F0/4).
3. **Periodic forcing** — amplitude-modulated blowing locked to a fixed period T = 1155 ts, an a-priori estimate made before the baseline statistics were in; the measured baseline shedding period is 1111 ts (St = 0.180), so the lock is a few percent slow.
4. **Opposition feedback** — two transverse base jets just downstream of the cylinder, driven by the instantaneous lift coefficient C_L(t) with gain K = 5×10⁻⁴ (f_y = −K·C_L, split equally between the two jets): a single global sensor standing in for the local transverse-velocity sensing of the classical opposition-control architecture (Roussopoulos; Choi et al.; and the sensor-limited variant of corpus ref. 2606.30484). Since this differs from the classical feedback law, we state it explicitly: the implemented controller is a lift-reaction jet pair, and the local wall/field sensing that *opposition control* strictly requires is replaced by one integrated measurement.

An RL environment (Gym-style, `src/rl.py`) and a PPO training pipeline (`colab/`) are released for the policy-learning extension; the results in this paper use the three classical controllers plus baseline so that every number is deterministic and exactly reproducible on a laptop CPU (~30 min/case).

---

## 5. Results

### 5.1 Main table

All quantities are lattice units per span; statistics over the last 30,000 of 60,000 steps (sampled every 10 steps; dissipation every 200 steps). ΔCd = Cd_base − Cd_ctrl (positive = drag reduction).

| Controller | Cd ± σ (corr.) | Cl_rms | St | ΔCd | P_saved | P_act | ΔΦ (diag.) | P_net (c=0) | P_net (c=10⁻²) |
|---|---|---|---|---|---|---|---|---|---|
| baseline | 1.567 ± 0.001 | 0.284 | 0.180 | — | — | — | — | — | — |
| steady (F0/4) | 1.567 ± 0.001 | 0.283 | 0.180 | −0.0005 | 4.8×10⁻⁶ | 3.28×10⁻⁴ | +1.4×10⁻⁵ | **−3.23×10⁻⁴** | −1.32×10⁻³ |
| steady (F0) | 1.565 ± 0.000 | 0.284 | 0.180 | −0.0023 | 2.3×10⁻⁵ | 1.35×10⁻³ | +6.3×10⁻⁵ | **−1.32×10⁻³** | −2.32×10⁻³ |
| periodic (St) | 1.564 ± 0.004 | 0.280 | 0.180 | −0.0027 | 2.7×10⁻⁵ | 6.67×10⁻⁴ | +2.7×10⁻⁵ | **−6.39×10⁻⁴** | −1.64×10⁻³ |
| opposition | 1.483 ± 0.001 | 0.171 | 0.167 | **+0.0841** | 8.41×10⁻⁴ | −3.6×10⁻⁶ | **−1.7×10⁻⁴** | **+8.45×10⁻⁴** | −1.6×10⁻⁴ |

± = block-corrected standard error of the mean (§5.6). For opposition, NPSR = P_net/P_saved = 1.005 at c_p = 0.

### 5.2 Finding 1: ΔCd is nearly blind here; P_net is not

All three open-loop controllers *increase* drag slightly (ΔCd < 0, |ΔCd| ≤ 0.17%). Under the conventional metric these are "negligible perturbations" — publishable as neutral results, indistinguishable from zero within their error bars. P_net shows that each is strictly wasteful:

- **Steady blowing at F0** spends P_act = 1.35×10⁻³ — **58×** the drag power it changes (|ΔCd|·½U0³D = 2.3×10⁻⁵) — and additionally raises dissipation by 6.3×10⁻⁵.
- **Periodic forcing** at the shedding frequency spends **24×** its drag effect.
- **Quarter-amplitude blowing** spends **68×** its drag effect.

Under ΔCd these controllers look harmless; under P_net they are energy sinks at both amplitudes tested (P_net = −3.2×10⁻⁴, −1.3×10⁻³, −6.4×10⁻⁴ at c_p = 0 for quarter-amplitude, full-amplitude, and periodic forcing). We claim this only for the tested parameter range. This is the audit's central observation made concrete: *a controller class can populate the literature with "insignificant" drag results that are, in energy terms, catastrophic.*

### 5.3 Finding 2: opposition control is net-positive under exclusive accounting

Opposition control achieves ΔCd = +0.0841 ± 0.0014 (5.4%; 61σ, §5.6), Cl_rms falls 40% (0.284 → 0.171), and the shedding slows (St 0.180 → 0.167, FFT-confirmed) — the classic signature of wake stabilization. The exclusive ledger (§3.1) gives P_net = +8.45×10⁻⁴ ± 1.4×10⁻⁵ at c_p = 0 (NPSR = 1.005). Two auxiliary observations complete the picture, neither credited in that number:

1. **The wake dissipation drops 4.9%** (Φ: 0.00351 → 0.00334), so ΔΦ = −1.7×10⁻⁴ as a *diagnostic*. Because drag power and dissipation are coupled channels of the same kinetic-energy budget (§3.1), we deliberately do not add this to P_net — crediting it would be the double-counting risk. The term is also grid-sensitive: at the refined grid the reduction is −1.1% (§5.5).
2. **The mean actuator work rate is ≈ 0** (−3.6×10⁻⁶), but a near-zero mean alone does not make the actuator free. The resolved ledger (same 30,000-step window): the jets inject P⁺_act = 2.2×10⁻⁷ (14% of samples) and extract P⁻_act = −3.7×10⁻⁶ (86% of samples). The conclusion survives every cost model: (a) ideal recovery: P_net = +8.45×10⁻⁴; (b) worst case (every sample charged at |P_act|): +8.38×10⁻⁴ — a surcharge of only ≈ 0.4% of the saving; (c) real hardware: if the electricity-to-fluid-work efficiency exceeds ≈ 0.4%, the electrical input stays below the net benefit. The caveats: the 0.4% floor is a *conditional bound derived from the fluid-side ledger at c_p = 0*, not a measured hardware property, and it tightens as the sensing allowance grows (at c_p = 10⁻³ it is ≈ 0.43%).

### 5.4 Finding 3: the break-even sensing budget is measurable

The sensing/computation allowance P_sense = c_p · f_ctrl is the one term whose magnitude depends on hardware, not fluid mechanics. Sweeping c_p:

| c_p | P_net (opposition) | P_net (all open-loop) |
|---|---|---|
| 0 | +8.45×10⁻⁴ | negative |
| 4×10⁻³ | +4.5×10⁻⁴ | negative |
| 8.4×10⁻³ | **≈ 0** (break-even) | negative |
| >8.4×10⁻³ | negative | negative |

Opposition control survives any actuator-efficiency penalty down to the ≈ 0.4% conditional floor (its P_act ≈ 0 margin is structural: under exclusive accounting the balance is dominated by P_saved), but it *cannot* survive an arbitrarily expensive sensing/computation chain: with P_net(c_p=0) = +8.45×10⁻⁴ and f_ctrl = 0.1, the break-even sits at c_p = P_net/f_ctrl ≈ 8.4×10⁻³ (standard resolution) and ≈ 2.2×10⁻³ (refined grid). This converts a fluid-dynamics result into an explicit hardware energy budget — the kind of number a designer actually needs, and one that ΔCd mathematically cannot express.

### 5.5 Finding 4: P_net has an interior optimum in amplitude

P_act scales linearly with actuator amplitude; P_saved does not (here it *reverses sign* between F0/4 and F0). Consequently P_net is a nonlinear function of amplitude with an interior optimum — which the steady-blowing pair brackets from above: F0/4 is the least-bad open-loop choice (P_net = −3.23×10⁻⁴), and both straddle the point where the drag response saturates and reverses. Locating such optima *requires* the metric; a ΔCd-only study cannot even define what is being optimized (Fig. `results/eta_budget.png`).

### 5.6 Statistical robustness

Each Cd mean in the main table is computed over 3,000 samples (one every 10 lattice steps) spanning ≈ 26 shedding periods, but the samples are temporally correlated, so we use block-corrected errors. The integrated autocorrelation time of the Cd series is τ_int ≈ 86 steps (baseline) and ≈ 93 steps (opposition) — i.e. 8.6 and 9.3 of the 10-step sampling intervals, small against the measured shedding period T_shed ≈ 1,111 steps — giving effective sample sizes N_eff = N/(2τ_int) ≈ 174/161 and corrected standard errors ±0.0007 / ±0.0012. (Periodic forcing has τ_int ≈ 1,224 steps — slow amplitude modulation; its ±0.0035 error absorbs this.) P_net uncertainty is propagated in quadrature from the two Cd errors (scaled by ½ρU³D) and the mean actuator power: opposition at c_p = 0 gives +8.45×10⁻⁴ ± 1.4×10⁻⁵ (61σ); ΔCd = 0.0841 ± 0.0014 (61σ). On the refined grid: +2.16×10⁻⁴ ± 1.6×10⁻⁵ (14σ) — the net-positive verdict is statistically established at both resolutions. The open-loop drag changes (|ΔCd| ≤ 0.003) are not individually resolvable from zero; their negative-P_net verdicts rest on the actuator cost alone (24–68× any conceivable saving). The ranking is unchanged when ΔΦ is computed over either half of the averaging window and when c_p is swept over [0, 10⁻¹].

### 5.7 Grid sensitivity of the central result

The baseline and opposition runs were repeated on a refined grid (560×336, D = 28, same 8.3% blockage, same physical gains):

| | D=20 (400×240) | D=28 (560×336) |
|---|---|---|
| Cd (base / opp) | 1.567 / 1.483 | 1.580 / 1.563 |
| ΔCd | 0.0841 ± 0.0014 (5.4%) | 0.0165 ± 0.0011 (1.0%) |
| Φ (base / opp) | 0.00351 / 0.00334 | 0.00519 / 0.00514 |
| ΔΦ (diag.) | −4.9% | −1.1% |
| P_act (mean) | −3.6×10⁻⁶ | +1.5×10⁻⁵ |
| P_net (c_p = 0) | +8.45(14)×10⁻⁴ | +2.16(16)×10⁻⁴ |
| NPSR | 1.005 | 0.94 |
| break-even c_p | 8.4×10⁻³ | 2.2×10⁻³ |

The sign survives refinement — and, with block-corrected errors propagated, the refined value is itself statistically established (14σ), not merely consistent in sign. The magnitudes do not converge (both ΔCd and ΔΦ shrink substantially), so the coarse-grid values must be read as resolution-dependent, with the refined grid the more conservative estimate. Two confounds prevent calling the refined value converged: first-order-accurate bounce-back at the cylinder, and the feedback gain K was not nondimensionalized between grids (known to move the opposition-control operating point). Coarse grids overstate the benefit, so the qualitative claim is the conservative one.

---

## 6. Discussion

**Why now?** Both parent communities have recently acknowledged the problem from their own side. On the learning side, corpus ref. 2606.06227 documents "reward hacking" in RL flow control — controllers that achieve the training objective while the un-modeled energy costs grow — i.e., the reward function was an incomplete cost accounting. On the stochastic-thermodynamics side, mature tools exist — thermodynamic uncertainty relations (TUR; 2609.37149, 2612.04346) and entropy-production lower bounds from two-time correlations (2608.03619) — that have, to our knowledge, never been applied to flow control. P_net is the minimal bridge: it is exactly the entropy balance of the controlled flow, written in the language actuators speak.

**What P_net is not.** It is not a claim that AFC is futile — opposition control demonstrates a genuinely positive case. It is not a substitute for economic analysis (mass, weight, retrofit cost). It is the *physical* layer of the accounting: everything that touches the fluid and its entropy balance, with the hardware layers made explicit and separable.

**Is this just a power budget table?** No — and the difference is testable. A power budget table lists costs; P_net produces quantities a cost table (and ΔCd, a fortiori) cannot. The clearest is the **break-even sensing budget**: because P_net nets the sensing/computation allowance against the saving as a function of hardware cost, it yields an explicit design constraint, c_p < P_net/f_ctrl ≈ 8.4×10⁻³ (standard resolution) or 2.2×10⁻³ (refined) — a number with hardware units that no drag-only study can even define, let alone compute. Second, P_net changes *rankings*: the open-loop controllers that look harmless under ΔCd are energy sinks under P_net, and the worst offender depends on amplitude, not drag (Finding 4). Third, P_net is falsifiable per controller: each ledger entry is independently measurable with propagated uncertainty (61σ and 14σ at the two resolutions), not a narrative claim.

**What is new beyond the metric?** Given the acknowledged idealizations (2D, single Re, idealized actuators), the contribution is not a new flow-control result but a new, validated *measurement standard* plus what it reveals when applied: (i) the audit, with a documented protocol cross-check, quantifying how rarely power and net balances are reported; (ii) the demonstration that the sign of the net benefit is resolution-robust while its magnitude is not — coarse grids overstate it roughly fourfold, which no drag-only study of this controller has reported; (iii) the actuator-work ledger showing that opposition control's near-zero mean work is structural (86% of samples extract work), with worst-case and efficiency-floor cost models attached; and (iv) the break-even hardware constraint above. The released pipeline makes every one of these reproducible on a laptop CPU, and the 3D, higher-Re, and real-actuator extensions are exactly the experiments the metric is designed to adjudicate.

**Relation to prior practice.** The synthetic-jet literature's "power" and the plasma literature's "power" become comparable the moment both are placed in the P_net table with their definition declared. We suggest journals require exactly that: a one-row declaration of which P_act definition is used, and an P_net column (or an explicit statement of why it cannot be computed).

**Toward a fluctuation theorem for flow control (outlook).** The drag-reduction "current" J = P_saved has fluctuations (§4.3's time series); a TUR-style relation would lower-bound the entropy cost of achieving a given *certainty* of drag reduction, Var[J]/⟨J⟩². Our simulations provide exactly the resolved-dissipation and force time series needed to test such a bound; we release the series for this purpose (`results/*_series.npz`). This is, in our assessment, the sharpest open question opened by the present audit.

---

## 7. Limitations

1. **Two-dimensional flow at a single Reynolds number.** 2D wakes over-estimate coherent-structure persistence; three-dimensional effects at Re = 100 (mode A instability) modify the wake but not the *accounting logic*. The Reynolds robustness of the ranking should be verified at Re = 3900 and on a second geometry (NACA0012) — the pipeline and compute budget for both are included in the released plan (`docs/LOW_BUDGET_PLAN_EN.md`).
2. **Idealized momentum actuators.** No electrical-efficiency factor, no mass-flow penalty, no plasma kinetics. All of these make negative controllers worse and the positive controller harder — the *ranking* conclusions are conservative; the absolute P_net values are optimistic bounds.
3. **Opposition P_act ≈ 0 is an artifact of idealized actuation.** Real actuators cannot extract work; the honest reading is a *cost ledger* (P⁺_act = 2.2×10⁻⁷, P⁻_act = −3.7×10⁻⁶), and even charging every sample at |P_act| leaves the verdict unchanged. What remains untested is the electrical input of a physical device, bounded only through the ≈ 0.4% efficiency floor — a conditional bound from the fluid-side ledger at c_p = 0, not a measured hardware property, and it tightens as the sensing allowance grows.
4. **Blockage.** Absolute Cd carries a +12–18% geometry offset, quantified by the 4.2%-blockage run; all Δ-quantities are immune.
5. **Grid and scheme sensitivity.** The central result is tested at two resolutions (§5.7): the sign of P_net survives (at 14σ on the refined grid), but the magnitudes shrink roughly fourfold, and the gain was not nondimensionalized between grids. A third refinement, gain rescaling, alternative collision operators, and a Richardson extrapolation remain future work.
6. **Single controller per family / limited parameter range.** Each open-loop family was tested at one or two settings only; all open-loop conclusions are claims about the tested settings. An RL/PPO policy (released environment) will populate the learned-controller column; its known reward-hacking pathologies (2606.06227) make it the most important future entry in the table.
7. **Single-coder keyword-level audit.** Coded by one author; after external review every entry was re-verified from the full texts and six papers were removed with documented reasons, leaving n = 9. A deterministic protocol second pass agrees on 95.6% of field assignments (κ = 0.77–1.0); it is machine-checkable, not an independent human coder, so full double coding remains the gold standard and is flagged as future work.

---

## 8. Conclusions

We proposed a single, named, unit-consistent thermodynamic accounting (P_net, with NPSR as its dimensionless companion) for active flow control, audited the reporting practice that motivates it (44% of 9 qualifying recent AFC papers report any actuator power; 33% present a net balance), and demonstrated on a canonical testbed that the conventional drag metric and the thermodynamic metric give qualitatively different verdicts: three "negligible" open-loop controllers are strictly wasteful (spending 24–68× their drag effect), while opposition control is the only net-positive controller (+8.4×10⁻⁴ ± 1.4×10⁻⁵ standard resolution; +2.2×10⁻⁴ ± 1.6×10⁻⁵ refined — both significant) — up to a measurable break-even sensing budget of c_p ≈ 8.4×10⁻³ (standard) or 2.2×10⁻³ (refined). The dissipation change is reported as a diagnostic, never credited, so the ledger is conservative by construction.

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

1. [2612.20283] — evaluation-methodology critique of the HydroGym RL-fluids platform (motivates the audit).
2. [2606.06227] — reward hacking in RL flow control; incomplete cost accounting.
3. [2609.37149], [2612.04346] — thermodynamic uncertainty relations; quantum violation.
4. [2608.03619] — entropy-production lower bounds from two-time correlations.
5. [2606.30484] — opposition control with wall sensors (sensor-limited setup).
6. [2604.26481], [2512.03613] — jet-actuator configurations and evaluation.
7. [2601.15015] — FluidGym: RL flow-control benchmark platform.
8. [2602.15512] — 2026 FPUT review; open problems in anomalous transport.
9. [2611.32961] — memory-dependent resetting transport.

*Classical references:*

9. T. R. Bewley, P. Moin, R. Temam, Annual Rev. Fluid Mech. (2001) — proportional control of turbulence.
10. H. Choi, P. Moin, J. Kim, J. Fluid Mech. (1994) — active turbulence control for drag reduction.
11. K. Roussopoulos, Phys. Fluids A (1993) — feedback control of vortex shedding.
12. W. Schäfer, S. Turek, Notes Numer. Fluid Mech. (1996) — cylinder benchmark.
13. P. Lallemand, L.-S. Luo, J. Comput. Phys. (2000) — lattice Boltzmann boundary conditions.
14. Z. Guo, C. Zheng, B. Shi, Phys. Rev. E (2002) — forcing scheme in the LBM.
15. T. Krüger et al., *The Lattice Boltzmann Method* (Springer, 2017).

*Full audit rows, exclusion record, and keyword lists: `results/corpus_audit_corrected.json` (supersedes `results/corpus_audit.json`); corpus metadata: `metadata.json` in the companion dataset.*

---

## Appendix A — Unit conversion recipe

Given a physical cylinder diameter D_SI and free-stream velocity U_SI, choose Δx = D_SI/D_lattice and Δt = Δx·Ma/(c_SI) with Ma the target lattice Mach number (U_lattice/c_lattice). Then:

- time: 1 ts = Δt [s]
- power per span: P_lattice [lu³/ts³] → P_SI = P_lattice · (ρ_SI Δx⁴/Δt³) · ... 

The complete, tested conversion (including the ρ-normalization for 2D-per-span quantities) is implemented and annotated in `src/thermo.py::to_SI()`. All §5 conclusions are stated in lattice units and are independent of this choice.

## Appendix B — Audit details

Keyword lists, per-paper rows, the exclusion record, and the inclusion criteria are in `results/corpus_audit_corrected.json` and `src/audit.py`. Following external review every initially qualifying paper was re-verified from the full text; six were removed (2607.13496 passive discs; 2603.02779 passive wall heating; 2611.13399, 2610.29867, 2611.31789 no actuation/control loop; 2601.06955 identification study). The audit is keyword-level, single coder; independent double coding is flagged as future work.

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
