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


def _lateral(r):
    if hasattr(r, 'particles'):
        ok = r.particles[:, 4] == 0
        return r.particles[ok, 1:3], r.weights[ok]
    ok = r.FIN[:, 4] == 0
    return r.FIN[ok, 1:3], np.ones(int(ok.sum()))


@pytest.mark.parametrize('extra', [dict(), dict(wafer='110', flat=(1, -1, 1))])
def test_split_keeps_the_sideways_positions(extra):
    # tilt and twist give a mean sideways shift in both y and z: a wrong frame for the copies would show in the means
    kw = dict(tilt=20.0, twist=30.0, n_ions=12800, depth=6000, oxide=50.0, preset='boron_imsil', n_batches=50, damage=False, **extra)
    u = C.implant_si('B', 30, 1e13, **kw)
    s = C.implant_si('B', 30, 1e13, split_depths=[600.0, 1100.0], split_factor=6, seed=(7, 8), **kw)
    (yu, wu), (ys, ws) = _lateral(u), _lateral(s)
    assert (ws < 1).sum() > 2000
    for j in (0, 1):
        mu, su = yu[:, j].mean(), yu[:, j].std()
        ms = (ys[:, j] * ws).sum() / ws.sum()
        ss = np.sqrt((ws * (ys[:, j] - ms) ** 2).sum() / ws.sum())
        assert abs(ms - mu) < 6 * su / np.sqrt(len(yu))
        assert abs(ss / su - 1) < 0.05
    assert abs(yu[:, 0].mean()) + abs(yu[:, 1].mean()) > 20.0      # the test has teeth: there is a mean shift
    # the deep entries alone (all of them copies) against the deep ions of the unsplit run
    du, ds = u.FIN[u.FIN[:, 4] == 0, 0] >= 1100.0, s.particles[s.particles[:, 4] == 0, 0] >= 1100.0
    for j in (0, 1):
        e = yu[du, j].std() / np.sqrt(du.sum())
        assert abs((ys[ds, j] * ws[ds]).sum() / ws[ds].sum() - yu[du, j].mean()) < 6 * e


@pytest.mark.parametrize('extra', [dict(dechanneling='interstitial', vacancy_sites='keep'), dict(damage_model='tian1997', amorphous_at=0.95),
                                   dict(cascades=True)])
def test_split_runs_with_other_options_weights_conserved(extra):
    # these combinations are only RUN here (weights conserved, damage present); they were not validated with splitting
    r = C.implant_si('B', 15, 2e15, tilt=0.0, twist=0.0, n_ions=800, depth=5000, oxide=10.0, n_batches=50,
                     split_depths=[1200.0], split_factor=3, **extra)
    assert np.allclose(np.bincount(r.parents, weights=r.weights, minlength=800), 1.0)
    assert r.frenkel.max() > 0


def test_split_run_as_prior_damage_and_bf2():
    kw = dict(tilt=0.0, twist=0.0, n_ions=800, depth=5000, oxide=10.0, n_batches=50, split_depths=[1200.0], split_factor=3)
    a = C.implant_si('B', 15, 2e15, **kw)
    b = C.implant_si('B', 15, 1e15, prior_damage=a, prior_rule='continue', **kw)
    assert np.all(b.frenkel >= a.frenkel - 1e-6)
    m = C.implant_si('BF2', 35, 1e14, bf2_damage='bohmayr', preset='boron_imsil', **dict(kw, split_depths=[600.0]))
    assert m.molecule == 'BF2' and np.allclose(np.bincount(m.parents, weights=m.weights, minlength=800), 1.0)
