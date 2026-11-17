"""Phase 7d: progress of a run (criteria 2, 3, 4, 6 of validation/phase7d/METRIC.md)."""
import json
import os

import numpy as np
import pytest

from openimplant import __main__ as M
from openimplant import progress

CRYSTAL = ['crystal', 'B', '15', '5e14', '--depth', '3000', '--tilt', '7', '--twist', '30', '--oxide', '10', '-n', '1600', '--steps', '100',
           '--preset', 'boron_imsil']
CASES = {'damage_oxide': CRYSTAL,
         'no_damage': ['crystal', 'B', '10', '1e13', '--depth', '3000', '--no-damage', '-n', '1600', '--steps', '50', '--preset', 'boron_imsil'],
         'amorphous_bf2': ['amorphous', 'BF2', '30', '1e14', '--substrate', 'Si', '--layer', 'SiO2,50', '--tilt', '7', '-n', '2000', '--seed', '3', '4']}


def strip(o):
    """without the run times"""
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k != 'seconds'}
    return [strip(v) for v in o] if isinstance(o, list) else o


def run(args, out, capsys, monkeypatch, prog=None):
    if prog is None:
        monkeypatch.delenv(progress.ENV, raising=False)
    else:
        monkeypatch.setenv(progress.ENV, prog)
    capsys.readouterr()
    M.main(args + ['-o', out])
    return capsys.readouterr().out.replace(out, 'OUT')


def same(a, b):
    assert sorted(os.listdir(a)) == sorted(os.listdir(b))
    for f in os.listdir(a):
        fa, fb = os.path.join(a, f), os.path.join(b, f)
        if f == 'summary.json':
            assert strip(json.load(open(fa))) == strip(json.load(open(fb)))
        elif f.endswith('.npz'):
            p, q = np.load(fa), np.load(fb)
            assert sorted(p.files) == sorted(q.files) and all(np.array_equal(p[k], q[k]) for k in p.files)
        else:
            assert open(fa, 'rb').read() == open(fb, 'rb').read(), f


def lines(path):
    return [json.loads(q) for q in open(path).read().splitlines()]


def drop_time(t):
    import re
    return re.sub(r'in [0-9.]+ s', 'in N s', t)


@pytest.mark.parametrize('case', sorted(CASES))
def test_results_do_not_depend_on_the_variable(case, tmp_path, capsys, monkeypatch):
    a, b, pf = str(tmp_path / 'a'), str(tmp_path / 'b'), str(tmp_path / 'progress.log')
    ta = run(CASES[case], a, capsys, monkeypatch)
    tb = run(CASES[case], b, capsys, monkeypatch, pf)
    assert not os.path.exists(str(tmp_path / 'a' / 'progress.log'))
    same(a, b)
    assert drop_time(ta) == drop_time(tb)
    rec = lines(pf)
    if case == 'amorphous_bf2':          # tcad.run: the pilot runs of all species first, then the runs themselves
        assert [(r['stage'], r['k'], r['m'], r['symbol']) for r in rec] == [('pilot', 1, 2, 'B'), ('pilot', 2, 2, 'F'), ('species', 1, 2, 'B'), ('species', 2, 2, 'F')]
    else:
        n = int(CASES[case][CASES[case].index('--steps') + 1])
        assert [r['done'] for r in rec] == list(range(1, n + 1)) and all(r['total'] == n for r in rec)
        assert all(q['t'] >= p['t'] for p, q in zip(rec, rec[1:]))


def test_second_implant_and_a_file_that_cannot_be_written(tmp_path, capsys, monkeypatch):
    first = str(tmp_path / 'first')
    run(CRYSTAL, first, capsys, monkeypatch)
    second = ['crystal', 'As', '30', '1e14', '--depth', '3000', '--tilt', '0', '--twist', '0', '--oxide', '10', '-n', '1600', '--steps', '100',
              '--preset', 'arsenic_weak', '--seed', '5', '6', '--prior-damage', first, '--prior-rule', 'continue']
    a, b, c = str(tmp_path / 'a'), str(tmp_path / 'b'), str(tmp_path / 'c')
    run(second, a, capsys, monkeypatch)
    pf = str(tmp_path / 'p.log')
    run(second, b, capsys, monkeypatch, pf)
    same(a, b)
    assert [r['done'] for r in lines(pf)] == list(range(1, 101))
    bad = str(tmp_path / 'no_such_folder' / 'p.log')              # cannot be written: the run goes on, same results
    run(second, c, capsys, monkeypatch, bad)
    same(a, c)
    assert not os.path.exists(bad)


def test_a_given_width_has_no_pilot_stage(tmp_path, capsys, monkeypatch):
    pf = str(tmp_path / 'p.log')
    run(['amorphous', 'As', '50', '1e14', '--substrate', 'Si', '--width', '3000', '-n', '500'], str(tmp_path / 'o'), capsys, monkeypatch, pf)
    assert [(r['stage'], r['k'], r['m'], r['symbol']) for r in lines(pf)] == [('species', 1, 1, 'As')]


def test_writers_do_nothing_without_the_variable(monkeypatch):
    monkeypatch.delenv(progress.ENV, raising=False)
    assert progress.step_writer() is None and progress.stage_writer() is None
    monkeypatch.setenv(progress.ENV, '')
    assert progress.step_writer() is None and progress.stage_writer() is None


def test_reading_known_answers(tmp_path):
    f = str(tmp_path / 'p.log')
    assert progress.read(f) is None                                # no file
    open(f, 'w').write('')
    assert progress.read(f) is None                                # empty
    step = lambda d, t: json.dumps({'done': d, 'total': 400, 't': t}) + '\n'
    # step 1 took 30 s (compilation), the steps after it 0.5 s each
    open(f, 'w').write(step(1, 1030.0))
    assert progress.read(f) == {'kind': 'steps', 'done': 1, 'total': 400, 'seconds_left': None}
    open(f, 'w').write(step(1, 1030.0) + step(2, 1030.5))
    assert progress.read(f) == {'kind': 'steps', 'done': 2, 'total': 400, 'seconds_left': None}        # too early for an estimate
    open(f, 'w').write(''.join(step(d, 1030.0 + 0.5 * (d - 1)) for d in range(1, 101)))
    r = progress.read(f)
    assert (r['done'], r['total']) == (100, 400) and abs(r['seconds_left'] - 150.0) < 1e-6      # 300 steps x 0.5 s, the 30 s not counted
    open(f, 'a').write('{"done": 101, "tot')                        # a line being written: ignored
    assert progress.read(f)['done'] == 100
    open(f, 'w').write('rubbish\n[1, 2]\n' + step(5, 3.0) + 'more rubbish\n')
    assert progress.read(f) == {'kind': 'steps', 'done': 5, 'total': 400, 'seconds_left': None}        # one usable line: no estimate
    open(f, 'w').write(''.join(step(d, 10.0) for d in range(1, 401)))
    assert progress.read(f) == {'kind': 'steps', 'done': 400, 'total': 400, 'seconds_left': 0.0}
    open(f, 'w').write(json.dumps({'stage': 'pilot', 'k': 1, 'm': 2, 'symbol': 'B', 't': 1.0}) + '\n' + json.dumps({'stage': 'species', 'k': 2, 'm': 2, 'symbol': 'F', 't': 9.0}) + '\n')
    assert progress.read(f) == {'kind': 'stage', 'stage': 'species', 'k': 2, 'm': 2, 'symbol': 'F'}     # no fraction, no time left
    open(f, 'w').write('{"done": "x", "total": 3, "t": 1}\n')
    assert progress.read(f) is None
