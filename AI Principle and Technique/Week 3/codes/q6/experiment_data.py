"""Published fixed inputs and expected outputs, shared across all experiments."""

from functools import lru_cache
from pathlib import Path

import torch


LONG_LENGTHS = (256, 512, 1024, 2048)
WINDOW_SIZES = (16, 32, 64, 128)
DEFAULT_WINDOW = 32
BASE_SEED = 113


@lru_cache(maxsize=1)
def public_data():
    return torch.load(Path(__file__).resolve().parent / "data/public_cases.pt",
                      map_location="cpu", weights_only=True)


def data_seed(length):
    return BASE_SEED + length


def make_long_inputs(length):
    """Clone the published tensors so probes cannot modify a later experiment."""
    return tuple(tensor.clone() for tensor in public_data()["long"][str(length)]["inputs"])


def expected_output(length, mode, window=None):
    key = f"window_{window}" if mode == "window" else mode
    return public_data()["long"][str(length)]["outputs"][key].clone()
