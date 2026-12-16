"""Thermodynamic accounting: eta_th per controller + ranking + plots.

Lattice units (rho=1, U0, D known). All powers are per unit span.

  P_saved = dCd * 0.5 * U0^3 * D                 (drag-power saved)
  P_act   = <int F.u dV>                          (actuator work rate)
  dPhi    = Phi_ctrl - Phi_base                   (extra viscous dissipation = T*Sdot_extra)
  P_sense = c_p * f_ctrl                          (sensing+compute proxy, swept)
  P_net   = P_saved - P_act - P_sense             (exclusive accounting: dPhi is a
                                                   diagnostic, never credited)
"""
from __future__ import annotations
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = os.path.join(os.path.dirname(__file__), "..", "results")
U0, D = 0.1, 20.0
PHI_BASE = None


def load(case):
    z = np.load(os.path.join(R, f"{case}_series.npz"))
    return {k: z[k] for k in z.files}


def case_stats(case, avg_last=30000):
    s = load(case)
    tail = s["step"] >= (s["step"].max() - avg_last)
    cd = float(s["cd"][tail].mean())
    cl_rms = float(np.sqrt((s["cl"][tail] ** 2).mean()))
    p_act = float(s["p_act"][tail].mean())
    phi_steps = (np.arange(len(s["phi"])) + 1) * 200
    ptail = phi_steps >= (s["step"].max() - avg_last)
    phi = float(np.array(s["phi"])[ptail].mean())
    return {"case": case, "cd": cd, "cl_rms": cl_rms, "p_act": p_act, "phi": phi,
            "steps": int(s["step"].max())}


def main():
    global PHI_BASE
    cases = ["baseline", "steady_lo", "steady", "periodic", "opposition"]
    stats = {c: case_stats(c) for c in cases}
    PHI_BASE = stats["baseline"]["phi"]
    CD_BASE = stats["baseline"]["cd"]

    # sensing/compute proxy sweep (per unit span, lattice units)
    rows = []
    for c in cases:
        st = stats[c]
        dCd = st["cd"] - CD_BASE
        p_saved = max(-dCd, 0.0) * 0.5 * U0 ** 3 * D
        dphi = st["phi"] - PHI_BASE
        row = {"case": c, "cd": st["cd"], "cl_rms": st["cl_rms"], "dCd": dCd,
               "P_saved": p_saved, "P_act": st["p_act"], "dPhi": dphi}
        for c_p, tag in ((0.0, "0"), (1e-3, "mid"), (1e-2, "high")):
            row[f"eta_c{tag}"] = p_saved - st["p_act"] - c_p * 0.1
        rows.append(row)
    with open(os.path.join(R, "eta_ranking.json"), "w") as fh:
        json.dump({"U0": U0, "D": D, "phi_base": PHI_BASE, "cd_base": CD_BASE,
                   "rows": rows}, fh, indent=1)

    # ---- console table ----
    hdr = f"{'case':<12}{'Cd':>8}{'dCd':>9}{'P_saved':>11}{'P_act':>11}{'dPhi':>11}{'eta(c=0)':>11}{'eta(c=1e-2)':>12}"
    print(hdr)
    for r in rows:
        print(f"{r['case']:<12}{r['cd']:>8.4f}{r['dCd']:>+9.4f}{r['P_saved']:>11.3e}"
              f"{r['P_act']:>11.3e}{r['dPhi']:>11.3e}{r['eta_c0']:>11.3e}{r['eta_chigh']:>12.3e}")

    # ---- plots ----
    ctrl = [r for r in rows if r["case"] != "baseline"]
    names = [r["case"] for r in ctrl]
    x = np.arange(len(ctrl))

    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar(x - 0.2, [r["P_saved"] for r in ctrl], 0.4, label="P_saved")
    ax.bar(x + 0.2, [-(r["P_act"] + r["dPhi"]) for r in ctrl], 0.4, label="-P_act")
    ax.bar(x, [r["eta_c0"] for r in ctrl], 0.4, alpha=0.35, label="P_net (c_p=0)")
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(x); ax.set_xticklabels(names)
    ax.set_ylabel("power per span (lattice units)")
    ax.set_title("Thermodynamic budget of each controller")
    ax.legend(); fig.tight_layout()
    fig.savefig(os.path.join(R, "eta_budget.png"), dpi=150)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    old_rank = np.argsort([r["dCd"] for r in ctrl])[::-1]
    new_rank = np.argsort([r["eta_c0"] for r in ctrl])[::-1]
    for rank_pos, idx in enumerate(old_rank):
        ax.scatter(0, rank_pos, s=300, color="tab:blue")
        ax.text(0, rank_pos, names[idx], ha="center", va="center", color="w", fontsize=9)
    for rank_pos, idx in enumerate(new_rank):
        ax.scatter(1, rank_pos, s=300, color="tab:red")
        ax.text(1, rank_pos, names[idx], ha="center", va="center", color="w", fontsize=9)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["old metric (dCd)", "P_net"])
    ax.set_yticks([])
    ax.set_title("Ranking flip: old metric vs net-power metric")
    for idx in range(len(ctrl)):
        ax.annotate("", xy=(1, list(new_rank).index(idx)), xytext=(0, list(old_rank).index(idx)),
                    arrowprops=dict(arrowstyle="->", alpha=0.5))
    fig.tight_layout(); fig.savefig(os.path.join(R, "ranking_flip.png"), dpi=150)

    # Cd time series
    fig, ax = plt.subplots(figsize=(8, 4))
    for c in cases:
        s = load(c)
        ax.plot(s["step"] * 1.0, s["cd"], lw=0.7, label=c, alpha=0.8)
    ax.set_xlabel("step"); ax.set_ylabel("Cd"); ax.set_xlim(30000, 70000)
    ax.legend(); fig.tight_layout()
    fig.savefig(os.path.join(R, "cd_series.png"), dpi=150)
    print("plots saved: eta_budget.png, ranking_flip.png, cd_series.png")


if __name__ == "__main__":
    main()
