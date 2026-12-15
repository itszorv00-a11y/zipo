# AFC-Thermo: অ্যাকটিভ ফ্লো কন্ট্রোলের থার্মোডাইনামিক মূল্য

**The Thermodynamic Cost of Active Flow Control** — একটি সম্পূর্ণ গবেষণা পাইপলাইন:
LBM সলভার + ৪টি কন্ট্রোলার + η_th মেট্রিক + কর্পাস-অডিট + Colab RL পাইপলাইন।

## ⚡ Quick start (তোমার PC-তে, CPU)
```bash
pip install -r requirements.txt
python3 experiments/run_case.py baseline --steps 70000 --avg-last 30000 --resume
python3 experiments/run_case.py steady    --steps 70000 --avg-last 30000 --resume
python3 src/thermo.py          # η_th টেবিল + প্লট
python3 src/audit.py           # কর্পাস অডিট (পেপার txt লাগলে)
```

## 📁 Structure
```
src/lbm.py        D2Q9 LBM solver (halfway BB, Guo forcing, checkpoints)
src/control.py    steady / periodic / opposition controllers
src/thermo.py     η_th মেট্রিক + ranking + plots
src/audit.py      ১০০-পেপার কর্পাসে power-accounting audit
src/rl.py         Gym-style RL environment (PPO-র জন্য)
experiments/      run_case.py (checkpoint/resume সহ)
results/          time series, summaries, eta_ranking.json, plots
colab/            ফ্রি Colab GPU-তে RL training + Drive checkpoint
paper/draft.md    পেপার ড্রাফট
docs/             গবেষণা পরিকল্পনা (বাংলা), gap analysis
```

## 🔬 মূল ফলাফল (২D, Re=100, 60k স্টেপ — validated solver)

| কন্ট্রোলার | Cd | ΔCd | P_act | TṠ_extra | η_th (c=0) |
|---|---|---|---|---|---|
| baseline | 1.567 | — | — | — | — |
| steady (F0/4) | 1.567 | −0.03% | 3.3e-4 | +1.4e-5 | **−3.4e-4** |
| steady (F0) | 1.565 | −0.15% | 1.3e-3 | +6.3e-5 | **−1.4e-3** |
| periodic (St) | 1.564 | −0.17% | 6.7e-4 | +2.7e-5 | **−6.7e-4** |
| opposition | **1.483** | **+5.4%** | ≈0 | **−1.7e-4** | **+1.0e-3** ✅ |

**গল্পটা:** ΔCd আর η_th আলাদা গল্প বলে।
- তিনটা open-loop কন্ট্রোলারই drag বাড়ায় (≤0.2%) — ΔCd-তে "নগণ্য", কিন্তু η_th-তে প্রত্যেকে যা বাঁচাতে পারত তার ২৪–৬৮× পাওয়ার নষ্ট করে।
- **Opposition control একমাত্র নেট-পজিটিভ**: ৫.৪% ড্র্যাগ-কাট + wake dissipation ৫% কমে + অ্যাকচুয়েটরের গড় কাজ ≈ ০ (blow/suck পাল্টায়); Cl_rms ৪০% কমে।
- Sensing-বাজেট break-even: c_p ≈ 10⁻² — ΔCd দিয়ে এই সংখ্যা পাওয়া অসম্ভব।

## ✅ Validation (solver-লেভেল, এই সেশনে যাচাইকৃত)
- Poiseuille channel (একই halfway-BB কোডপাথ): প্রোফাইল exact-এর ০.২%-এর মধ্যে, wall shear ME বনাম G·H/2 → ratio 1.0001 ✅
- Forcing: exact momentum injection (Σ c_k Δf_k = F, τ-independent) ✅
- Cylinder: Cd = 1.567±0.009, Cl_rms = 0.284, St = 0.180 (unconfined 2D ref: 1.33–1.40, 0.25–0.33, 0.165) — পার্থক্য blockage (D/H=8.3%) + inlet 4D দূরত্বের জন্য, ডকুমেন্টেড; ৪.২% blockage রান `baseline_wide`: Cd=1.447±0.019, St=0.170 (offset-এর ~৫৫% চলে যায়)
- সব তুলনা একই geometry-তে → offset গুলো Δ-তে cancel হয়

## 📊 পুরো গবেষণা-গল্প
`docs/`-এ বাংলায়: গ্যাপ-বিশ্লেশন (১০০ পেপার পড়া), চূড়ান্ত বিষয়-নির্বাচন, লো-বাজেট পরিকল্পনা।

## 🚀 Colab-এ RL training
`colab/AFC_RL_Colab.ipynb` খোলো → GPU runtime → সেলগুলো ক্রমে চালাও।
Drive-এ checkpoint হয়, সেশন কাটলে আবার চালু করলেই resume হয়।

## Reproduce
প্রতিটি কেস checkpoint করে, shell-timeout-safe; `--resume` দিলেই যেখান থেকে ছিল সেখান থেকে চলে।
