"""Control strategies as actuator force-fields on the LBM grid."""
from __future__ import annotations
import numpy as np
from lbm import LBM


class BaseController:
    name = "base"
    def __init__(self, sim: LBM):
        self.sim = sim
    def update(self, step: int, cd: float, cl: float):
        pass
    def stats(self) -> dict:
        return {}


def _disk_force(sim, cx, cy, r, fx, fy):
    x = np.arange(sim.nx)[:, None] + 0.5
    y = np.arange(sim.ny)[None, :] + 0.5
    m = ((x - cx) ** 2 + (y - cy) ** 2) < r * r
    sim.F[..., 0][m] = fx
    sim.F[..., 1][m] = fy


def _clear(sim):
    sim.F[:] = 0.0


class SteadyBlowing(BaseController):
    """Constant base blowing: two slots at +/-45 deg on the rear of the cylinder."""
    name = "steady"
    def __init__(self, sim, F0=2e-4, amp=1.0):
        super().__init__(sim)
        self.F0, self.amp = F0, amp
    def update(self, step, cd, cl):
        _clear(self.sim)
        s = self.F0 * self.amp
        for sy in (+1, -1):
            _disk_force(self.sim, 68, 100 + sy * 7, 3.0, s, 0.0)
    def stats(self):
        return {"F0": self.F0, "amp": self.amp}


class PeriodicForcing(SteadyBlowing):
    """Amplitude-modulated base blowing at the shedding frequency."""
    name = "periodic"
    def __init__(self, sim, F0=2e-4, T_shed=1155.0):
        super().__init__(sim, F0)
        self.T_shed = T_shed
    def update(self, step, cd, cl):
        _clear(self.sim)
        s = self.F0 * (0.5 + 0.5 * np.sin(2 * np.pi * step / self.T_shed))
        for sy in (+1, -1):
            _disk_force(self.sim, 68, 100 + sy * 7, 3.0, s, 0.0)
    def stats(self):
        return {"F0": self.F0, "T_shed": self.T_shed}


class OppositionControl(BaseController):
    """Roussopoulos-style feedback: transverse jet force near the base opposing lift."""
    name = "opposition"
    def __init__(self, sim, K=5e-4, gain_sense=1e-4):
        super().__init__(sim)
        self.K = K
        self.gain_sense = gain_sense   # sensor+computation cost proxy
    def update(self, step, cd, cl):
        _clear(self.sim)
        fy = -self.K * cl
        for sy in (+1, -1):
            _disk_force(self.sim, 92, self.sim.cyl_y + sy * 6, 3.0, 0.0, fy)
    def stats(self):
        return {"K": self.K, "gain_sense": self.gain_sense}


def make_controller(name: str, sim: LBM, **kw) -> BaseController:
    base = ("baseline" if name.startswith("baseline") else
            "steady" if name.startswith("steady") else
            "periodic" if name.startswith("periodic") else
            "opposition" if name.startswith("opposition") else name)
    table = {"baseline": BaseController, "steady": SteadyBlowing,
             "periodic": PeriodicForcing, "opposition": OppositionControl}
    if base not in table:
        raise ValueError(f"unknown case {name}")
    return table[base](sim, **kw)
