"""Phase 7c: the command `amorphous` = openimplant.tcad.run (criteria: validation/phase7c/METRIC.md)."""
import inspect
import json
import os

import numpy as np
import pytest

from openimplant import __main__ as M
from openimplant import tcad

CASES = [   # (command-line arguments, structure, Implant arguments, tcad.run arguments)
    (['B', '15', '1e13', '--substrate', 'Si', '--layer', 'SiO2,100', '--tilt', '7', '--twist', '30', '-n', '2000', '--seed', '3', '4'],
     [('SiO2', 100.0), 'Si'], dict(species='B', energy_kev=15.0, dose=1e13, tilt=7.0, twist=30.0), dict(n_ions=2000, seed=(3, 4))),
    (['BF2', '65', '1e15', '--substrate', 'Si', '--layer', 'SiO2,20', '--tilt', '7', '-n', '2000'],
     [('SiO2', 20.0), 'Si'], dict(species='BF2', energy_kev=65.0, dose=1e15, tilt=7.0), dict(n_ions=2000)),
    (['As', '10', '5e14', '--substrate', 'Si', '--calc', '2', '-n', '400', '--width', '600', '--divergence', '0.5', '--bins', '50'],
     ['Si'], dict(species='As', energy_kev=10.0, dose=5e14, divergence=0.5), dict(n_ions=400, calc=2, width=600.0)),
]


@pytest.mark.parametrize('k', range(len(CASES)))
def test_command_equals_tcad_run_exactly(k, tmp_path, capsys):
    args, st, imp, kw = CASES[k]
    d = str(tmp_path / 'r')
    M.main(['amorphous'] + args + ['-o', d])
    r = tcad.run(st, tcad.Implant(**imp), **kw)
    s = json.load(open(os.path.join(d, 'summary.json')))
    assert s['kind'] == 'amorphous' and s['substrate_width_A'] == r.width and len(s['species']) == len(r.components)
    assert s['substrate_width_given'] is ('width' in kw)
    for q, c in zip(s['species'], r.components):
        assert q['symbol'] == c.symbol and q['energy_keV_per_atom'] == c.energy_kev and q['dose_cm2'] == c.dose and q['atoms_per_ion'] == c.atoms
        m = c.moments()
        assert set(q['moments']) == set(m)
        for name, (v, e) in m.items():                                  # ==, not approximately
            assert q['moments'][name]['value'] == float(v) and q['moments'][name]['stderr'] == float(e), name
    nb = 50 if '--bins' in args else 200
    edges = r.edges(nb)
    rows = open(os.path.join(d, 'profile.csv')).read().splitlines()
    assert rows[0] == 'depth_A,' + ','.join('%s_cm3,%s_stderr_cm3' % (x, x) for x in r.species()) and len(rows) == nb + 1
    cols = [0.5 * (edges[1:] + edges[:-1])]
    for x in r.species():
        _, c, e = r.concentration(x, edges)
        cols += [c, e]
    assert rows[1:] == [','.join('%.6g' % v for v in row) for row in np.array(cols).T]
    assert max(cols[1]) > 0
    dv, v, e = r.vacancies()
    assert open(os.path.join(d, 'vacancies.csv')).read().splitlines()[1:] == ['%.6g,%.6g,%.6g' % row for row in zip(dv, v, e)]
    ti = r.components[0].result.target.ti                                # what was used is what is reported
    assert [(a['symbol'], a['displacement_eV'], a['lattice_binding_eV'], a['surface_binding_eV']) for a in s['target_atoms']] == \
        [(el.symbol, float(x), float(y), float(z)) for el, x, y, z in zip(ti.elements, ti.ed, ti.lattice, ti.surface)]
    assert [(l['name'], l['density_g_cm3']) for l in s['layers']] == [(l.name, float(l.density)) for l in ti.layers]
    text = ' '.join(s['notes'])
    assert 'no channeling' in text and 'lunasrim.api' in text and 'densities in use' in text
    assert ('as given' in text) is ('width' in kw) and ('pilot run' in text) is ('width' not in kw)
    out = capsys.readouterr().out
    assert all(('note: ' + t) in out for t in s['notes'])


def test_defaults_are_those_of_tcad():
    a = M.build_parser().parse_args(['amorphous', 'B', '1', '1', '--substrate', 'Si'])
    pi = inspect.signature(tcad.Implant.__init__).parameters
    pr = inspect.signature(tcad.run).parameters
    assert (a.tilt, a.twist, a.divergence) == (pi['tilt'].default, pi['twist'].default, pi['divergence'].default)
    assert (a.ions, a.calc, a.width, tuple(a.seed), a.threads) == (pr['n_ions'].default, pr['calc'].default, pr['width'].default, pr['seed'].default, pr['threads'].default)
    assert a.bins == inspect.signature(tcad.ImplantResult.edges).parameters['nbins'].default


def test_notes_for_other_materials_and_transmission(tmp_path, capsys):
    d = str(tmp_path / 'r')
    M.main(['amorphous', 'B', '30', '1e13', '--substrate', 'GaAs', '-n', '400', '--width', '300', '-o', d])
    s = json.load(open(os.path.join(d, 'summary.json')))
    text = ' '.join(s['notes'])
    assert 'not compared with the reference in Gate 1: GaAs' in text
    assert 'left through the back' in text and s['species'][0]['moments']['transmitted_fraction']['value'] > 0.001
    assert 'WARNING' in capsys.readouterr().out
    M.main(['amorphous', 'B', '15', '1e13', '--substrate', 'Si', '-n', '400', '-o', d])
    assert 'not compared' not in ' '.join(json.load(open(os.path.join(d, 'summary.json')))['notes'])


def test_monolayer_mode_runs_and_zero_surface_binding_is_explained(tmp_path, capsys):
    d = str(tmp_path / 'r')
    M.main(['amorphous', 'Ar', '1', '1e15', '--substrate', 'SiO2', '--calc', '3', '-n', '400', '--width', '300', '-o', d])
    s = json.load(open(os.path.join(d, 'summary.json')))
    assert s['calculation_type'] == 3 and s['species'][0]['moments']['stopped_fraction']['value'] > 0.5
    assert [a['surface_binding_eV'] for a in s['target_atoms'] if a['symbol'] == 'O'] == [0.0]
    assert 'replaced by 4 eV' in ' '.join(s['notes']) and len(open(os.path.join(d, 'vacancies.csv')).read().splitlines()) == 101


def test_refusals_in_plain_sentences(tmp_path, capsys):
    d = str(tmp_path / 'r')
    base = ['amorphous', 'B', '15', '1e13', '-o', d]
    for extra, word in ((['--substrate', 'SiO3'], 'density'), (['--substrate', 'Qq'], 'Qq'), (['--substrate', 'Si', '--layer', 'SiO2'], 'THICKNESS'),
                        (['--substrate', 'Si', '--layer', 'SiO2,-5'], 'larger than 0'), (['--substrate', 'Si', '--layer', 'SiO2,abc'], 'number'),
                        (['--substrate', 'Si', '--width', '0'], 'width'), (['--substrate', 'Si', '-n', '5'], 'at least 20')):
        with pytest.raises(SystemExit) as e:
            M.main(base + extra)
        assert word in str(e.value) and 'Traceback' not in str(e.value)
    with pytest.raises(SystemExit) as e:
        M.main(['amorphous', 'Xx', '15', '1e13', '--substrate', 'Si', '-o', d])
    assert 'unknown ion' in str(e.value)
    for extra in ([], ['--substrate', 'Si', '--calc', '4']):                # no substrate; a wrong calculation type
        with pytest.raises(SystemExit):
            M.main(base + extra)
    capsys.readouterr()
    assert not os.path.exists(os.path.join(d, 'summary.json'))


def test_files_of_a_crystal_run_do_not_stay(tmp_path, capsys):
    d = str(tmp_path / 'r')
    M.main(['crystal', 'B', '15', '5e14', '--depth', '3000', '-n', '3200', '--preset', 'boron_imsil', '--save-ions', '-o', d])
    M.main(['mask-edge', d, '--opening=0,inf', '--edge-angle', '0', '--mask-thickness', '0', '--lateral=-500,500,100', '--depth=0,3000,100',
            '--lateral-damage', 'uniform'])
    assert {'damage.npz', 'ions.npz', 'mask2d.npz', 'damage.csv'} <= set(os.listdir(d))
    M.main(['amorphous', 'B', '15', '5e14', '--substrate', 'Si', '-n', '400', '-o', d])
    assert sorted(os.listdir(d)) == ['profile.csv', 'summary.json', 'vacancies.csv']
    with pytest.raises(SystemExit) as e:                                   # and the crystal-only commands say so plainly
        M.main(['mask-edge', d, '--opening=0,inf', '--edge-angle', '0', '--mask-thickness', '0', '--lateral=-500,500,100', '--depth=0,3000,100'])
    assert 'did not keep its ion positions' in str(e.value)
