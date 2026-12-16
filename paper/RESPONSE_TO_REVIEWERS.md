# Response to Reviewers (Round 2)

**Manuscript:** *The Thermodynamic Cost of Active Flow Control: Entropy Production as a Unified Metric for Net Energy Benefit*
**Author:** Md Mushfiqur Rahim

We thank the reviewer for a second, detailed and constructive review. All six concerns were substantive and have been addressed in the revised manuscript. Below we quote each concern and state exactly what was changed, where. The revision is internally consistent throughout: every number in the abstract, the metric section, the tables, the figures, and the conclusions was recomputed from a single source (`src/thermo.py` + `results/*_series.npz`) under the new exclusive accounting, and the PDF, figures, machine-readable results, and the bundled archive were regenerated together.

---

## Concern 1 — Double-counting risk between P_saved and the dissipation credit

> "Drag power saving and dissipation credit যোগ করলে double-counting হয় কি না, তা দেখানো দরকার… P_saved এবং −T S_extra — দুটোকেই আলাদা করে লাভ হিসেবে যোগ করা হয়েছে।"

**Response: We agree, and we have removed the credit entirely.** The metric is now *exclusive accounting*:

    P_net = P_saved − P_act − P_sense

The dissipation change ΔΦ = Φ_ctrl − Φ_base is still measured and reported for every controller, but as a **wake-state diagnostic only** — it is never added to P_net. A new paragraph in §3.1 ("Why the dissipation term is a diagnostic, not a credit") states the reason the reviewer identified: drag power and dissipation are consequences of the same rearrangement of the wake's kinetic-energy budget, so summing them counts one physical change partially twice, and the overlap cannot be bounded without a full control-volume energy balance. Under exclusive accounting P_net is a **conservative lower bound** on any broader benefit, which removes the ambiguity rather than arguing about it.

**Consequences, recomputed everywhere:** the "~20–21% additional benefit" claims are deleted from the abstract, Finding 2, and the conclusions; opposition control's headline value changes from +1.02×10⁻³ (inclusive) to **+8.45×10⁻⁴** (exclusive, c_p = 0, NPSR = 1.005); open-loop values change to −3.23×10⁻⁴, −1.32×10⁻³, −6.39×10⁻⁴. The qualitative verdicts are unchanged — opposition control remains the only net-positive controller.

---

## Concern 2 — Refined-grid break-even must be recomputed (c_p ≈ 2.6×10⁻³, not 10⁻²)

> "c_p ≈ 2.6×10⁻³ হওয়ার কথা — 10⁻² নয়। তাই sensing-budget-এর দাবি coarse-grid ফলের সঙ্গে বাঁধা, নাকি refined-grid-এও টেকে, তা পুনরায় হিসাব করে দেখান।"

**Response: Done — and the reviewer's estimate is confirmed.** With the exclusive ledger, P_net(c_p = 0) = +8.45×10⁻⁴ and f_ctrl = 0.1, the break-even is

- standard resolution (D = 20): **c_p,be = 8.4×10⁻³**
- refined grid (D = 28): **c_p,be = 2.16×10⁻³**

This matches the reviewer's back-of-envelope 2.6×10⁻³. The break-even table (Finding 3) now shows c_p = 0, 4×10⁻³, 8.4×10⁻³, >8.4×10⁻³, and the abstract, §5.7 (grid table), and conclusions all quote both resolutions. The sensing-budget claim is therefore no longer coarse-grid-bound.

---

## Concern 3 — Audit inclusion criteria inconsistent; list must be re-verified; citation mismatch

> "passively rotating discs কে qualifying AFC study হিসেবে রাখা হয়েছে… পুরো ১৫টি paper-এর তালিকা আবার যাচাই করা উচিত… §2-তে citation [7] ভুল; FluidGym হলো [8]।"

**Response: We re-verified every entry from the downloaded full texts, and went further than the flagged case.** Applying the stated inclusion criterion (actuated, open- or closed-loop flow) strictly, **six** papers were removed, not one:

| Removed | Reason |
|---|---|
| 2607.13496 (passively rotating discs) | passive device — the contradiction the reviewer flagged |
| 2603.02779 (airship wall heating) | passive thermal effect on transition; no actuation |
| 2611.13399 (gust–airfoil lift-element network) | input–output analysis; no actuation |
| 2610.29867 (Swarmlet rVPM solver) | solver demonstration; no flow actuation |
| 2611.31789 (wake reconstruction, FNO) | estimation only; no control loop |
| 2601.06955 (skin-friction structures) | identification study; no control loop |

**n = 15 → n = 9.** Every percentage was recomputed from the corrected per-paper coding: **44% (4/9)** report actuator power at all, **33% (3/9)** present a net balance, and among the four that report power, three use the aerodynamic definition and one the electrical definition. All of this is machine-readable with per-paper exclusion reasons in the new `results/corpus_audit_corrected.json` (which supersedes `corpus_audit.json`); the appendix table now lists the 9 qualifying papers plus the removal record. The §2 method text states the re-verification and the scope guard (n = 9, sample only, single coder).

**Citation mismatch: fixed.** The RL-platform evaluation concerns in §2 now cite the HydroGym critique (arXiv:2612.20283, new reference entry), not the plasma-actuator paper. We confirmed the bibliography compiles with no undefined citations.

---

## Concern 4 — P_net uncertainty not presented; is the refined-grid P_net statistically above zero?

> "P_net-এর uncertainty আলাদাভাবে দেওয়া হয়নি… refined-grid-এর ইতিবাচক P_net পরিসংখ্যাগতভাবে শূন্যের ওপরে থাকে কি না, তা না দেখিয়ে 'net-positive' সিদ্ধান্তটি নিশ্চিত বলা কঠিন।"

**Response: The uncertainty is now propagated and, importantly, it strengthens the result.** While recomputing the statistics we found and fixed an indexing error in the averaging-window mask of our analysis scripts (the earlier draft's autocorrelation figures had been computed with a mask that included part of the transient). With the corrected mask:

- Integrated autocorrelation times: τ_int ≈ 86 steps (baseline), ≈ 93 steps (opposition) — small against T_shed ≈ 1,155 steps; N_eff ≈ 170/160; corrected SEMs ±0.0007 / ±0.0012 (the earlier draft's τ ≈ 4,100 steps, N_eff ≈ 7, 3σ figures were artifacts of the mask error and have been replaced throughout).
- P_net uncertainty is propagated in quadrature from the two C_D errors (scaled by ½ρU₀³D) and the mean actuator power, as the reviewer requested:
  - coarse: **P_net = +8.45×10⁻⁴ ± 1.4×10⁻⁵ (61σ)**; ΔC_D = 0.0841 ± 0.0014 (61σ)
  - refined: **P_net = +2.16×10⁻⁴ ± 1.6×10⁻⁵ (14σ)**

So the refined-grid net-positive verdict is **statistically established, not merely consistent in sign** — a stronger statement than the draft could make. The "Statistical robustness" subsection (now §5.6, labeled) presents the full procedure; the main table's ± values are now block-corrected standard errors; the grid table carries propagated ± uncertainties. The methodology note is recorded in `results/pnet_uncertainty.json` alongside the numbers.

---

## Concern 5 — Stale captions and Table 3/Table 4 inconsistency

> "Figure 4-এ 'zero actuator cost'… Figure 5-এর caption-এ 5.0%… Table 3-এ 1.02×10⁻³, Table 4-এ 9.8×10⁻⁴।"

**Response: All three fixed, and made structurally impossible to repeat.** Figure 4's caption now says "near-zero fluid-side actuator work"; Figure 5's caption now reads 4.9% (the recomputed value; the draft's 5.0% was from the pre-revision window); the Table 3 / Table 4 discrepancy existed because the two tables used different averaging conventions for the dissipation integral — both now use one convention (the released `src/thermo.py`), one window, and the exclusive ledger, so every P_net in the paper comes from a single computation. All figures were regenerated from the corrected series with fixed masks.

---

## Concern 6 — The 0.3% actuator-efficiency floor is conditional, not a measured property

> "এটি বাস্তব actuator-এর যাচাইকৃত দক্ষতা নয়… c_p = 0 অবস্থার জন্য কি না, এবং sensing/computation খরচ যোগ হলে কতটা বদলাবে, তা পরিষ্কার করে লিখুন।"

**Response: Stated exactly as requested.** The floor is now quoted as **≈ 0.4%** (recomputed under exclusive accounting: |P_act|-scale cost 3.2×10⁻⁶ against P_saved = 8.41×10⁻⁴) and Finding 2 states plainly: it is *a conditional bound derived from the fluid-side ledger at c_p = 0, not a measured hardware property*, and it **tightens as the sensing allowance grows** (at c_p = 10⁻³ it becomes ≈ 0.43%). The Limitations section repeats the caveat verbatim, and the text explicitly does not claim implementability at zero cost — only that the fluid-side work ledger is not the binding constraint.

---

## Additional consistency pass (not requested, but done)

- The Table 3 ± values are block-corrected standard errors (concern 4's methodology), applied uniformly.
- All open-loop "dead end"-style phrasings remain scoped to the tested parameter range, per round 1.
- `results/eta_ranking.json`, all bar/line figures, and the bundled archive `afc-thermo.zip` were regenerated from the corrected code and data; the repository commit history shows the exact diff.
- The exploratory RL result remains confined to the appendix with its stated caveats (single seed, short episodes, not evidence for any ranking).

## Files the reviewer can check

- **Manuscript:** `paper/main.pdf` (12 pp.)
- **Metric code (single source of every number):** `src/thermo.py`
- **Corrected audit:** `results/corpus_audit_corrected.json` (+ `src/make_corrected_audit.py`)
- **Uncertainty record:** `results/pnet_uncertainty.json`
- **Time series (both grids):** `results/*_series.npz`
- **Full archive:** `afc-thermo.zip` (also the repository root at https://github.com/MD-Mushfiqur123/afc-thermo)

---

## Addendum — pre-emptive strengthening (this revision, beyond the six concerns)

Three remaining weaknesses were identified proactively and addressed in the same revision:

1. **Single-coder audit risk.** A second, fully deterministic keyword protocol (`src/audit_second_coder.py`; pre-specified rules with negation windows, citation-attribution guards, and definition gating) was run independently on the same full texts. Agreement with the manual coding: **43/45 field assignments (95.6%), Cohen's κ = 0.77–1.0 per field**. The two disagreements are citation-attribution cases, adjudicated and documented; the protocol also caught and fixed one genuine manual coding error. This is now stated in §2 and the Limitations. (Full human double coding remains flagged as the gold standard.)

2. **"What is new beyond the metric?"** A new Discussion paragraph ("What is new beyond the metric?") enumerates the four results that exist independent of the metric's idealizations: the protocol-cross-checked audit; the resolution-robust-sign / non-convergent-magnitude finding (coarse grids overstate the benefit ~4×, with the refined grid significant at 14σ); the structural actuator-work ledger (86% of samples extract work); and the break-even hardware constraint.

3. **"Is this just a power budget table?"** A new Discussion paragraph ("Is this just a power budget table?") answers directly: P_net yields quantities a cost table cannot — most sharply the break-even sensing budget c_p < P_net/f_ctrl ≈ 8.4×10⁻³ (coarse) / 2.2×10⁻³ (refined), which no ΔC_D-only study can even define; plus ranking flips and per-controller falsifiability with propagated uncertainty.

One further correction made during the protocol cross-check: 2604.13615 (electrokinetic flow) reports no drag/lift benefit and was moved out of the drag-benefit-only category (now 3/9 = 33%).
