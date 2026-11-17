"""Phase 9a: adaptive trajectory splitting (validation/phase9a/METRIC.md): the rule function with known answers, the
refusals, a small run, and that the default path and the fixed-depth splitting of Phase 6a are not touched."""
import numpy as np
import pytest

from openimplant import crystal as C
from openimplant import splitting as S

KW = dict(depth=5000, preset='boron_imsil', tilt=0.0, twist=0.0)


def test_rule_known_answers():
    halving = 0.5 ** np.arange(100)                 # s falls by 2 from slab to slab
    assert list(S.required_levels(halving, 5)) == [1, 2, 3, 4, 5] + [5] * 95
    # level k may split from slab k on (but never in the surface slab), one slab apart
    assert S.schmidt_depths(halving, 5, 10.0) == [10.0, 20.0, 30.0, 40.0, 50.0]
    assert S.schmidt_depths(halving, 1, 10.0) == [10.0]
    assert S.schmidt_depths(np.zeros(100), 5, 10.0) == []                       # nothing registered yet
    assert S.schmidt_depths(np.r_[0.0, np.ones(99)], 5, 10.0) == []             # surface slab empty: nothing is known
    flat = np.ones(100)                              # as dense as at the surface everywhere: eq. 2 as printed, w = 1: 1 < 2
    assert list(S.required_levels(flat, 5)) == [1] * 100 and S.schmidt_depths(flat, 5, 10.0) == [10.0]
    dense = np.r_[1.0, np.full(99, 2.0)]             # twice the surface density: no split at all
    assert S.schmidt_depths(dense, 5, 10.0) == []
    s = np.r_[1.0, 0.4, 0.6, 0.2, np.zeros(96)]      # not monotone
    assert list(S.required_levels(s, 5))[:5] == [1, 3, 2, 4, 5]
    assert S.schmidt_depths(s, 5, 10.0) == [10.0, 20.0, 30.0, 40.0, 50.0]
    # worked by hand: level 2 needs req > 2 in every deeper slab: slab 2 has 2, so the point moves to slab 3
    assert S.schmidt_depths(np.r_[1.0, 0.4, 0.6, 0.2, 0.2, 0.2, np.zeros(94)], 3, 10.0) == [10.0, 20.0, 30.0]
    assert S.schmidt_depths(np.r_[1.0, 0.4, 0.6, 0.6, 0.6, 0.2, np.zeros(94)], 3, 10.0) == [10.0, 20.0, 50.0]
    tail = np.r_[np.ones(98), 0.1, 0.1]              # the criterion for deeper levels holds only in the last two slabs
    assert S.schmidt_depths(tail, 6, 10.0) == [10.0, 980.0, 990.0]              # a fourth point would lie at the far edge: left out
    assert S.schmidt_depths(halving, 0, 10.0) == []


def test_refusals():
    for bad, words in ((dict(split_adaptive=3, split_depths=[1000.0], split_factor=2), 'not together'), (dict(split_adaptive=2.5), 'whole number'),
                       (dict(split_adaptive=-1), 'whole number'), (dict(split_adaptive=31), 'at most 30')):
        with pytest.raises(ValueError, match=words):
            C.implant_si('B', 15.0, 1e13, n_ions=400, **KW, **bad)


def test_small_run_weights_history_and_threads():
    kw = dict(n_ions=3200, n_batches=50, seed=(3, 4), **KW)
    a = C.implant_si('B', 15.0, 1e14, split_adaptive=6, threads=1, **kw)
    b = C.implant_si('B', 15.0, 1e14, split_adaptive=6, threads=4, **kw)
    x, w, p = a.stopped_weighted()
    assert np.array_equal(x, b.stopped_weighted()[0]) and np.array_equal(w, b.stopped_weighted()[1]) and a.split_depth_history == b.split_depth_history
    assert np.array_equal(a.frenkel, b.frenkel) and np.array_equal(a.path_length, b.path_length)
    assert a.split_adaptive == 6 and a.split_factor == 2 and a.split_depths is None and len(a.split_depth_history) == 50
    assert a.split_depth_history[0] == ()                                        # first dose step: nothing known, nothing split
    assert any(len(h) > 0 for h in a.split_depth_history) and all(len(h) <= 6 for h in a.split_depth_history)
    assert all(all(q > r for r, q in zip(h, h[1:])) for h in a.split_depth_history)
    lev = np.log2(1.0 / a.weights)
    assert np.allclose(lev, np.round(lev)) and lev.min() == 0 and 1 <= lev.max() <= 6      # weights are 1 / 2^level
    tot = np.bincount(a.parents, weights=a.weights, minlength=a.n_ions)
    assert np.allclose(tot, 1.0)                                                 # every primary ion is accounted for with weight 1
    with pytest.raises(AttributeError):
        a.FIN
    assert a.path_length.shape == (100,) and a.path_length[0] > 0


def test_level_zero_is_an_unsplit_run_with_the_tally():
    kw = dict(n_ions=1600, n_batches=50, seed=(1, 2), **KW)
    u = C.implant_si('B', 15.0, 1e14, **kw)
    z = C.implant_si('B', 15.0, 1e14, split_adaptive=0, **kw)
    x, w, p = z.stopped_weighted()
    ok = u.FIN[:, 4] == 0
    assert np.all(w == 1.0) and np.array_equal(np.sort(x), np.sort(u.FIN[ok, 0])) and np.array_equal(z.frenkel, u.frenkel)
    assert all(h == () for h in z.split_depth_history) and z.path_length.sum() > 0


def test_default_and_fixed_depth_results_have_no_new_fields():
    u = C.implant_si('B', 15.0, 1e13, n_ions=800, n_batches=50, **KW)
    assert not hasattr(u, 'split_adaptive') and not hasattr(u, 'path_length')
    f = C.implant_si('B', 15.0, 1e13, n_ions=800, n_batches=50, split_depths=[1500.0], split_factor=2, **KW)
    assert f.split_depths == (1500.0,) and not hasattr(f, 'split_adaptive')
