"""Small inspectable examples for the browser and command-line exercises."""

import math

import torch


def make_case(name="records", length=8, seed=7):
    """Return Q, K, V and one label per token, with batch size one."""
    if name == "records":
        K = torch.eye(3).unsqueeze(0)
        Q = math.sqrt(3) * math.log(8) * K
        V = torch.tensor([[[10.0], [20.0], [30.0]]])
        return dict(Q=Q, K=K, V=V, labels=["Record A", "Record B", "Record C"])
    if name == "sequence":
        if not 4 <= length <= 32:
            raise ValueError("sequence case length must be between 4 and 32")
        # Repeated categories make distant matching keys visible in attention maps.
        categories = torch.arange(length) % 4
        K = torch.eye(4)[categories].unsqueeze(0)
        Q = math.sqrt(4) * math.log(8) * K
        V = (10 * torch.arange(1, length + 1, dtype=torch.float32)).reshape(1, length, 1)
        labels = [f"T{i + 1:02d} · {'ABCD'[i % 4]}" for i in range(length)]
        return dict(Q=Q, K=K, V=V, labels=labels)
    if name == "random":
        if not 3 <= length <= 32:
            raise ValueError("random case length must be between 3 and 32")
        generator = torch.Generator().manual_seed(seed)
        Q = torch.randn(1, length, 8, generator=generator)
        K = torch.randn(1, length, 8, generator=generator)
        V = torch.randn(1, length, 3, generator=generator)
        return dict(Q=Q, K=K, V=V, labels=[f"Token {i}" for i in range(length)])
    raise ValueError(f"Unknown case: {name}")
