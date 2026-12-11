"""Run bookkeeping: versions, hardware, peak RAM, wall-clock."""
from __future__ import annotations

import json
import os
import platform
import resource
import subprocess
import sys
import time


def peak_rss_gb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r / (1024 ** 3) if sys.platform == "darwin" else r / (1024 ** 2)


def mlx_peak_gb() -> float:
    try:
        import mlx.core as mx
        return mx.get_peak_memory() / (1024 ** 3)
    except Exception:
        return 0.0


def env_info() -> dict:
    info = dict(python=sys.version.split()[0], platform=platform.platform(), machine=platform.machine())
    for mod in ["torch", "mlx", "mlx_vlm", "transformers", "sentence_transformers", "numpy", "crafter"]:
        try:
            m = __import__(mod)
            v = getattr(m, "__version__", None)
            if v is None and mod == "mlx":
                import mlx.core as mx
                v = mx.__version__
            info[mod] = v
        except Exception as e:
            info[mod] = f"n/a ({type(e).__name__})"
    try:
        import torch
        info["mps_available"] = bool(torch.backends.mps.is_available())
    except Exception:
        pass
    try:
        info["cpu"] = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"]).decode().strip()
        info["ram_gb"] = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"]).decode()) / 1024 ** 3
    except Exception:
        pass
    try:
        info["git_commit"] = subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        info["git_commit"] = None
    return info


class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter(); return self

    def __exit__(self, *a):
        self.s = time.perf_counter() - self.t0


def dump(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)
