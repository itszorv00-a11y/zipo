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

## 🔬 মূল ফলাফল (২D, Re=100, 60k স্টেপ — চূড়ান্ত রান)

| কন্ট্রোলার | Cd | ΔCd | P_act | TṠ_extra | η_th (c=0) |
|---|---|---|---|---|---|
| baseline | 2.109 | — | — | — | — |
| steady (F0/4) | 2.111 | −0.24% | 3.3e-4 | +3.9e-5 | **−3.7e-4** |
| steady (F0) | 2.115 | −0.62% | 1.4e-3 | +1.7e-4 | **−1.6e-3** |
| periodic (St) | 2.090 | +0.89% | 6.8e-4 | +4.5e-5 | **−5.4e-4** |
| opposition | **1.736** | **+17.7%** | 3.5e-5 | **−5.6e-4** | **+4.2e-3** ✅ |

**গল্পটা:** ΔCd আর η_th আলাদা গল্প বলে।
- Steady blowing ΔCd-তে "প্রায় নিরীহ" কিন্তু η_th-তে কড়াভাবে অপচয় (যেকোনো amplitude-এ নেট-নেগেটিভ)।
- Periodic forcing সামান্য ড্র্যাগ বাঁচায় কিন্তু যা বাঁচায় তার ৩.৬× অ্যাকচুয়েটর পাওয়ার খরচ করে (NPSR = −1.9)।
- **Opposition control একমাত্র নেট-পজিটিভ** — ১৭.৭% ড্র্যাগ-কাটের সাথে wake dissipation-ও ১৩.৮% কমে (TṠ_extra < 0 = অতিরিক্ত পাওয়ার ফেরত), অ্যাকচুয়েটর খরচ ড্র্যাগ-সেভিং-এর মাত্র ~১%; Cl_rms ৮১% কমে।

## ✅ Validation
- St = 0.1766 (রেফারেন্স 0.164–0.17, Re=100) ✅
- Cd = 2.109, Cl_rms = 1.08 — unconfined রেফারেন্স (1.33, ≈0.33) থেকে বেশি: ৮.৩% blockage (D/H) + Dirichlet far-field wall-এর প্রভাব; ৪.২% blockage-এ কনফার্মেশন রান (`baseline_wide`) ট্রেন্ড মাপছে → `results/baseline_wide_summary.json`
- র‍্যাঙ্কিং-দাবি সব ক্ষেত্রে *একই geometry*-র পার্থক্য নিয়ে — blockage offset cancel হয়।

## 📊 পুরো গবেষণা-গল্প
`docs/`-এ বাংলায়: গ্যাপ-বিশ্লেশন (১০০ পেপার পড়া), চূড়ান্ত বিষয়-নির্বাচন, লো-বাজেট পরিকল্পনা।

## 🚀 Colab-এ RL training
`colab/AFC_RL_Colab.ipynb` খোলো → GPU runtime → সেলগুলো ক্রমে চালাও।
Drive-এ checkpoint হয়, সেশন কাটলে আবার চালু করলেই resume হয়।

## Reproduce
প্রতিটি কেস checkpoint করে, shell-timeout-safe; `--resume` দিলেই যেখান থেকে ছিল সেখান থেকে চলে।
