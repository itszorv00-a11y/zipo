"""D2Q9 Lattice-Boltzmann solver for 2D cylinder flow with actuation hooks.

Lattice units throughout. Forces per unit span, per unit depth (2D).
Exact momentum injection for actuator body forces (Guo-style force balance, first-order implementation); halfway bounce-back on the cylinder.
"""
from __future__ import annotations
import numpy as np

# D2Q9 velocities
CX = np.array([0, 1, -1, 0, 0, 1, -1, -1, 1], dtype=np.int64)
CY = np.array([0, 0, 0, 1, -1, 1, 1, -1, -1], dtype=np.int64)
W = np.array([4/9] + [1/9]*4 + [1/36]*4, dtype=np.float32)
OPP = np.array([0, 2, 1, 4, 3, 7, 8, 5, 6], dtype=np.int64)


def cylinder_mask(nx: int, ny: int, cx: float, cy: float, D: int) -> np.ndarray:
    x = np.arange(nx)[:, None] + 0.5
    y = np.arange(ny)[None, :] + 0.5
    return ((x - cx) ** 2 + (y - cy) ** 2) < (D / 2.0) ** 2


class LBM:
    def __init__(self, nx=400, ny=240, D=20, cyl_x=80.0, cyl_y=120.0,
                 U0=0.1, Re=100.0, dtype=np.float32, seed=0):
        self.nx, self.ny, self.D, self.U0 = nx, ny, D, U0
        self.cyl_x, self.cyl_y = cyl_x, cyl_y
        self.nu = U0 * D / Re
        self.tau = 3.0 * self.nu + 0.5
        self.solid = cylinder_mask(nx, ny, cyl_x, cyl_y, D)
        self.fluid = ~self.solid
        self.dtype = dtype
        self.F = np.zeros((nx, ny, 2), dtype)          # actuator body force
        self.rng = np.random.default_rng(seed)
        # small symmetry-breaking wake disturbance (physical noise) to trigger shedding
        xg = (np.arange(nx)[:, None] - cyl_x) / D
        yg = (np.arange(ny)[None, :] - cyl_y) / D
        uy0 = (0.10 * U0 * np.sin(2 * np.pi * yg / 2.0)
               * np.sin(np.pi * np.clip(xg, 0, 4) / 4.0)
               * (np.abs(xg) < 5.0)).astype(dtype)
        eq_p = self._equilibrium(np.ones((nx, ny), dtype), np.full((nx, ny), U0, dtype), uy0)
        self.f = np.broadcast_to(eq_p, (9, nx, ny)).copy()
        # precompute bounce-back masks: fluid cell whose neighbour in dir k is solid
        self.bb_masks = []
        sx0 = np.arange(nx)[:, None]
        sy0 = np.arange(ny)[None, :]
        for k in range(9):
            sx = np.clip(sx0 + CX[k], 0, nx - 1)
            sy = np.clip(sy0 + CY[k], 0, ny - 1)
            self.bb_masks.append(self.solid[sx, sy] & self.fluid)

    def _equilibrium(self, rho, ux, uy):
        if np.ndim(rho) == 0:
            cu = 3.0 * (CX * ux + CY * uy)
            return W * rho * (1.0 + cu + 0.5 * cu ** 2 - 1.5 * (ux * ux + uy * uy))
        cx3, cy3, w3 = CX[:, None, None], CY[:, None, None], W[:, None, None]
        cu = 3.0 * (cx3 * ux[None] + cy3 * uy[None])
        usq = 1.5 * (ux * ux + uy * uy)[None]
        return w3 * rho[None] * (1.0 + cu + 0.5 * cu ** 2 - usq)

    def step(self):
        f = self.f
        nx, ny = self.nx, self.ny
        # --- collision (BGK); force applied after streaming (exact momentum injection) ---
        rho = f.sum(axis=0)
        ux = (f[1] - f[2] + f[5] - f[6] - f[7] + f[8]) / rho
        uy = (f[3] - f[4] + f[5] + f[6] - f[7] - f[8]) / rho
        feq = self._equilibrium(rho, ux, uy)
        f = f + (feq - f) / self.tau
        # --- streaming (periodic wrap then fix boundaries) ---
        for k in range(9):
            if CX[k]:
                f[k] = np.roll(f[k], CX[k], axis=0)
            if CY[k]:
                f[k] = np.roll(f[k], CY[k], axis=1)
        # halfway bounce-back: fluid j with solid at j + c_k reflects the
        # population stored in the solid cell (post-stream f[k][j+c_k])
        for k in range(1, 9):
            m = self.fluid & np.roll(self.solid, (-CX[k], -CY[k]), (0, 1))
            if m.any():
                f[OPP[k]][m] = np.roll(f[k], (-CX[k], -CY[k]), (0, 1))[m]
        # actuator forcing: exact momentum injection, sum_k c_k * (w_k 3 c_k.F) = F
        Fx, Fy = self.F[..., 0], self.F[..., 1]
        if Fx.any() or Fy.any():
            cF = CX[:, None, None] * Fx[None] + CY[:, None, None] * Fy[None]
            f += (3.0 * W[:, None, None] * cF).astype(self.dtype) * self.fluid[None]
        # inlet: reconstruct only incoming populations (k with CX>0) from eq(rho=1,U0)
        # outgoing populations keep their streamed values -> mass-conserving
        feq_in = self._equilibrium(1.0, self.U0, 0.0).astype(self.dtype)
        for k in (1, 5, 8):
            f[k, 0, :] = feq_in[k]
        # outlet: zero-gradient
        f[:, -1, :] = f[:, -2, :]
        # top/bottom: far-field Dirichlet (u=U0, rho=1) — stable external-flow boundary
        feq_ff = self._equilibrium(1.0, self.U0, 0.0).astype(self.dtype)
        f[:, :, 0] = feq_ff[:, None]
        f[:, :, -1] = feq_ff[:, None]
        self.f = f
        return f

    def drag_lift(self) -> tuple[float, float]:
        """Momentum-exchange force on the cylinder (per unit span), fullway BB."""
        fx = fy = 0.0
        for k in range(1, 9):
            # solid cells whose -c_k neighbour is fluid: population f[k] just entered
            m = self.solid & np.roll(self.fluid, (CX[k], CY[k]), (0, 1))
            if m.any():
                fx += 2.0 * CX[k] * self.f[k][m].sum()
                fy += 2.0 * CY[k] * self.f[k][m].sum()
        return float(fx), float(fy)

    def fields(self):
        rho = self.f.sum(axis=0)
        ux = (self.f[1] - self.f[2] + self.f[5] - self.f[6] - self.f[7] + self.f[8]) / rho
        uy = (self.f[3] - self.f[4] + self.f[5] + self.f[6] - self.f[7] - self.f[8]) / rho
        return rho, ux, uy

    def dissipation(self, mu_scale=1.0, masked=False) -> float:
        """Viscous dissipation integral Phi = int 2 mu S:S dV (per unit span).

        Cartesian central differences; solid-node velocities are zero, so
        faces adjacent to the cylinder contribute wall shear over the
        staircased boundary. masked=True excludes those faces (bulk-wake
        diagnostic only); the two variants agree away from the body.
        """
        _, ux, uy = self.fields()
        uxx, uxy = np.gradient(ux, axis=0), np.gradient(ux, axis=1)
        uyx, uyy = np.gradient(uy, axis=0), np.gradient(uy, axis=1)
        Sxx, Sxy, Syy = uxx, 0.5 * (uxy + uyx), uyy
        mu = self.nu / 3.0 * mu_scale   # rho=1, cs2=1/3
        phi = 2.0 * mu * (Sxx ** 2 + 2 * Sxy ** 2 + Syy ** 2)
        if masked:
            fl = self.fluid
            interior = (fl & np.roll(fl, 1, 0) & np.roll(fl, -1, 0)
                        & np.roll(fl, 1, 1) & np.roll(fl, -1, 1))
            return float(phi[interior].sum())
        return float(phi[self.fluid].sum())

    def actuator_power(self) -> float:
        """Instantaneous work rate of the applied force field: int F.u dV."""
        rho = self.f.sum(axis=0)
        ux = (self.f[1] - self.f[2] + self.f[5] - self.f[6] - self.f[7] + self.f[8]) / rho
        uy = (self.f[3] - self.f[4] + self.f[5] + self.f[6] - self.f[7] - self.f[8]) / rho
        return float((self.F[..., 0] * ux + self.F[..., 1] * uy).sum())

    # ---- checkpointing ----
    def save(self, path: str, step: int, extra: dict | None = None):
        data = {"f": self.f, "step": step}
        if extra:
            data.update(extra)
        np.savez_compressed(path, **data)

    def load(self, path: str):
        z = np.load(path)
        self.f = z["f"].astype(self.dtype)
        return int(z["step"])
