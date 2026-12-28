"""Engine package. ``load_all()`` imports every engine module so each registers itself."""
from __future__ import annotations

import importlib

MODULES = ["ela", "copymove", "splicing", "resampling", "double_jpeg", "noise_residual", "pixel_stats",
           "cfa", "prnu", "metadata", "stego", "file_structure", "fusion", "compare", "raiw"]


# Engines that allocate hundreds of MB or more run in a limited child process (core/isolation.py),
# so running out of memory cannot take the server down. Only metadata and file_structure stay in process.
HEAVY = ("ela", "copy_move", "splicing", "resampling", "double_jpeg", "noise_residual", "pixel_stats",
         "cfa", "prnu", "steganography", "fusion", "compare", "raiw_source")


def load_all():
    """Import every engine and mark the heavy ones for process isolation."""
    from ..core.engine import REGISTRY
    for m in MODULES:
        importlib.import_module(f"{__name__}.{m}")
    for name in HEAVY:
        REGISTRY[name].__dict__.setdefault("isolated", True)   # set once; a later override is respected
    return REGISTRY

