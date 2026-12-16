# AFC-Thermo: The Thermodynamic Cost of Active Flow Control

**The Thermodynamic Cost of Active Flow Control: Entropy Production as a Diagnostic for Net Energy Benefit** — a complete research pipeline:
D2Q9 LBM solver + 4 controllers + the **P_net** (net thermodynamic power) metric + a corpus audit + a Colab RL pipeline.

**Code & data:** https://github.com/MD-Mushfiqur123/afc-thermo

## ⚡ Quick start (your PC, CPU)
```bash
pip install -r requirements.txt
python3 experiments/run_case.py baseline --steps 70000 --avg-last 30000 --resume
python3 experiments/run_case.py steady    --steps 70000 --avg-last 30000 --resume
python3 src/thermo.py          # P_net table + plots
python3 src/audit.py           # corpus audit (needs the paper texts)
```

## 📁 Structure
```
src/lbm.py        D2Q9 LBM solver (halfway BB, exact momentum-injection forcing, masked dissipation option)
src/control.py    steady / periodic / opposition controllers
src/thermo.py     P_net metric + ranking + plots (dissipation = diagnostic, never credited)
src/audit.py      power-accounting audit over the 100-paper corpus
src/rl.py         Gym-style RL environment (for PPO)
experiments/      run_case.py (checkpoint/resume), diag_drag.py (force diagnostics)
results/          time series, summaries, eta_ranking.json, plots
colab/            free Colab GPU: RL training + Drive checkpoints
paper/            main.tex / main.pdf / PAPER.md (current version), RESPONSE_TO_REVIEWERS.md
docs/             research plan, gap analysis (100-paper corpus), low-budget plan
```

## 🔬 Main results (2D, Re=100, 60k steps, coarse grid D=20 — see paper §5.7 for the refined grid)

| Controller | Cd | ΔCd | P_act | ΔΦ (diag.) | P_net (c=0) |
|---|---|---|---|---|---|
| baseline | 1.567 | — | — | — | — |
| steady (F0/4) | 1.567 | −0.03% | 3.3e-4 | +1.4e-5 | **−3.2e-4** |
| steady (F0) | 1.565 | −0.15% | 1.3e-3 | +6.3e-5 | **−1.3e-3** |
| periodic (St) | 1.564 | −0.17% | 6.7e-4 | +2.7e-5 | **−6.4e-4** |
| opposition | **1.483** | **+5.4%** | ≈0 (−3.6e-6) | **−1.7e-4** | **+8.45e-4 ± 1.4e-5** ✅ |

**The story (exclusive accounting):** ΔCd and P_net tell different stories.
- All three open-loop controllers change drag by ≤0.2% — "negligible" under ΔCd, yet each burns 24–68× more actuator power than any drag power it could conceivably save.
- **Opposition control is the only net-positive controller**: P_net = +8.45e-4 ± 1.4e-5 (coarse, 61σ) and +2.16e-4 ± 1.6e-5 (refined grid D=28, 14σ); Cl_rms drops 40%; mean actuator work ≈ 0 (86% of samples extract work; worst-case ledger stays positive).
- The dissipation change (−4.9% coarse, −1.1% refined) is a wake-state **diagnostic, never credited** — drag power and dissipation are coupled channels of the same kinetic-energy budget, so crediting both would risk double-counting.
- Break-even sensing budget: c_p ≈ 8.4×10⁻³ (coarse) / 2.2×10⁻³ (refined) — a hardware constraint ΔCd alone can never produce.

## ✅ Validation (solver-level, verified in this project)
- Poiseuille channel (same halfway-BB code path): profile within 0.2% of exact; wall shear, momentum exchange vs G·H/2 → ratio 1.0001 ✅
- Forcing: exact momentum injection (Σ c_k Δf_k = F, τ-independent) ✅
- Cylinder: Cd = 1.567±0.009, Cl_rms = 0.284, St = 0.180 against the **Schäfer–Turek confined-channel benchmark** (H/D ≈ 4: 1.33–1.40, 0.25–0.33, 0.165) — a benchmark-to-configuration comparison, not unconfined validation; the offsets come from the 8.3% blockage (D/H) + the inlet 4D upstream, documented; the 4.2%-blockage run `baseline_wide`: Cd = 1.447±0.019, St = 0.170 (~55% of the offset disappears). On the refined grid the baseline Cd moves further (1.580), consistent with the first-order bounce-back confound (paper §5.7).
- All comparisons share one geometry → offsets cancel in every Δ-quantity

## 📊 The full research story
`docs/` — gap analysis (from reading 100 papers), topic selection, the low-budget plan.

## 🚀 RL training on Colab
Open `colab/AFC_RL_Colab.ipynb` → GPU runtime → run the cells in order.
Checkpoints go to Drive; if the session dies, re-run and it resumes.

## Reproduce
Every case checkpoints and survives shell timeouts; with `--resume` it continues where it left off.
