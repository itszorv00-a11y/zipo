"""Independent drag diagnostics from a saved checkpoint.

1. momentum-exchange (the solver's drag_lift, post-streaming populations)
2. surface stress integral (pressure + viscous traction on the stair-step wall)
3. wake momentum deficit at downstream stations
All in lattice units; Cd = 2*F/(U0^2*D).
"""
import os, sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lbm import LBM, CX, CY          # noqa: E402

RES = os.path.join(os.path.dirname(__file__), "..", "results")

def diagnostics(sim):
    f = sim.f
    rho = f.sum(axis=0)
    ux, uy = sim.fields()[1], sim.fields()[2]
    D, U0 = sim.D, sim.U0
    q = 0.5 * U0 ** 2 * D                     # normalisation

    # ---- 1. momentum exchange ----
    fx_me, fy_me = sim.drag_lift()

    # ---- 2. surface stress integral over fluid-solid links ----
    fx_s = fy_s = 0.0
    for k in range(1, 9):
        # fluid cells adjacent to a solid neighbour in direction k
        m = sim.fluid & np.roll(sim.solid, (CX[k], CY[k]), (0, 1))
        if not m.any():
            continue
        p = rho / 3.0
        # gradients for viscous stress (central np.gradient)
        uxx, uxy = np.gradient(ux, axis=0), np.gradient(ux, axis=1)
        uyx, uyy = np.gradient(uy, axis=0), np.gradient(uy, axis=1)
        mu = sim.nu / 3.0
        # traction exerted by fluid on wall, normal c_k (unit) per link (area 1)
        # pressure part: p * n_x ; viscous: (sigma . n)_x with n = c_k
        nx_, ny_ = CX[k], CY[k]
        sxx = 2 * mu * uxx
        sxy = mu * (uxy + uyx)
        syy = 2 * mu * uyy
        tx = p * nx_ + sxx * nx_ + sxy * ny_
        ty = p * ny_ + sxy * nx_ + syy * ny_
        fx_s += float(tx[m].sum())
        fy_s += float(ty[m].sum())

    # ---- 3. wake momentum deficit ----
    deficits = {}
    for xd in (2, 3, 5, 8):
        x = int(round(sim.cyl_x + xd * D))
        if x >= sim.nx - 2:
            continue
        col_u = ux[x, :]
        integ = float(np.sum(col_u * (U0 - col_u)))
        deficits[f"x={xd}D"] = integ / q

    return {
        "cd_momentum_exchange": 2 * fx_me / (U0 ** 2 * D),
        "cd_surface_stress": 2 * fx_s / (U0 ** 2 * D),
        "cd_wake_deficit": deficits,
        "cl_momentum_exchange": 2 * fy_me / (U0 ** 2 * D),
        "cl_surface_stress": 2 * fy_s / (U0 ** 2 * D),
    }

if __name__ == "__main__":
    case = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    nx = int(sys.argv[2]) if len(sys.argv) > 2 else 400
    ny = int(sys.argv[3]) if len(sys.argv) > 3 else 240
    cyl_y = float(sys.argv[4]) if len(sys.argv) > 4 else 120.0
    sim = LBM(nx=nx, ny=ny, cyl_y=cyl_y)
    step = sim.load(os.path.join(RES, f"ckpt_{case}.npz"))
    out = diagnostics(sim)
    print(f"[{case}] @step {step}")
    for k, v in out.items():
        print(f"  {k}: {v}")
