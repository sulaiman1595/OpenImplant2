"""Phase 9a: where to split trajectories, by Schmidt's criterion applied to depth slabs.  No physics.

Source: B. Schmidt, M. Posselt, N. Strecker, T. Feudel, FZR-212 (Annual Report 1997), pp. 26-29, read in full:
    s_J = (1 / A_J) sum_i w_i l_i                         (eq. 1)   weighted trajectory length per cell
    a particle of weight w_m entering cell K is split if   s_K / s_s < 2 w_m      (eq. 2)
with w = 1 / 2^L for splitting level L, s_s the first cell at the surface, and the maximum level N the only input.

This is NOT the rule as published (validation/phase9a/METRIC.md has the full list): the cells are depth slabs of
equal width; s is the profile handed in (the caller freezes it at the start of each dose step); and for each level
the splitting point is a DEPTH, the edge of the first slab from which on eq. 2 holds in that slab and in every deeper
one, where the paper tests every cell a particle enters.  The factor 2 of eq. 2 is as printed.
"""
import numpy as np


def required_levels(s, n_max):
    """per slab: the level a particle has after eq. 2 has been applied in that slab as often as it holds, i.e. the
    smallest L (0 .. n_max) with s[c] / s[0] >= 2 / 2^L.  s[0] is the surface slab.  All zero where nothing is known
    (s[0] not positive): the paper does not say what is done before any trajectory is registered."""
    s = np.asarray(s, dtype=np.float64)
    req = np.zeros(len(s), np.int64)
    if not s[0] > 0.0:
        return req
    for c in range(len(s)):
        r = s[c] / s[0]
        lev = 0
        while lev < n_max and r < 2.0 * 0.5 ** lev:
            lev += 1
        req[c] = lev
    return req


def schmidt_depths(s, n_max, width):
    """-> the depths (same unit as `width`, from the edge of the surface slab) at which a particle of level 0, 1, ...
    is split: increasing, at most n_max of them, possibly none.
    Level k: the near edge of the first slab c >= 1 such that eq. 2 holds for the weight 1 / 2^k in slab c and in
    every deeper slab; two splitting points are at least one slab apart (the paper: a particle is tested when it
    'enters a new cell'); a depth at or beyond the last slab's far edge is left out, and with it all deeper levels."""
    n_max = int(n_max)
    req = required_levels(s, n_max)
    n = len(req)
    out = []
    for k in range(n_max):
        first = n
        for c in range(n - 1, 0, -1):
            if req[c] > k:
                first = c
            else:
                break
        d = first * float(width)
        if out and d < out[-1] + width:
            d = out[-1] + float(width)
        if first == n or d >= n * float(width):
            break
        out.append(d)
    return out
