"""Fast vectorized evaluation of GNBG problem instances.

Based on the original GNBG Python implementation by D. Yazdani (GPL), see gnbg/LICENSE.
References:
    D. Yazdani, M. N. Omidvar, D. Yazdani, K. Deb, and A. H. Gandomi, "GNBG: A Generalized
    and Configurable Benchmark Generator for Continuous Numerical Optimization," arXiv:2312.07083, 2023.
    A. H. Gandomi, D. Yazdani, M. N. Omidvar, and K. Deb, "GNBG-Generated Test Suite for
    Box-Constrained Numerical Global Optimization," arXiv:2312.07034, 2023.
"""

import os

import numpy as np
from scipy.io import loadmat

GNBG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gnbg")


class GNBGFunction:
    """One GNBG instance; calling it with a vector x returns f(x)."""

    def __init__(self, index, data_dir=GNBG_DIR):
        g = loadmat(os.path.join(data_dir, f"f{index}.mat"))["GNBG"][0, 0]

        def scalar(key):
            return np.asarray(g[key], dtype=np.float64).ravel()[0]

        self.index = index
        self.dimension = int(scalar("Dimension"))
        self.comp_num = int(scalar("o"))
        self.bounds = (scalar("MinCoordinate"), scalar("MaxCoordinate"))
        self.max_evals = int(scalar("MaxEvals"))
        self.acceptance_threshold = scalar("AcceptanceThreshold")
        self.optimum_value = scalar("OptimumValue")
        self.optimum_position = np.asarray(g["OptimumPosition"], dtype=np.float64).ravel()

        k, d = self.comp_num, self.dimension
        self.comp_min_pos = np.asarray(g["Component_MinimumPosition"], dtype=np.float64).reshape(k, d)
        self.comp_sigma = np.asarray(g["ComponentSigma"], dtype=np.float64).reshape(k)
        self.comp_h = np.asarray(g["Component_H"], dtype=np.float64).reshape(k, d)
        self.mu = np.asarray(g["Mu"], dtype=np.float64).reshape(k, 2)
        self.omega = np.asarray(g["Omega"], dtype=np.float64).reshape(k, 4)
        self.lam = np.asarray(g["lambda"], dtype=np.float64).reshape(k)

        # Rotation matrices stored as (k, d, d)
        rot = np.asarray(g["RotationMatrix"], dtype=np.float64)
        if rot.ndim == 2:
            rot = np.repeat(rot[None, :, :], k, axis=0)
        else:
            rot = np.moveaxis(rot, 2, 0)
        self.rotation = rot

    @staticmethod
    def _transform(z, mu, omega):
        # Nonlinear transformation T(z) that creates local optima (identity when mu = 0)
        y = z.copy()
        pos, neg = z > 0, z < 0
        lp = np.log(z[pos])
        y[pos] = np.exp(lp + mu[0] * (np.sin(omega[0] * lp) + np.sin(omega[1] * lp)))
        ln = np.log(-z[neg])
        y[neg] = -np.exp(ln + mu[1] * (np.sin(omega[2] * ln) + np.sin(omega[3] * ln)))
        return y

    def __call__(self, x):
        # f(x) = min_k ( sigma_k + (T(R_k (x - m_k))^T H_k T(R_k (x - m_k)))^lambda_k )
        x = np.asarray(x, dtype=np.float64)
        best = np.inf
        for k in range(self.comp_num):
            t = self._transform(self.rotation[k] @ (x - self.comp_min_pos[k]), self.mu[k], self.omega[k])
            value = self.comp_sigma[k] + np.dot(self.comp_h[k] * t, t) ** self.lam[k]
            best = min(best, value)
        return best


def load_gnbg(index):
    return GNBGFunction(index)
