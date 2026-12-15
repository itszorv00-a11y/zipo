"""Generate the full publication-quality figure suite for the AFC-thermo paper.

Reads results/*_series.npz, results/ckpt_*.npz, results/*_summary.json,
results/eta_ranking.json, results/corpus_audit.json and writes ~300 dpi PNG
figures into results/.

Usage: python3 experiments/make_figures.py [--out results]
"""
import argparse
import glob
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9,
    "axes.labelsize": 10,
    "axes.titlesize": 10,
    "legend.fontsize": 8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "axes.linewidth": 0.8,
    "lines.linewidth": 1.2,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

CASES = ["baseline", "steady_lo", "steady", "periodic", "opposition"]
LABELS = {
    "baseline": "Baseline",
    "steady_lo": "Steady (low)",
    "steady": "Steady (high)",
    "periodic": "Periodic",
    "opposition": "Opposition",
}
COLORS = {
    "baseline": "#404040",
    "steady_lo": "#0072B2",
    "steady": "#56B4E9",
    "periodic": "#E69F00",
    "opposition": "#D55E00",
}
U0, D = 0.1, 20.0
SAMPLE_EVERY = 10


def load_series(res, case):
    d = np.load(os.path.join(res, f"{case}_series.npz"))
    return {k: d[k] for k in d.files}


def t_lattice(step):
    return step * SAMPLE_EVERY * D / U0


# ---------------------------------------------------------------- Fig: Cd series
def fig_cd_series(res):
    fig, ax = plt.subplots(figsize=(6.6, 2.6))
    for c in CASES:
        s = load_series(res, c)
        m = s["step"] * SAMPLE_EVERY >= 30000
        t = t_lattice(s["step"])
        ax.plot(t, s["cd"], color=COLORS[c], lw=0.5, alpha=0.35)
        roll = np.convolve(s["cd"], np.ones(200) / 200, mode="same")
        ax.plot(t, roll, color=COLORS[c], lw=1.4, label=LABELS[c])
    ax.set_xlabel(r"$t\,U_0/D$ (convective time)")
    ax.set_ylabel(r"$C_D$")
    ax.set_xlim(t_lattice(np.array([30000]))[0], None)
    ax.legend(ncol=5, frameon=False, loc="upper right")
    fig.savefig(os.path.join(res, "cd_series.png"))
    plt.close(fig)


# ---------------------------------------------------------------- Fig: Cl series
def fig_cl_series(res):
    fig, ax = plt.subplots(figsize=(6.6, 2.6))
    for c in CASES:
        s = load_series(res, c)
        t = t_lattice(s["step"])
        m = s["step"] * SAMPLE_EVERY >= 30000
        ax.plot(t[m], s["cl"][m], color=COLORS[c], lw=0.5, alpha=0.8,
                label=f"{LABELS[c]} ($C_L^{{rms}}$={np.sqrt(np.mean(s['cl'][m]**2)):.3f})")
    ax.set_xlabel(r"$t\,U_0/D$ (convective time)")
    ax.set_ylabel(r"$C_L$")
    ax.legend(frameon=False, loc="upper right", ncol=1)
    fig.savefig(os.path.join(res, "cl_series.png"))
    plt.close(fig)


# ---------------------------------------------------------------- Fig: PSD
def fig_cl_psd(res):
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    for c in CASES:
        s = load_series(res, c)
        m = s["step"] * SAMPLE_EVERY >= 30000
        cl = s["cl"][m] - s["cl"][m].mean()
        n = len(cl)
        f = np.fft.rfftfreq(n, d=SAMPLE_EVERY)
        p = np.abs(np.fft.rfft(cl * np.hanning(n))) ** 2
        st = f * D / U0
        ax.semilogy(st, p / p.max(), color=COLORS[c], label=LABELS[c])
    ax.set_xlabel(r"Strouhal number $St = fD/U_0$")
    ax.set_ylabel(r"Normalized PSD of $C_L$")
    ax.set_xlim(0, 0.45)
    ax.axvline(0.1799, color="#404040", ls=":", lw=0.8)
    ax.text(0.184, 0.5, r"$St_0=0.180$", fontsize=7, color="#404040")
    ax.legend(frameon=False)
    fig.savefig(os.path.join(res, "cl_psd.png"))
    plt.close(fig)


# ---------------------------------------------------------------- Fig: vorticity
def vorticity(ckpt_path):
    d = np.load(ckpt_path)
    f = d["f"].astype(np.float64)
    w = np.array([0.0, 1.0, 0.0, -1.0, 0.0, 1.0, -1.0, -1.0, 1.0])
    vdir = np.array([0.0, 0.0, 1.0, 0.0, -1.0, 1.0, 1.0, -1.0, -1.0])
    u = np.tensordot(w, f, axes=(0, 0))
    v = np.tensordot(vdir, f, axes=(0, 0))
    om = np.gradient(v, axis=0) - np.gradient(u, axis=1)
    return om.T


def fig_vorticity(res):
    fig, axes = plt.subplots(2, 1, figsize=(6.6, 4.6), sharex=True, sharey=True)
    norm = TwoSlopeNorm(vmin=-0.02, vcenter=0.0, vmax=0.02)
    for ax, case in zip(axes, ["baseline", "opposition"]):
        om = vorticity(os.path.join(res, f"ckpt_{case}.npz"))
        im = ax.imshow(om, origin="lower", cmap="RdBu_r", norm=norm,
                       extent=[0, om.shape[1], 0, om.shape[0]], interpolation="bilinear")
        cyl = plt.Circle((80.0, 120.0), 10.0, color="k", zorder=5)
        ax.add_patch(cyl)
        ax.set_title(f"{LABELS[case]}" + (r"  ($C_L^{rms}$ $-40\%$, $\Phi$ $-4.0\%$)"
                                          if case == "opposition" else "  (uncontrolled)"),
                     fontsize=9, loc="left")
    axes[0].set_ylabel(r"$y$ (lattice)")
    axes[1].set_ylabel(r"$y$ (lattice)")
    axes[1].set_xlabel(r"$x$ (lattice)")
    cb = fig.colorbar(im, ax=axes, shrink=0.85, pad=0.02)
    cb.set_label(r"$\omega_z$ (lattice units)")
    fig.savefig(os.path.join(res, "vorticity_snapshots.png"))
    plt.close(fig)


# ---------------------------------------------------------------- Fig: eta vs sensing
def fig_eta_vs_sensing(res):
    rank = json.load(open(os.path.join(res, "eta_ranking.json")))
    rows = [r for r in rank["rows"] if r["case"] in CASES[1:]]
    cps = np.logspace(-6, -1, 200)
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    for r in rows:
        c = COLORS[r["case"]]
        eta = r["P_saved"] - r["P_act"] - r["dPhi"] - cps
        ax.semilogx(cps, eta, color=c, label=LABELS[r["case"]])
        be = max(r["P_saved"] - r["P_act"] - r["dPhi"], 0.0)
        if be > 0:
            ax.axvline(be, color=c, ls=":", lw=0.7)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xlabel(r"Sensing/computation allowance $c_p$ (lattice power / control bandwidth)")
    ax.set_ylabel(r"$\eta_{\mathrm{th}}(c_p)$")
    ax.set_ylim(-2.2e-3, 1.4e-3)
    ax.legend(frameon=False, loc="lower left")
    fig.savefig(os.path.join(res, "eta_vs_sensing.png"))
    plt.close(fig)


# ---------------------------------------------------------------- Fig: scatter
def fig_scatter(res):
    rank = json.load(open(os.path.join(res, "eta_ranking.json")))
    rows = [r for r in rank["rows"] if r["case"] in CASES[1:]]
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    for r in rows:
        c = COLORS[r["case"]]
        dr = -100.0 * r["dCd"] / rank["cd_base"]
        ax.scatter(dr, r["P_act"] / (rank["cd_base"] * rank["U0"] ** 3), s=60,
                   color=c, edgecolor="k", lw=0.5, zorder=5)
        ax.annotate(LABELS[r["case"]], (dr, r["P_act"] / (rank["cd_base"] * rank["U0"] ** 3)),
                    textcoords="offset points", xytext=(6, 4), fontsize=8)
    ax.axvline(0, color="k", lw=0.8)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xlabel(r"Drag reduction $\Delta C_D$ (%)")
    ax.set_ylabel(r"Actuator power $P_{\mathrm{act}}/P_{\mathrm{drag}}$")
    fig.savefig(os.path.join(res, "drag_power_scatter.png"))
    plt.close(fig)


# ---------------------------------------------------------------- Fig: audit bars
def fig_audit(res):
    a = json.load(open(os.path.join(res, "corpus_audit.json")))
    n = a["afc_papers"]
    cats = [
        ("Reports actuator\npower at all", a["afc_report_any_power"]),
        ("Reports a net\npower balance", a["afc_report_net_balance"]),
        ("Uses aerodynamic\npower definition", a["afc_aero_definition"]),
        ("Uses electrical\npower definition", a["afc_elec_definition"]),
    ]
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    xs = np.arange(len(cats))
    vals = [c[1] / n * 100 for c in cats]
    bars = ax.bar(xs, vals, color=["#0072B2", "#D55E00", "#56B4E9", "#E69F00"],
                  edgecolor="k", lw=0.5)
    for x, v, cnt in zip(xs, vals, [c[1] for c in cats]):
        ax.text(x, v + 2, f"{v:.0f}% ({cnt}/{n})", ha="center", fontsize=8)
    ax.set_xticks(xs)
    ax.set_xticklabels([c[0] for c in cats], fontsize=8)
    ax.set_ylabel(f"Share of {n} qualifying AFC papers (%)")
    ax.set_ylim(0, 110)
    fig.savefig(os.path.join(res, "audit_bars.png"))
    plt.close(fig)


# ---------------------------------------------------------------- Fig: validation
def fig_validation(res):
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    for c, lab in [("baseline", "Baseline (4.2% blockage)"),
                   ("baseline_wide", "Wide domain (2.1% blockage)")]:
        s = load_series(res, c)
        t = t_lattice(s["step"])
        m = s["step"] * SAMPLE_EVERY >= 20000
        roll = np.convolve(s["cd"], np.ones(200) / 200, mode="same")
        ax.plot(t[m], roll[m], color=COLORS["baseline"] if c == "baseline" else "#009E73",
                label=lab)
        tail = s["cd"][s["step"] * SAMPLE_EVERY >= 30000]
        ax.axhline(tail.mean(), ls=":", lw=0.8,
                   color=COLORS["baseline"] if c == "baseline" else "#009E73")
        ax.text(t[-1] * 0.99, tail.mean() + 0.004, f"{tail.mean():.3f}±{tail.std():.3f}",
                fontsize=7, ha="right",
                color=COLORS["baseline"] if c == "baseline" else "#009E73")
    ax.set_xlabel(r"$t\,U_0/D$ (convective time)")
    ax.set_ylabel(r"$C_D$ (running mean)")
    ax.legend(frameon=False, loc="lower right")
    fig.savefig(os.path.join(res, "cd_validation.png"))
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    res = args.out
    fig_cd_series(res)
    fig_cl_series(res)
    fig_cl_psd(res)
    fig_vorticity(res)
    fig_eta_vs_sensing(res)
    fig_scatter(res)
    fig_audit(res)
    fig_validation(res)
    made = sorted(p for p in glob.glob(os.path.join(res, "*.png")))
    print("figures written:")
    for p in made:
        print("  ", p)


if __name__ == "__main__":
    main()
