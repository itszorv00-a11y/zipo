"""Run one LBM case with checkpoint/resume; writes results/<case>_series.npz + <case>_summary.json.

Usage: python3 run_case.py <case> [--steps N] [--resume]
"""
from __future__ import annotations
import argparse, json, os, sys, time
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lbm import LBM                      # noqa: E402
from control import make_controller      # noqa: E402

RESULTS = os.path.join(os.path.dirname(__file__), "..", "results")
CKPT = os.path.join(RESULTS, "ckpt_{case}.npz")


def run(case: str, total_steps: int, avg_last: int, resume: bool, amp: float = 1.0, max_sec: float = 500.0,
        nx: int = 400, ny: int = 240, cyl_x: float = 80.0, cyl_y: float = 120.0, D: float = 20.0):
    os.makedirs(RESULTS, exist_ok=True)
    sim = LBM(nx=nx, ny=ny, D=D, cyl_x=cyl_x, cyl_y=cyl_y)
    ctrl = make_controller(case, sim, amp=amp) if case.startswith("steady") else make_controller(case, sim)
    step = 0
    series = {k: [] for k in ("step", "cd", "cl", "p_act", "phi")}
    ck = CKPT.format(case=case)
    if resume and os.path.exists(ck):
        z = np.load(ck)
        step = sim.load(ck)
        if "ser_keys" in z.files:
            keys = list(z["ser_keys"])
            series = {k: list(z[f"ser_{k}"]) for k in keys}
        print(f"resumed at step {step} (series: {len(series['step'])} samples)")
    ck_every = 8000
    t0 = time.time()
    while step < total_steps:
        sim.step()
        step += 1
        if step % 10 == 0:
            fx, fy = sim.drag_lift()
            cd = 2.0 * fx / (sim.U0 ** 2 * sim.D)
            cl = 2.0 * fy / (sim.U0 ** 2 * sim.D)
            ctrl.update(step, cd, cl)
            series["step"].append(step)
            series["cd"].append(cd)
            series["cl"].append(cl)
            series["p_act"].append(sim.actuator_power())
        if step % 200 == 0:
            series["phi"].append(sim.dissipation())
        if step % ck_every == 0:
            sim.save(ck, step, extra={"ser_keys": np.array(list(series)),
                                      **{f"ser_{k}": np.array(v) for k, v in series.items()}})
            el = time.time() - t0
            cd_last = series["cd"][-1] if series["cd"] else float('nan')
            print(f"[{case}] step {step}/{total_steps}  cd~{cd_last:.3f}  ({el:.0f}s)", flush=True)
        if time.time() - t0 > max_sec:
            sim.save(ck, step, extra={"ser_keys": np.array(list(series)),
                                      **{f"ser_{k}": np.array(v) for k, v in series.items()}})
            np.savez(os.path.join(RESULTS, f"{case}_series.npz"),
                     **{k: np.array(v) for k, v in series.items()})
            print(f"[{case}] time-slice saved at step {step} (resume with --resume)")
            return
    # ---- final statistics over the last avg_last steps ----
    s = {k: np.array(v) for k, v in series.items()}
    tail = s["step"] >= (total_steps - avg_last)
    cd_m, cl_m = s["cd"][tail], s["cl"][tail]
    p_act_m = s["p_act"][tail]
    phi_steps = (np.arange(len(s["phi"])) + 1) * 200
    phi = s["phi"][phi_steps >= (total_steps - 2 * avg_last)]
    cd_mean = float(cd_m.mean()); cd_std = float(cd_m.std())
    cl_rms = float(np.sqrt((cl_m ** 2).mean()))
    # shedding frequency from lift zero-crossings (per step)
    zc = np.sum(np.diff(np.sign(cl_m)) != 0)
    period = (cl_m.size * 10) / max(zc / 2, 1)   # samples every 10 steps
    St = sim.D / period / sim.U0
    summary = {
        "case": case, "steps_total": total_steps, "avg_window_steps": avg_last,
        "cd_mean": cd_mean, "cd_std": cd_std, "cl_rms": cl_rms,
        "St": float(St), "p_act_mean": float(p_act_m.mean()),
        "phi_mean": float(phi.mean()), **ctrl.stats(),
    }
    sim.save(ck, step)
    np.savez(os.path.join(RESULTS, f"{case}_series.npz"), **s)
    with open(os.path.join(RESULTS, f"{case}_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    print(f"[{case}] DONE: Cd={cd_mean:.4f}+-{cd_std:.4f}  Cl_rms={cl_rms:.4f}  St={St:.4f}  "
          f"P_act={summary['p_act_mean']:.3e}  Phi={summary['phi_mean']:.5f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--steps", type=int, default=60000)
    ap.add_argument("--avg-last", type=int, default=20000)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--amp", type=float, default=1.0)
    ap.add_argument("--max-sec", type=float, default=500.0)
    ap.add_argument("--nx", type=int, default=400)
    ap.add_argument("--ny", type=int, default=240)
    ap.add_argument("--cyl-x", type=float, default=80.0)
    ap.add_argument("--cyl-y", type=float, default=120.0)
    ap.add_argument("--d", type=float, default=20.0)
    a = ap.parse_args()
    run(a.case, a.steps, a.avg_last, a.resume, a.amp, a.max_sec, a.nx, a.ny, a.cyl_x, a.cyl_y, a.d)
