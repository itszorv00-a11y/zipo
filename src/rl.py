"""Gym-style environment for RL flow control on the LBM cylinder.

Small/cheap configuration by design so a full PPO run fits a free Colab GPU.
Action: 2 jets (upper/lower base slot) amplitude in [-1, 1].
Observation: [cl, cl_prev, cd_ema, a_up, a_lo].
Reward: -(cd - cd_base) * scale - w_act * <P_act> - w_cl * cl_rms.
"""
from __future__ import annotations
import os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from lbm import LBM                    # noqa: E402
from control import _clear, _disk_force  # noqa: E402

import gymnasium as gym
from gymnasium import spaces


class AFCEnv(gym.Env):
    """One episode = n_periods shedding periods with actuation."""
    metadata = {"render_modes": []}

    def __init__(self, nx=240, ny=140, D=14, U0=0.1, Re=100.0,
                 F0=2e-4, n_periods=2, w_act=1.0, w_cl=0.1, seed=0):
        self.sim = LBM(nx=nx, ny=ny, D=D, cyl_x=3 * D, cyl_y=ny // 2,
                       U0=U0, Re=Re, seed=seed)
        self.T_shed = D / (0.164 * U0)          # lattice shedding period
        self.ep_len = int(n_periods * self.T_shed)
        self.F0, self.w_act, self.w_cl = F0, w_act, w_cl
        self.cd_base = 1.567                    # measured baseline (D=20, fixed-BB run); refine per-D
        self.obs = np.zeros(5, np.float32)
        self.a = np.zeros(2, np.float32)
        self.t = 0
        self._cl_ema, self._cd_ema = 0.0, self.cd_base
        self._cl_sq, self._cl_n = 0.0, 0
        self.action_space = spaces.Box(-1.0, 1.0, shape=(2,), dtype=np.float32)
        self.observation_space = spaces.Box(-100.0, 100.0, shape=(5,), dtype=np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self.sim.rng = np.random.default_rng(seed)
        self.sim.f[:] = np.tile(
            self.sim._equilibrium(1.0, self.sim.U0, 0.0)[:, None, None],
            (1, self.sim.nx, self.sim.ny)).astype(self.sim.dtype)
        self.a[:] = 0; self.t = 0
        self._cl_ema, self._cd_ema = 0.0, self.cd_base
        self._cl_sq, self._cl_n = 0.0, 0
        return self._obs(), {}

    def _obs(self):
        self.obs[:] = [self._cl_ema, self._cl_ema - self.obs[0], self._cd_ema,
                       self.a[0], self.a[1]]
        return self.obs.copy()

    def _apply(self):
        _clear(self.sim)
        for i, sy in ((0, +1), (1, -1)):
            _disk_force(self.sim, self.sim.cyl_x + self.sim.D // 2,
                        self.sim.cyl_y + sy * self.sim.D // 3, 2.5,
                        self.F0 * float(self.a[i]), 0.0)

    def step(self, action):
        self.a = np.clip(np.asarray(action, np.float32), -1, 1)
        p_act_acc, n = 0.0, 0
        cd_last, cl_last = self.cd_base, 0.0
        for _ in range(10):                    # control every 10 lattice steps
            self.sim.step(); self.t += 1
            if self.t % 10 == 0:
                fx, fy = self.sim.drag_lift()
                cd_last = 2.0 * fx / (self.sim.U0 ** 2 * self.sim.D)
                cl_last = 2.0 * fy / (self.sim.U0 ** 2 * self.sim.D)
                self._cd_ema = 0.95 * self._cd_ema + 0.05 * cd_last
                self._cl_ema = 0.9 * self._cl_ema + 0.1 * cl_last
                self._cl_sq += cl_last ** 2; self._cl_n += 1
            p_act_acc += self.sim.actuator_power(); n += 1
            self._apply()
        p_act = p_act_acc / n
        cl_rms = float(np.sqrt(self._cl_sq / max(self._cl_n, 1)))
        reward = -20.0 * (self._cd_ema - self.cd_base) - self.w_act * p_act - self.w_cl * cl_rms
        done = self.t >= self.ep_len
        info = {"cd": cd_last, "cl": cl_last, "cl_rms": cl_rms, "p_act": p_act,
                "eta_proxy": -20.0 * (self._cd_ema - self.cd_base) - p_act}
        return self._obs(), float(reward), bool(done), False, info
