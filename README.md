# AFC-Thermo: The Thermodynamic Cost of Active Flow Control

**The Thermodynamic Cost of Active Flow Control: Entropy Production as a Unified Metric for Net Energy Benefit** — a complete research pipeline:
D2Q9 LBM solver + 4 controllers + the η_th metric + a corpus audit + a Colab RL pipeline.

## ⚡ Quick start (your PC, CPU)
```bash
pip install -r requirements.txt
python3 experiments/run_case.py baseline --steps 70000 --avg-last 30000 --resume
python3 experiments/run_case.py steady    --steps 70000 --avg-last 30000 --resume
python3 src/thermo.py          # η_th table + plots
python3 src/audit.py           # corpus audit (needs the paper texts)
```

## 📁 Structure
```
src/lbm.py        D2Q9 LBM solver (halfway BB, exact momentum-injection forcing, checkpoints)
src/control.py    steady / periodic / opposition controllers
src/thermo.py     η_th metric + ranking + plots
src/audit.py      power-accounting audit over the 100-paper corpus
src/rl.py         Gym-style RL environment (for PPO)
experiments/      run_case.py (checkpoint/resume), diag_drag.py (force diagnostics)
results/          time series, summaries, eta_ranking.json, plots
colab/            free Colab GPU: RL training + Drive checkpoints
paper/draft.md    paper draft (v0.4)
docs/             research plan, gap analysis (100-paper corpus), low-budget plan
```

## 🔬 Main results (2D, Re=100, 60k steps — validated solver)

| Controller | Cd | ΔCd | P_act | TṠ_extra | η_th (c=0) |
|---|---|---|---|---|---|
| baseline | 1.567 | — | — | — | — |
| steady (F0/4) | 1.567 | −0.03% | 3.3e-4 | +1.4e-5 | **−3.4e-4** |
| steady (F0) | 1.565 | −0.15% | 1.3e-3 | +6.3e-5 | **−1.4e-3** |
| periodic (St) | 1.564 | −0.17% | 6.7e-4 | +2.7e-5 | **−6.7e-4** |
| opposition | **1.483** | **+5.4%** | ≈0 | **−1.7e-4** | **+1.0e-3** ✅ |

**The story:** ΔCd and η_th tell different stories.
- All three open-loop controllers increase drag (≤0.2%) — "negligible" under ΔCd, yet each burns 24–68× more power than any drag power it could conceivably save.
- **Opposition control is the only net-positive controller**: 5.4% drag cut + wake dissipation down 5% + mean actuator work ≈ 0 (blow/suck alternates); Cl_rms drops 40%.
- Break-even sensing budget: c_p ≈ 10⁻² — a number ΔCd alone can never produce.

## ✅ Validation (solver-level, verified in this project)
- Poiseuille channel (same halfway-BB code path): profile within 0.2% of exact; wall shear, momentum exchange vs G·H/2 → ratio 1.0001 ✅
- Forcing: exact momentum injection (Σ c_k Δf_k = F, τ-independent) ✅
- Cylinder: Cd = 1.567±0.009, Cl_rms = 0.284, St = 0.180 (unconfined 2D refs: 1.33–1.40, 0.25–0.33, 0.165) — the offsets come from the 8.3% blockage (D/H) + the inlet 4D upstream, documented; the 4.2%-blockage run `baseline_wide`: Cd = 1.447±0.019, St = 0.170 (~55% of the offset disappears)
- All comparisons share one geometry → offsets cancel in every Δ-quantity

## 📊 The full research story
`docs/` — gap analysis (from reading 100 papers), topic selection, the low-budget plan.

## 🚀 RL training on Colab
Open `colab/AFC_RL_Colab.ipynb` → GPU runtime → run the cells in order.
Checkpoints go to Drive; if the session dies, re-run and it resumes.

## Reproduce
Every case checkpoints and survives shell timeouts; with `--resume` it continues where it left off.
