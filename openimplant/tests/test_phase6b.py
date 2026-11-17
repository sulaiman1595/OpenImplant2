"""Phase 6b: two-dimensional profile at a mask edge (openimplant/mask2d.py)."""
import numpy as np
import pytest

from openimplant import crystal as C, mask2d as M

INF = np.inf
UE = np.arange(-2000.0, 2001.0, 100.0)
XE = np.arange(0.0, 3011.0, 100.0)


class Ions(object):
    def __init__(self, FIN, dose=1e13, generated=None):
        self.FIN, self.dose = FIN, dose
        self.generated = np.zeros(100) if generated is None else generated


@pytest.fixture(scope='module')
def run():
    return C.implant_si('B', 15.0, 1e13, tilt=7.0, twist=0.0, depth=3000, oxide=10.0, damage=False, n_ions=3200)


def test_required_inputs(run):
    kw = dict(opening=(-INF, 0.0), edge_angle=0.0, mask_thickness=0.0, lateral_edges=UE, depth_edges=XE)
    for k in kw:
        with pytest.raises(ValueError):
            M.mask_edge(run, **{a: b for a, b in kw.items() if a != k})
    with pytest.raises(ValueError):
        M.mask_edge(run, **dict(kw, opening=(0.0, 0.0)))
    with pytest.raises(ValueError):                       # a thickness needs the beam angles
        M.mask_edge(run, **dict(kw, mask_thickness=500.0))
    with pytest.raises(ValueError):                       # the dose of the run cannot be overridden
        M.mask_edge(run, dose=2e13, **kw)


def test_damage_refused_unless_named():
    r = C.implant_si('B', 15.0, 5e14, tilt=7.0, twist=30.0, depth=3000, n_ions=3200)
    kw = dict(opening=(-INF, 0.0), edge_angle=0.0, mask_thickness=0.0, lateral_edges=UE, depth_edges=XE)
    with pytest.raises(ValueError, match='damage'):
        M.mask_edge(r, **kw)
    m = M.mask_edge(r, lateral_damage='uniform', **kw)
    assert m.lateral_damage == 'uniform' and m.conc.max() > 0


def test_split_and_kadm_results_refused():
    r = C.implant_si('B', 15.0, 1e13, n_ions=800, depth=3000, damage=False, split_depths=[800.0], split_factor=2)
    with pytest.raises(ValueError, match='not supported'):
        M.mask_edge(r, opening=(-INF, 0.0), edge_angle=0.0, mask_thickness=0.0, lateral_edges=UE, depth_edges=XE)
    k = C.KadmResult(FIN=np.zeros((10, 5)), dose=1e13)
    with pytest.raises(ValueError, match='not supported'):
        M.mask_edge(k, opening=(-INF, 0.0), edge_angle=0.0, mask_thickness=0.0, lateral_edges=UE, depth_edges=XE)


def test_complementary_masks_give_the_1d_profile(run):
    kw = dict(mask_thickness=0.0, lateral_edges=UE, depth_edges=XE)
    c1, e1, _ = run.concentration(XE, nb=20)
    for ang in (0.0, 45.0, 123.0):
        a = M.mask_edge(run, opening=(-INF, 300.0), edge_angle=ang, **kw)
        b = M.mask_edge(run, opening=(300.0, INF), edge_angle=ang, **kw)
        assert np.allclose(a.conc + b.conc, c1[None, :], rtol=0, atol=1e-10 * c1.max())
    full = M.mask_edge(run, opening=(-INF, INF), edge_angle=0.0, **kw)
    assert np.allclose(full.conc, c1[None, :], rtol=0, atol=1e-10 * c1.max())
    assert np.allclose(full.err, e1[None, :], rtol=1e-9, atol=1e-10 * c1.max())      # same groups as the 1-D profile


def test_dose_is_conserved(run):
    wide = np.arange(-6000.0, 6001.0, 100.0)
    m = M.mask_edge(run, opening=(-500.0, 700.0), edge_angle=30.0, mask_thickness=0.0, lateral_edges=wide, depth_edges=np.array([0.0, 1e6]))
    stopped = np.count_nonzero(run.FIN[:, 4] == 0) / len(run.FIN)
    assert abs(m.lateral_dose.sum() * 100.0 - run.dose * stopped * 1200.0) < 1e-9 * run.dose * 1200.0


def test_orientation_of_the_lateral_axis():
    F = np.zeros((200, 5)); F[:, 0] = 100.0; F[:, 1] = 400.0             # every ion displaced by +400 A along y
    for ang, shift in ((0.0, 400.0), (60.0, 200.0), (90.0, 0.0), (180.0, -400.0)):
        m = M.mask_edge(Ions(F), opening=(-INF, 0.0), edge_angle=ang, mask_thickness=0.0, lateral_edges=np.arange(-1000.0, 1001.0, 100.0),
                        depth_edges=np.array([0.0, 200.0]))
        assert np.allclose(m.lateral_dose, 1e13 * (m.u < shift), rtol=0, atol=1e3)


def test_beam_towards_the_mask_goes_further_under_it(run):
    kw = dict(edge_angle=0.0, mask_thickness=0.0, depth_edges=np.array([0.0, 1e6]))      # twist 0: the beam is tilted towards +u
    to = M.mask_edge(run, opening=(-INF, 0.0), lateral_edges=np.array([0.0, 5000.0]), **kw)
    aw = M.mask_edge(run, opening=(0.0, INF), lateral_edges=np.array([-5000.0, 0.0]), **kw)
    assert to.lateral_dose[0] > 1.5 * aw.lateral_dose[0]


def test_shadow_of_a_thick_mask(run):
    kw = dict(edge_angle=0.0, lateral_edges=UE, depth_edges=XE)
    s = 1000.0 * np.tan(np.deg2rad(7.0))
    a = M.mask_edge(run, opening=(-500.0, 800.0), mask_thickness=1000.0, tilt=7.0, twist=0.0, **kw)
    b = M.mask_edge(run, opening=(-500.0 + s, 800.0), mask_thickness=0.0, **kw)
    assert a.opening == (-500.0 + s, 800.0) and np.array_equal(a.conc, b.conc)
    c = M.mask_edge(run, opening=(-500.0, 800.0), mask_thickness=1000.0, tilt=7.0, twist=90.0, edge_angle=0.0, lateral_edges=UE, depth_edges=XE)
    assert abs(c.opening[0] + 500.0) < 1e-9 and abs(c.opening[1] - 800.0) < 1e-9      # beam tilted along the edge: no shadow
    closed = M.mask_edge(run, opening=(0.0, 100.0), mask_thickness=1000.0, tilt=7.0, twist=0.0, **kw)
    assert closed.conc.max() == 0.0                                                   # the opening lies wholly in the shadow


def test_reach_and_other_engines(run):
    m = M.mask_edge(run, opening=(-INF, 0.0), edge_angle=0.0, mask_thickness=0.0, lateral_edges=UE, depth_edges=XE, nb=8)
    v, e = m.reach(0.01 * m.conc.max(), 0.0, 1)
    assert 0.0 < v < 1500.0 and e >= 0.0
    assert m.reach(10.0 * m.conc.max(), 0.0, 1)[0] == -np.inf
    r = C.simulate_si('B', 15.0, tilt=7.0, twist=0.0, n_ions=800, thickness=3000.0)
    with pytest.raises(ValueError, match='dose'):
        M.mask_edge(r, opening=(-INF, 0.0), edge_angle=0.0, mask_thickness=0.0, lateral_edges=UE, depth_edges=XE)
    m2 = M.mask_edge(r, opening=(-INF, 0.0), edge_angle=0.0, mask_thickness=0.0, lateral_edges=UE, depth_edges=XE, dose=1e13)
    assert m2.conc.max() > 0
