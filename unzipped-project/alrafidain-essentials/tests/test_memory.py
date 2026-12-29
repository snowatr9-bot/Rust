import tracemalloc

import numpy as np

from snowfx.engines.copymove import block_matches


def test_block_matching_allocation_stays_bounded():
    """400k-pixel working size, the default cap. NumPy buffers are visible to tracemalloc."""
    g = np.random.default_rng(1).integers(0, 255, (600, 660)).astype(np.float32)
    g[400:480, 400:480] = g[100:180, 100:180]
    tracemalloc.start()
    try:
        res = block_matches(g, 16, 8.0, 2.5, 40, 60, 400_000)[0]
        peak = tracemalloc.get_traced_memory()[1] / 2**20
    finally:
        tracemalloc.stop()
    assert res and res[0]["shift"] == (300, 300)
    assert peak < LIMIT_MB, f"{peak:.0f} MB"


LIMIT_MB = 80      # measured: 49 MB now, 116 MB before the change
