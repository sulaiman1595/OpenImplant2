"""Random streams for the fast engine.

The generator is TRIM's (L'Ecuyer's combined multiplicative congruential
generator, lunasrim/rng.py):  s1 <- 40014 s1 mod 2147483563,
s2 <- 40692 s2 mod 2147483399.  Each component is a plain multiplicative
generator, so jumping ahead by n draws is the multiplication by a**n mod m.
In fast mode ion i starts JUMP * i draws after ion 0, which gives every ion
its own non-overlapping stretch of the same sequence TRIM uses.  Ion 0
therefore starts exactly like TRIM's first ion.
"""
import numpy as np

M1 = 2147483563
M2 = 2147483399
A1 = 40014
A2 = 40692
JUMP = 2 ** 32           # draws reserved per ion


def default_seeds(seed1=0, seed2=0):
    """TRIM's rule: a zero seed is replaced by 16381 / 12345"""
    return (int(seed1) if seed1 else 16381, int(seed2) if seed2 else 12345)


def jump_multipliers(n=JUMP):
    return pow(A1, n, M1), pow(A2, n, M2)


def stream_start(seed1, seed2, ion_index):
    """state of the generator at the start of ion `ion_index`"""
    n = JUMP * int(ion_index)
    return (seed1 * pow(A1, n, M1)) % M1, (seed2 * pow(A2, n, M2)) % M2


def chunk_seeds(seed1, seed2, nchunk, chunk):
    out = np.empty((nchunk, 2), np.int64)
    for c in range(nchunk):
        out[c] = stream_start(seed1, seed2, c * chunk)
    return out
