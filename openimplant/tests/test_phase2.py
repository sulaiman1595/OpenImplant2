import numpy as np
import openimplant as oi
from openimplant import tcad, engine
from openimplant.validation import cases


def test_default_direction_is_trims():
    d = engine.beam_directions(3, 7.0)
    a = 7.0 * 3.1415926 / 180.0
    assert np.array_equal(d[0], [np.cos(a), np.sin(a), 0.0, np.sin(a)])


def test_twist_rotates_direction():
    d = engine.beam_directions(1, 30.0, 90.0)[0]
    assert abs(d[1]) < 1e-9 and abs(d[2] - np.sin(np.deg2rad(30.0))) < 1e-7 and abs(np.linalg.norm(d[:3]) - 1) < 1e-12


def test_bf2_split():
    me = tcad.molecule_energies('BF2', 65.0)
    assert me['F'][0] == 2 and abs(me['B'][1] + 2 * me['F'][1] - 65.0) < 1e-9


def test_pearson_reproduces_moments():
    xs = np.linspace(-500, 2500, 300001)
    f, info = tcad.pearson(400.0, 140.0, 0.47, 3.1, xs)
    assert info['type'] == 'I'
    rp = np.trapezoid(xs * f, xs); d = xs - rp; s = np.sqrt(np.trapezoid(d ** 2 * f, xs))
    assert abs(rp - 400) < 0.1 and abs(s - 140) < 0.1
    assert abs(np.trapezoid(d ** 3 * f, xs) / s ** 3 - 0.47) < 1e-3
    assert abs(np.trapezoid(d ** 4 * f, xs) / s ** 4 - 3.1) < 1e-3


def test_dose_integral():
    r = tcad.run(['Si'], tcad.Implant('B', 10, 1e14), n_ions=4000, width=2000)
    x, C, e = r.concentration('B')
    w = np.diff(r.edges()) * 1e-8
    sf = r.components[0].moments()['stopped_fraction'][0]
    assert abs((C * w).sum() - 1e14 * sf) < 1e-6 * 1e14
