"""Phase 7b: crystal --save-ions, the mask-edge command, the map in the page (criteria: validation/phase7b/METRIC.md)."""
import json
import os

import numpy as np
import pytest

from openimplant import __main__ as M
from openimplant import crystal as C
from openimplant import mask2d

BASE = ['crystal', 'B', '15', '1e13', '--depth', '3000', '--tilt', '7', '--twist', '30', '--oxide', '10', '-n', '3200', '--no-damage',
        '--preset', 'boron_imsil', '--seed', '3', '4']
DAMAGED = ['crystal', 'B', '15', '5e14', '--depth', '3000', '--tilt', '7', '--twist', '30', '--oxide', '10', '-n', '3200', '--preset', 'boron_imsil']
GRID = ['--lateral=-1500,1500,100', '--depth=0,3000,100']


def run(args):
    M.main(args)


def files(d):
    return {f: open(os.path.join(d, f), 'rb').read() for f in sorted(os.listdir(d))}


def test_save_ions_adds_one_file_and_changes_nothing_else(tmp_path, capsys):
    a, b = str(tmp_path / 'a'), str(tmp_path / 'b')
    run(DAMAGED + ['-o', a])
    ta = capsys.readouterr().out
    run(DAMAGED + ['-o', b, '--save-ions'])
    tb = capsys.readouterr().out
    fa, fb = files(a), files(b)
    assert sorted(fa) == ['damage.csv', 'damage.npz', 'profile.csv', 'summary.json']
    assert sorted(fb) == sorted(list(fa) + ['ions.npz'])
    for f in ('profile.csv', 'damage.csv'):
        assert fa[f] == fb[f]
    sa, sb = json.loads(fa['summary.json']), json.loads(fb['summary.json'])
    sa.pop('seconds'), sb.pop('seconds')
    assert sa == sb
    p, q = np.load(os.path.join(a, 'damage.npz')), np.load(os.path.join(b, 'damage.npz'))
    assert sorted(p.files) == sorted(q.files) and all(np.array_equal(p[k], q[k]) for k in p.files)
    la, lb = ta.strip().splitlines(), tb.strip().splitlines()
    assert len(lb) == len(la) + 1 and 'ions.npz' in lb[-1]
    assert [l for l in la[1:-1]] == [l for l in lb[1:-2]]              # first line holds the time, the last ones the folder


def test_stale_ions_file_is_removed(tmp_path, capsys):
    d = str(tmp_path / 'r')
    run(BASE + ['-o', d, '--save-ions'])
    assert os.path.exists(os.path.join(d, 'ions.npz'))
    run(['mask-edge', d, '--opening=0,inf', '--edge-angle', '0', '--mask-thickness', '0'] + GRID)
    assert os.path.exists(os.path.join(d, 'mask2d.json'))
    run(BASE + ['-o', d])
    assert not os.path.exists(os.path.join(d, 'ions.npz'))
    assert not [f for f in os.listdir(d) if f.startswith('mask2d')]      # a map of the earlier run would not belong to the new one either


def _python_result(wafer=None, flat=None, tilt=7.0, twist=30.0):
    kw = {'preset': 'boron_imsil'}
    if wafer:
        kw['wafer'], kw['flat'] = wafer, flat
    return C.implant_si('B', 15.0, 1e13, tilt=tilt, twist=twist, n_ions=3200, depth=3000.0, oxide=10.0, damage=False, n_batches=400,
                        threads=None, divergence=0.0, divergence_model='gaussian', seed=(3, 4), **kw)


def _same(d, m):
    z = np.load(os.path.join(d, 'mask2d.npz'))
    for k in ('conc', 'err', 'lateral_dose', 'lateral_dose_err', 'lateral_edges', 'depth_edges'):
        assert np.array_equal(z[k], getattr(m, k)), k
    assert np.array_equal(z['opening'], np.array(m.opening))
    assert z['conc'].max() > 0


def test_command_equals_python_bit_for_bit_100_wafer_thick_mask(tmp_path, capsys):
    d = str(tmp_path / 'r')
    run(BASE + ['-o', d, '--save-ions'])
    run(['mask-edge', d, '--opening=-400,600', '--edge-angle', '20', '--mask-thickness', '2000', '--level', '1e16'] + GRID)
    r = _python_result()
    ue, xe = -1500 + 100.0 * np.arange(31), 100.0 * np.arange(31)
    m = mask2d.mask_edge(r, opening=(-400, 600), edge_angle=20, mask_thickness=2000, lateral_edges=ue, depth_edges=xe, tilt=7, twist=30)
    _same(d, m)
    assert m.opening != (-400.0, 600.0)                              # the shadow is there, so tilt / twist did come from the run
    js = json.load(open(os.path.join(d, 'mask2d.json')))
    assert js['opening_after_shadow_A'] == [m.opening[0], m.opening[1]] and js['tilt_deg'] == 7 and js['twist_deg'] == 30
    v, e = m.reach(1e16, 600.0, 1)
    q = js['reach']['under_the_mask_above_B']
    assert q['reach_A'] == v and 'caution' in js['reach'] and any('other simulations only' in t for t in js['notes'])
    assert 'caution' in capsys.readouterr().out
    rows = open(os.path.join(d, 'mask2d.csv')).read().splitlines()
    assert rows[0] == 'lateral_A,depth_A,concentration_cm3,stderr_cm3' and len(rows) == 1 + 30 * 30


def test_command_equals_python_bit_for_bit_110_wafer(tmp_path, capsys):
    d = str(tmp_path / 'r')
    run(BASE + ['-o', d, '--save-ions', '--wafer', '110', '--flat', '0,0,1'])
    run(['mask-edge', d, '--opening=-inf,0', '--edge-angle', '90', '--mask-thickness', '0', '-o', str(tmp_path / 'm')] + GRID)
    r = _python_result(wafer='110', flat=(0.0, 0.0, 1.0))
    ue, xe = -1500 + 100.0 * np.arange(31), 100.0 * np.arange(31)
    m = mask2d.mask_edge(r, opening=(-np.inf, 0), edge_angle=90, mask_thickness=0, lateral_edges=ue, depth_edges=xe)
    _same(str(tmp_path / 'm'), m)
    js = json.load(open(str(tmp_path / 'm' / 'mask2d.json')))          # valid JSON for a browser: no Infinity in it
    assert js['opening_A'] == [None, 0.0] and 'Infinity' not in open(str(tmp_path / 'm' / 'mask2d.json')).read()
    assert not os.path.exists(os.path.join(d, 'mask2d.json'))


def test_damaged_run_from_disk_is_still_refused(tmp_path, capsys):
    d = str(tmp_path / 'r')
    run(DAMAGED + ['-o', d, '--save-ions'])
    assert np.load(os.path.join(d, 'ions.npz'))['generated'].any()
    args = ['mask-edge', d, '--opening=0,inf', '--edge-angle', '0', '--mask-thickness', '0'] + GRID
    with pytest.raises(SystemExit) as e:
        run(args)
    assert 'accumulated damage' in str(e.value) and "lateral_damage='uniform'" in str(e.value)
    assert not os.path.exists(os.path.join(d, 'mask2d.json'))
    run(args + ['--lateral-damage', 'uniform'])
    js = json.load(open(os.path.join(d, 'mask2d.json')))
    assert js['lateral_damage'] == 'uniform' and any('not validated' in t for t in js['notes'])


def test_nothing_assumed_and_plain_refusals(tmp_path, capsys):
    d = str(tmp_path / 'r')
    run(BASE + ['-o', d])                                             # no --save-ions
    full = ['--opening=0,inf', '--edge-angle', '0', '--mask-thickness', '0'] + GRID
    with pytest.raises(SystemExit) as e:
        run(['mask-edge', d] + full)
    assert 'did not keep its ion positions' in str(e.value) and '--save-ions' in str(e.value)
    with pytest.raises(SystemExit) as e:
        run(['mask-edge', str(tmp_path / 'nothing')] + full)
    assert 'no summary.json' in str(e.value)
    run(BASE + ['-o', d, '--save-ions'])
    for i in range(5):                                               # each of the five required inputs left out in turn
        parts = [['--opening=0,inf'], ['--edge-angle', '0'], ['--mask-thickness', '0'], [GRID[0]], [GRID[1]]]
        args = [x for j, p in enumerate(parts) if j != i for x in p]
        with pytest.raises(SystemExit):
            run(['mask-edge', d] + args)
    capsys.readouterr()
    for extra in (['--tilt', '7'], ['--twist', '0'], ['--dose', '1e13']):   # cannot be typed again
        with pytest.raises(SystemExit):
            run(['mask-edge', d] + full + extra)
    capsys.readouterr()
    for bad in ('--opening=0', '--opening=nan,5', '--opening=a,b', '--opening=5,1'):
        with pytest.raises(SystemExit):
            run(['mask-edge', d, bad, '--edge-angle', '0', '--mask-thickness', '0'] + GRID)
    for bad in ('--lateral=0,100', '--lateral=0,100,0', '--lateral=100,0,10', '--lateral=0,105,10', '--lateral=0,inf,10', '--lateral=0,1e9,1'):
        with pytest.raises(SystemExit):
            run(['mask-edge', d, '--opening=0,inf', '--edge-angle', '0', '--mask-thickness', '0', bad, GRID[1]])
    with pytest.raises(SystemExit):
        run(['mask-edge', d, '--level', '-1'] + full)
    assert not os.path.exists(os.path.join(d, 'mask2d.json'))
    s = json.load(open(os.path.join(d, 'summary.json')))              # an ions.npz that belongs to another run
    s['seed'] = [9, 9]
    json.dump(s, open(os.path.join(d, 'summary.json'), 'w'))
    with pytest.raises(SystemExit) as e:
        run(['mask-edge', d] + full)
    assert 'not from the same run' in str(e.value)


def test_grid_edges():
    assert np.array_equal(M.grid_edges('--lateral', '-100,100,50'), np.array([-100.0, -50.0, 0.0, 50.0, 100.0]))
