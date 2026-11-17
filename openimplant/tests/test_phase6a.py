"""Phase 6a: trajectory splitting in implant_si (Yang et al. 1995); OFF by default."""
import numpy as np
import pytest
from openimplant import crystal as C

KW = dict(tilt=4.0, twist=30.0, n_ions=3200, depth=5000, oxide=10.0, preset='boron_imsil', n_batches=50)


def test_split_inputs_are_required_together_and_checked():
    for bad in (dict(split_depths=[1000.0]), dict(split_factor=10), dict(split_depths=[1000.0], split_factor=1),
                dict(split_depths=[1000.0], split_factor=2.5), dict(split_depths=[2000.0, 1000.0], split_factor=2),
                dict(split_depths=[5.0], split_factor=2), dict(split_depths=[6000.0], split_factor=2)):
        with pytest.raises(ValueError):
            C.implant_si('B', 15, 1e13, **KW, **bad)


def test_split_result_is_weighted_and_refuses_the_unit_weight_list():
    r = C.implant_si('B', 15, 1e13, split_depths=[1200.0, 1900.0], split_factor=5, **KW)
    with pytest.raises(AttributeError):
        r.FIN
    with pytest.raises(AttributeError):
        r.stopped_depths()
    x, w, p = r.stopped_weighted()
    assert set(np.unique(r.weights)) <= {1.0, 0.2, 0.04}
    assert np.all(x[w < 1.0] >= 0.0) and p.max() < 3200
    # every primary ion that entered ends with total weight 1 (stopped, backscattered or transmitted)
    tot = np.bincount(r.parents, weights=r.weights, minlength=3200)
    assert np.allclose(tot, 1.0)
    c, e, deeper = r.concentration(np.arange(0.0, 5000.0, 100.0))
    assert np.isclose((c * 100e-8).sum(), 1e13 * w.sum() / 3200, rtol=1e-9)


def test_split_agrees_with_unsplit_and_puts_more_entries_in_the_tail():
    kw = dict(KW, n_ions=12800)
    u = C.implant_si('B', 15, 1e13, **kw)
    r = C.implant_si('B', 15, 1e13, split_depths=[1200.0, 1900.0], split_factor=10, seed=(5, 6), **kw)
    xu = u.FIN[u.FIN[:, 4] == 0, 0]
    x, w, p = r.stopped_weighted()
    assert abs(w.sum() / 12800 - len(xu) / 12800) < 0.01
    assert abs((x * w).sum() / w.sum() - xu.mean()) < 4 * xu.std() / np.sqrt(len(xu)) * 1.5
    fu = np.mean(xu >= 1900.0) * len(xu) / 12800
    fs = w[x >= 1900.0].sum() / 12800
    assert abs(fs - fu) < 5 * np.sqrt(fu / 12800)
    assert (x >= 1900.0).sum() > 20 * (xu >= 1900.0).sum()


def test_split_with_damage_runs_and_same_threads_result():
    kw = dict(tilt=0.0, twist=0.0, n_ions=1600, depth=5000, oxide=10.0, preset='boron_imsil', n_batches=50,
              split_depths=[1500.0], split_factor=4)
    a = C.implant_si('B', 15, 2e15, threads=1, **kw)
    b = C.implant_si('B', 15, 2e15, threads=4, **kw)
    assert np.array_equal(a.particles, b.particles) and np.array_equal(a.frenkel, b.frenkel)
    assert a.frenkel.max() > 0
