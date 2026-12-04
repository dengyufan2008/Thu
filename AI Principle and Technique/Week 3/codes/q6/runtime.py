"""Shared loading, numerical checks, and operation counts; no attention solution."""

import math
from pathlib import Path
import types

import torch
from torch.utils._python_dispatch import TorchDispatchMode


def load_implementation(path):
    path = Path(path).resolve()
    module = types.ModuleType("q6_submission")
    module.__file__ = str(path)
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), module.__dict__)
    return module


def assert_close(actual, expected):
    torch.testing.assert_close(actual, expected, rtol=2e-5, atol=2e-6)


class MatmulWork(TorchDispatchMode):
    """Measure executed arithmetic, independently of names used in student code."""

    def __init__(self, length=None):
        super().__init__()
        self.length = length
        self.matmul_macs = 0
        self.elementwise_products = 0
        self.global_score_matrix = False

    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        result = func(*args, **(kwargs or {}))
        name = str(func)
        if name in ("aten.mm.default", "aten.bmm.default", "aten.addmm.default",
                    "aten.baddbmm.default"):
            left, right = args[1:3] if name in (
                "aten.addmm.default", "aten.baddbmm.default") else args[:2]
            batch = math.prod(left.shape[:-2])
            self.matmul_macs += batch * left.shape[-2] * left.shape[-1] * right.shape[-1]
            if self.length and tuple(result.shape[-2:]) == (self.length, self.length):
                self.global_score_matrix = True
        elif name == "aten.mul.Tensor" and isinstance(result, torch.Tensor):
            self.elementwise_products += result.numel()
        return result


