"""Phase 7c: amorphous runs in the page (criterion 7 of validation/phase7c/METRIC.md)."""
import json
import os

import pytest

from openimplant import __main__ as M
from openimplant import webui
from openimplant.__main__ import build_parser
from openimplant.tests.test_phase7 import FORM, call, wait

AFORM = dict(target='amorphous', a_ion='B', a_kev='15', a_dose='1e13', a_substrate='Si', a_mat1='SiO2', a_w1='100', a_mat2='', a_w2='',
             a_tilt='7', a_twist='30', a_ions='2000', a_calc='1', a_width='', a_bins='200', a_seed1='0', a_seed2='0', a_threads='')


@pytest.fixture(scope='module')
def server(tmp_path_factory):
    runs = str(tmp_path_factory.mktemp('ui_runs'))
    srv, token, th, url = webui.serve(port=0, runs_dir=runs, open_browser=False)
    yield srv, token, url, runs
    srv.jobs.cancel()
    srv.shutdown()


def test_amorphous_arguments_are_checked(tmp_path):
    a = webui.build_args(AFORM, str(tmp_path))
    ns = build_parser().parse_args(a + ['-o', 'x'])
    assert ns.cmd == 'amorphous' and (ns.ion, ns.kev, ns.dose, ns.substrate, ns.layer) == ('B', 15.0, 1e13, 'Si', ['SiO2,100'])
    assert (ns.tilt, ns.twist, ns.ions, ns.calc, ns.width, ns.seed) == (7.0, 30.0, 2000, 1, None, [0, 0])
    b = webui.build_args(dict(AFORM, a_ion='BF2', a_tilt='-7', a_width='5000', a_mat2='Si3N4', a_w2='50.5', a_calc='2', a_seed1='-1'), str(tmp_path))
    ns = build_parser().parse_args(b + ['-o', 'x'])
    assert ns.ion == 'BF2' and ns.tilt == -7.0 and ns.width == 5000.0 and ns.layer == ['SiO2,100', 'Si3N4,50.5'] and ns.calc == 2 and ns.seed == [-1, 0]
    for bad in (dict(a_ion='B; x'), dict(a_kev=''), dict(a_dose='-1'), dict(a_substrate=''), dict(a_substrate='Si --out=x'), dict(a_substrate='../x'),
                dict(a_mat1='SiO2,5'), dict(a_w1=''), dict(a_w1='-100'), dict(a_mat1='', a_w1='100'), dict(a_calc='3'), dict(a_calc='1 --x'),
                dict(a_ions='1.5'), dict(a_width='0'), dict(a_seed1='x'), dict(a_tilt='nan'), dict(a_bins='0')):
        with pytest.raises(webui.FormError):
            webui.build_args(dict(AFORM, **bad), str(tmp_path))
    assert webui.build_args(FORM, str(tmp_path))[0] == 'crystal'           # the crystal form is not touched by the new choice


def test_amorphous_defaults_shown_are_the_parser_defaults():
    d = webui.amorphous_defaults()
    a = vars(build_parser().parse_args(['amorphous', 'B', '1', '1', '--substrate', 'Si']))
    assert d == {k: a[k] for k in ('tilt', 'twist', 'calc', 'ions', 'bins', 'seed')}
    for k in ('a_ion', 'a_kev', 'a_dose', 'a_substrate', 'a_mat1', 'a_w1', 'a_width'):      # nothing else is pre-filled
        assert 'id="%s" value' % k not in webui.PAGE
    assert '<option value="crystal">' in webui.PAGE.split('id="target"')[1][:60]           # the page opens on the crystal form, as before


def test_page_run_equals_terminal_run_and_is_listed_as_amorphous(server, tmp_path, capsys):
    srv, token, url, runs = server
    st, body = call(url, '/api/run', token, AFORM)
    assert st == 200
    name = json.loads(body)['name']
    assert name.endswith('_amorphous') and wait(url, token, name)['state'] == 'done'
    d = str(tmp_path / 't')
    M.main(webui.build_args(AFORM, runs) + ['-o', d])
    for f in ('profile.csv', 'vacancies.csv'):
        assert open(os.path.join(runs, name, f), 'rb').read() == open(os.path.join(d, f), 'rb').read()
    p, q = json.load(open(os.path.join(runs, name, 'summary.json'))), json.load(open(os.path.join(d, 'summary.json')))
    for s in (p, q):
        s.pop('seconds')
        for c in s['species']:
            c.pop('seconds')
    assert p == q
    row = [r for r in json.loads(call(url, '/api/runs', token)[1])['runs'] if r['name'] == name][0]
    assert row['kind'] == 'amorphous' and row['has_ions'] is False and row['has_damage'] is False
    r = json.loads(call(url, '/api/result?name=' + name, token)[1])
    assert r['summary']['kind'] == 'amorphous' and len(r['profile']['B_cm3']) == 200 and max(r['profile']['B_cm3']) > 0
    assert len(r['profile']['B_stderr_cm3']) == 200 and 'amorphous' in r['command']
    st, body = call(url, '/api/map', token, dict(run=name, open_from='-inf', open_to='0', edge_angle='0', mask_thickness='0', lat_from='-500',
                                                 lat_to='500', lat_bin='100', dep_from='0', dep_to='2000', dep_bin='100'))
    assert st == 400                                                        # no map from an amorphous run
    assert 'made from silicon-crystal runs only' in webui.PAGE


def test_refused_material_is_shown_with_the_programs_sentence(server):
    srv, token, url, runs = server
    name = json.loads(call(url, '/api/run', token, dict(AFORM, a_substrate='SiO3'))[1])['name']
    s = wait(url, token, name)
    assert s['state'] == 'failed' and 'give the density' in s['message'] and 'Traceback' not in s['message']


def test_a_crystal_run_still_works_next_to_it(server):
    srv, token, url, runs = server
    name = json.loads(call(url, '/api/run', token, FORM)[1])['name']
    assert wait(url, token, name)['state'] == 'done'
    row = [r for r in json.loads(call(url, '/api/runs', token)[1])['runs'] if r['name'] == name][0]
    assert row['kind'] == 'crystal'
    r = json.loads(call(url, '/api/result?name=' + name, token)[1])
    assert set(r['profile']) == {'depth_A', 'concentration_cm3', 'stderr_cm3', 'ions_in_or_beyond_bin'} and max(r['profile']['concentration_cm3']) > 0
