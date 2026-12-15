# Research Gap Report: Recent Literature in Thermodynamics & Aerodynamics
**Corpus:** 100 arXiv papers (55 thermodynamics, 45 aerodynamics), submitted Mar 2025 – Dec 2026, downloaded, text-extracted and read in full-digest form (abstract + extracted future-work/limitation/open-question statements; 78/100 papers contain explicit such statements).

---

## 1. Corpus overview

**Thermodynamics (55 papers, Jul 2026 – Dec 2026):**
- Quantum thermodynamics & quantum thermal machines (~12): Bose–Hubbard Otto machines (2611.24483), TUR violations in quantum machines (2609.37149, 2612.04346), autonomous work operators (2607.20602), quantum batteries (2607.27985), quantum-dot thermoelectrics/thermometry (2611.30315, 2611.14991).
- Stochastic thermodynamics, control & information (~10): bounded-temperature optimal protocols (2612.12041), thermodynamic computing speed limits (2608.27938), entropy-production lower bounds (2608.03619), adaptive control as information flow (2610.04822), thermodynamic cost of prediction (2611.20248).
- Thermal transport & thermoelectric materials (~15): Heusler screening (2610.18179), symmetry-efficient lattice-thermal-conductivity ML (2610.29634), Zintl topotaxy (2608.22989), dimensionality-mismatched transport (2608.16261), Fe₂VAl (2607.06878), phonon-drag anomalous Nernst (2612.21458), orbital Nernst (2609.27604), thermal magnons (2609.09674).
- Nonequilibrium statistical mechanics fundamentals (~10): ballistic transport in N^P-symmetric lattices (2612.10759), Toda coarse-grained thermalization (2611.09287), Tsallis entropy derivation (2611.12441), long-range Ising criticality (2612.14696), non-Poissonian resetting (2612.21205).
- Simulation methodology & materials data (~8): EDMD prefetching (2612.19905), nested-sampling melting points (2612.02244), hybrid ML diffusion prediction (2611.15235).

**Aerodynamics (45 papers, Mar 2025 – Dec 2026):**
- ML surrogates / neural operators (~9): drag prediction transformers (2609.31765), unsteady rotor loads (2609.21590), turbomachinery neural operators (2609.16066), architecture benchmarking (2607.13866), surrogate-Newton OOD correction (2608.04400).
- RL & active flow control (~7): robust multi-jet control (2604.26481), quantum RL control (2601.17801), reward hacking in physical RL (2606.06227), closed-loop instability of wall estimators (2606.30484), HydroGym reproducibility critique (2612.20283).
- Unsteady/ROM/system identification (~6): inviscid memory limits (2604.16633), viscous unsteady thin-airfoil theory (2609.05839), ROM-constrained optimization of chaotic flows (2610.40426), lift-element networks (2611.13399).
- Wind energy & rotors (~6): wake–blade coupling (2605.10737), floating-turbine FNO wake reconstruction (2611.31789), wind-power statistics (2607.25863), GPU vortex-particle multirotor solver (2610.29867).
- Numerical methods (~7): GPU HDG DNS (2608.27863), ghost-cell reconstruction (2609.10165), ALE-DG Boltzmann (2607.00199), UGKS adjoint & shape optimization (2611.28923, 2606.00645), rarefied satellite solver (2611.41043).
- Experimental & canonical flows (~10): rotating-disc drag (2607.13496), skin-friction structure ID (2601.06955), plasma-actuator truck drag (2512.03613), wall-heating transition on airships (2603.02779), polymer-modified 2D turbulence (2612.16643), membranes/samaras/pump foils, tornado models, vortex-generator heat exchangers (2610.39780).

---

## 2. Prioritized research gaps

### G1. Coupled aerodynamic–thermal (conjugate) ML surrogates — the largest cross-field hole
The corpus has strong aerodynamic surrogates (2609.31765, 2609.16066) and strong thermal/thermoelectric ML (2610.29634, 2610.18179), but **no paper couples them**: no neural surrogate predicts aerodynamic performance and surface heat transfer / temperature fields together, and 2609.31765's future work explicitly asks for "coupled prediction of surface pressure and shear-stress fields". The closest works sit in separate silos: wall-heating-induced transition (2603.02779), vortex-generator heat exchangers (2610.39780), reacting turbine-burner LES (2603.28797).
**Concrete project:** physics-informed neural operator for conjugate heat transfer + aerodynamic loads on wings/heat exchangers; aerothermoelastic surrogates for hypersonics and VLEO.

### G2. Thermodynamic accounting of active flow control
The RL-for-flow-control literature is booming, but 2606.06227 (reward hacking) shows controllers win on the stated reward while ignoring physical energy costs, and 2604.09434 admits "performance is inherently limited by the simplicity of the control law". Meanwhile stochastic thermodynamics has mature tools (entropy production bounds 2608.03619, TURs 2609.37149) that **nobody applies to flow control**: no paper in the corpus bounds or measures the entropy production / net energetic cost of an active-flow-control strategy against the drag saved.
**Concrete project:** define a thermodynamic efficiency metric for active flow control (drag saved minus actuation + sensing + computation dissipation), analyze with TUR-style fluctuation bounds; directly answers both communities' stated needs.

### G3. Gradient-based optimization of chaotic / unsteady flows
2610.40426 states plainly: "gradient-based optimization with high-fidelity CFD is currently impractical for chaotic flows, and gradient-based aerodynamic design remains largely limited to RANS". Their shadowing/ROM idea is a first step; sensitivity analysis under chaos (shadowing-based adjoints, least-squares adjoints over long horizons) remains open, and 2604.16633 shows a fundamental obstruction: inviscid unsteady aerodynamics has non-fading memory (t^{-3/2} kernel), breaking finite-dimensional system identification.
**Concrete project:** chaos-robust discrete adjoints or probabilistic sensitivities for flutter / gust / wake problems beyond RANS.

### G4. Out-of-distribution generalization & uncertainty quantification for aerodynamic neural surrogates
2608.04400 demonstrates the failure mode (unreliable OOD predictions) and patches it with Newton correction; 2610.23298 asks "how far can a learned boundary be trusted between simulations?"; 2612.20283 documents that even benchmark platforms reproduce wrong baselines. No corpus paper provides calibrated UQ for field-level aerodynamic surrogates under geometry/condition shift.
**Concrete project:** conformal/Bayesian UQ wrappers for neural operators; OOD-triggered fallback to Newton–Krylov CFD.

### G5. Rarefied/multiscale aerodynamics for VLEO: 3D adjoint design
2611.41043 builds satellite aeroheating down to 120 km and 2611.28923 builds a UGKS discrete adjoint — but only 2D. The stated future work of the latter: "extending to high-dimensional design spaces and 3D multiscale flows with complex geometries". No paper does gradient-based shape optimization of a satellite in the transitional regime.
**Concrete project:** 3D UGKS/DG-adjoint shape optimization of VLEO satellite surfaces for drag-minimal, heat-safe designs.

### G6. Magneto-thermoelectric and transverse-thermoelectric mechanisms
Two explicit open mechanisms: (a) Fe₂VAl — dynamic effects of antisite magnetic moments on thermopower "remain a challenge for future studies" (2607.06878); (b) phonon-drag anomalous Nernst — cooperative phonon-drag/extrinsic-skattering contributions "interesting topics for future studies" (2612.21458); plus thermal-magnon mechanism weights "remain unresolved" (2609.09674), and Heusler screening needs scattering-limited transport beyond constant-τ (2610.18179).
**Concrete project:** first-principles + Boltzmann-with-real-scattering treatment of phonon drag in transverse responses; dynamic mean-field for antisite moments.

### G7. Microscopic mechanism of tribocharging (especially identical materials)
2610.36757: "the physical origin that unifies these macroscopic observations remains unresolved"; identical-material charging defies thermoelectric models. A long-standing open problem with granular-flow and planetary relevance.
**Concrete project:** couple collision-dynamics MD with electronic contact-potential statistics to predict charge transfer for identical dielectrics.

### G8. Quantum thermal machines: control back-reaction and regime-dependent TURs
2607.20602: "the true efficiency, cost, and fundamental limitations of thermodynamic protocols at the quantum scale remain inaccessible" because control cost is ignored; 2612.04346: refined TUR bounds "that explicitly factor in the operating regime" remain open, and whether the two-level precision infimum can be lowered by a third terminal is unresolved; 2609.37149 demonstrates TUR violations but future uses (autonomous precision clocks) are unexplored; 2611.24483 leaves microscopic implementation of interaction-stroke transformations unspecified.
**Concrete project:** self-contained quantum engine including control-system Hamiltonian; experimentally grounded regime-aware TUR bounds.

### G9. Benchmark & evaluation methodology for ML-based flow control
2612.20283 documents invalid baseline comparisons and unrealizable controllers in a widely used RL-fluids platform; 2606.06227 documents reward hacking; 2606.30484 shows offline-accurate estimators destabilize in closed loop. The field's evaluation methodology is the bottleneck, not the algorithms.
**Concrete project:** a verified, physically realizable benchmark suite (actuator/sensor constraints, energy costed rewards, closed-loop metrics) with signed baseline reproducibility.

### G10. Anomalous transport & resetting fundamentals
FPU open problems persist (2612.10759 cites a 2026 review of open problems); Toda coarse-grained thermalization timescales uncharacterized (2611.09287); non-Poissonian resetting explored only for Ising — extensions to mean-field, Potts, conserved dynamics "could" be studied (2612.21205); higher-order corrections beyond generalized hydrodynamics remain open (2611.18316, 2611.16247).

---

## 3. Cross-cutting observations
- **The two fields barely touch.** Only ~4/100 papers are genuinely aerothermo-thermal (2603.02779, 2603.28797, 2610.39780, 2611.41043). G1, G2 sit exactly on this interface.
- **ML is everywhere but UQ and energy accounting are not.** Surrogates predict fields; almost none predict their own error or cost.
- **Experiment–simulation closure is a recurring lament:** volumetric PTV vs LES (2606.14342), rotating discs (2607.13496), pump foils (2603.14434), samaras (2603.08746) all end with "future work: targeted measurements".
- **Reproducibility debt:** the sharpest critical paper in the corpus (2612.20283) is about other papers' invalid comparisons.

## 4. Curated gap list after fresh web/news verification (Dec 2026)

Fresh searches (web + news, Jun 2025 – Dec 2026) were run against each gap to check for crowding, closure, or new activity. Four gaps were cut; two were narrowed.

### CUT — crowded, competitive, or already closed
| Gap | Why cut (evidence) |
|---|---|
| G3 gradient-based optimization of chaotic flows | Multiple groups actively competing: ensemble-averaged adjoint method (Chaos 36, Dec 2026), OGF online gradient flow (2507.05149), hybrid stabilized march (arXiv 2612.08344). No longer open territory. |
| G4 OOD/UQ for neural surrogates | Flooded: Conformal Prediction for Neural Operators (2606.09923), Structure-Aware Epistemic UQ (2603.11052), Bayesian inverse design, active operator learning (JCP 2026). Generic PDE-UQ work now saturates this. |
| G5 VLEO rarefied satellite shape optimization | Closed: arXiv 2612.03466 (Dec 2026) delivers exactly this — adjoint shape optimization of VLEO satellites in multi-species rarefied flow, 30–41% drag reduction. |
| G9 RL flow-control benchmarking | Being fixed by major groups: FluidGym differentiable benchmark suite (arXiv 2601.15015, ICML 2026 poster; PPO/SAC/TD-MPC baselines released), plus HydroGym's Nature paper response. Evaluation-methodology gap is closing fast. |

### NARROWED — original phrasing too broad, keep only the sub-question still open
- **G1 → external-aerodynamic aerothermal surrogates.** Conjugate-heat-transfer surrogates now exist for *internal* flows (gyroid heat exchangers, microchannel PINNs, heat-exchanger ML reviews), but coupling external aero loads + surface heat transfer on wings/vehicles in one surrogate remains unclaimed.
- **G6 → phonon-drag × extrinsic scattering in transverse thermoelectricity, and dynamic antisite magneto-thermoelectric coupling.** Anomalous-Nernst materials work is hot (CoPt films, TaSb₂, stacked-2D Berry curvature), but the named mechanism combinations remain unexplored.

### KEPT — verified still open (ranked)
1. **G2 Thermodynamic accounting of active flow control** — news and web show zero movement; RL-AFC literature still optimizes rewards with no net-energy/entropy-production budget. Cleanest open interface.
2. **G10 Anomalous transport & non-Poissonian resetting** — the 2026 FPUT review (JSP 193, 134 / arXiv 2602.15512) explicitly lists open problems; memory-dependent resetting in quantum many-body transport just opened (arXiv 2611.32961, Nov 2026). Moderate competition.
3. **G7 Tribocharging of identical materials** — still open (2026 Nat. Rev. Chem. review: "mechanism remains unclear and theories are inconsistent"), but flagged HIGH COMPETITION: ISTA, and multiple Nature Communications groups published in 2026.
4. **G8 Quantum thermal machines: control back-reaction** — the specific back-reacting work-operator question is untouched, but the surrounding TUR/coherence field is very active (relativistic TURs 2511.09369, coherence bounds 2605.04648). Flagged COMPETITION.
5. **G1-narrowed External aerothermal surrogate** (see above).
6. **G6-narrowed Transverse-thermoelectric mechanisms** (see above).

Note: mainstream news/tweet channels carry no coverage of any of these research-level questions (verified by news search — results were irrelevant general energy/tech stories); the decisive signals are arXiv/journal activity, which is what the table above reflects.

## 5. Recommended starting points (highest impact / feasibility)
1. **G2** (thermodynamic accounting of flow control) — new metric, low compute, directly uses corpus results from both sides; publishable in PR Fluids / PRE / Sci. Rep.
2. **G1-narrowed** (external aerothermal surrogate) — data-hungry but the clearest open territory; start with 2D conjugate heat transfer over an airfoil with suction/blowing.
3. **G10** (anomalous transport / memory-dependent resetting) — follow the 2026 FPUT open-problems list; theory + cheap numerics.
4. **G7** (tribocharging mechanism) — clean open fundamental question, but only enter with a differentiated microscopic angle given the 2026 competition.

---
*Method note: papers were selected by arXiv API (date-filtered 2025-01-01 → 2026-12-31, newest-first, stratified across the window; thermodynamics via thermodynamics/entropy/transport term queries in stat-mech/app-ph/chem-ph/class-ph categories, aerodynamics via flu-dyn + aerodynamic/wing/drag/flow-control terms). Full PDFs are in `/workspace/papers/pdf/`, extracted text in `/workspace/papers/txt/`, per-paper digests (abstract + future-work sentences) in `/workspace/papers/digests.json`, metadata in `/workspace/papers/metadata.json`.*
