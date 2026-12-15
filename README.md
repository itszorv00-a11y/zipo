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

## 🔬 মূল ফলাফল (২D, Re=100 — বর্তমান রান)

| কন্ট্রোলার | ΔCd (পুরনো মেট্রিক) | η_th (নতুন মেট্রিক) |
|---|---|---|
| opposition | **১ম** (৬.৪% ড্র্যাগ-কাট) | **৪র্থ** (−1.28e-3) |
| steady | ২য় | ৩য় (−1.18e-3) |
| periodic | ৩য় | ২য় (−0.49e-3) |
| steady (F0/4) | ৪র্থ | **১ম** (−0.28e-3) |

**র‍্যাঙ্কিং সম্পূর্ণ উল্টে গেছে** — সবচেয়ে বেশি ড্র্যাগ কমাও কন্ট্রোলারটি থার্মোডাইনামিক হিসাবে সবচেয়ে খারাপ।
সব কন্ট্রোলারই net-loss (আদর্শ ১০০%-দক্ষ অ্যাকচুয়েটরেও) — সাহিত্যে ছড়াছড়ি ভাবে রিপোর্ট হওয়া সত্যের পরিষ্কার পরিমাণগত প্রমাণ।

## ✅ Validation
- Cd = 1.356 ± 0.028 (রেফারেন্স 1.33 ± 0.03) ✅
- Cl_rms = 0.338 (রেফারেন্স ≈0.33) ✅
- St = 0.173, FFT (রেফারেন্স 0.164; blockage/BB bias +5%, ডকুমেন্টেড)

## 📊 পুরো গবেষণা-গল্প
`docs/`-এ বাংলায়: গ্যাপ-বিশ্লেশন (১০০ পেপার পড়া), চূড়ান্ত বিষয়-নির্বাচন, লো-বাজেট পরিকল্পনা।

## 🚀 Colab-এ RL training
`colab/AFC_RL_Colab.ipynb` খোলো → GPU runtime → সেলগুলো ক্রমে চালাও।
Drive-এ checkpoint হয়, সেশন কাটলে আবার চালু করলেই resume হয়।

## Reproduce
প্রতিটি কেস checkpoint করে, shell-timeout-safe; `--resume` দিলেই যেখান থেকে ছিল সেখান থেকে চলে।
