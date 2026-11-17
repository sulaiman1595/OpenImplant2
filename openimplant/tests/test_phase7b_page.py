"""Phase 7b: the mask-edge map in the page (criterion 8 of validation/phase7b/METRIC.md)."""
import json
import os

import numpy as np
import pytest

from openimplant import webui
from openimplant.__main__ import build_parser
from openimplant.tests.test_phase7 import FORM, call, wait

MAP = dict(open_from='-inf', open_to='0', edge_angle='0', mask_thickness='0', lat_from='-1500', lat_to='1500', lat_bin='100',
           dep_from='0', dep_to='3000', dep_bin='100', lateral_damage='', level='1e16')


@pytest.fixture(scope='module')
def server(tmp_path_factory):
    runs = str(tmp_path_factory.mktemp('ui_runs'))
    srv, token, th, url = webui.serve(port=0, runs_dir=runs, open_browser=False)
    yield srv, token, url, runs
    srv.jobs.cancel()
    srv.shutdown()


def test_box_is_unticked_and_passed_only_when_ticked(tmp_path):
    assert '<input type="checkbox" id="save_ions">' in webui.PAGE          # no "checked": the page starts with the program's default
    assert '--save-ions' not in webui.build_args(FORM, str(tmp_path))
    a = webui.build_args(dict(FORM, save_ions=True), str(tmp_path))
    assert build_parser().parse_args(a + ['-o', 'x']).save_ions is True
    for k in MAP:                                                          # the map form is not pre-filled
        assert 'id="m_%s" value' not in webui.PAGE
    assert 'other simulations only' not in webui.PAGE                       # that sentence comes from the program, not from the page


def test_map_arguments_are_checked(tmp_path):
    runs = str(tmp_path)
    os.makedirs(os.path.join(runs, 'r1'))
    open(os.path.join(runs, 'r1', 'summary.json'), 'w').write('{}')
    form = dict(MAP, run='r1')
    a = webui.build_map_args(form, runs)
    ns = build_parser().parse_args(a)                                      # every value reaches the real parser as a value
    assert ns.cmd == 'mask-edge' and ns.opening == '-inf,0' and ns.edge_angle == 0.0 and ns.lateral == '-1500,1500,100' and ns.level == 1e16
    assert ns.lateral_damage is None and ns.run == os.path.join(runs, 'r1')
    b = webui.build_map_args(dict(form, open_from='-250.5', open_to='inf', edge_angle='-45', lateral_damage='uniform', level=''), runs)
    ns = build_parser().parse_args(b)
    assert ns.opening == '-250.5,inf' and ns.edge_angle == -45.0 and ns.lateral_damage == 'uniform' and ns.level is None
    for k in ('open_from', 'open_to', 'edge_angle', 'mask_thickness', 'lat_from', 'lat_to', 'lat_bin', 'dep_from', 'dep_to', 'dep_bin'):
        with pytest.raises(webui.FormError):                               # nothing but the level may be left empty
            webui.build_map_args(dict(form, **{k: ''}), runs)
    for bad in (dict(run='..'), dict(run='r2'), dict(run='r1/../r1'), dict(open_from='nan'), dict(open_from='0; del x'), dict(open_to='--out=x'),
                dict(edge_angle='inf'), dict(mask_thickness='-1'), dict(lat_bin='0'), dict(lat_to='-2000'), dict(dep_bin='1e-3'),
                dict(lateral_damage='other'), dict(level='-1'), dict(level='1e16 --out=C:/x'), dict(lat_from='-1500,5')):
        with pytest.raises(webui.FormError):
            webui.build_map_args(dict(form, **bad), runs)


def test_map_through_the_page_equals_the_command(server, tmp_path):
    srv, token, url, runs = server
    st, body = call(url, '/api/run', token, dict(FORM, save_ions=True))
    assert st == 200
    name = json.loads(body)['name']
    assert wait(url, token, name)['state'] == 'done'
    lst = json.loads(call(url, '/api/runs', token)[1])['runs']
    assert [r for r in lst if r['name'] == name][0]['has_ions'] is True
    assert call(url, '/api/map', 'wrong', dict(MAP, run=name))[0] == 403
    assert call(url, '/api/map', token, dict(MAP, run=name), host='evil.example')[0] == 403
    st, body = call(url, '/api/map', token, dict(MAP, run=name))
    assert st == 200
    r = json.loads(body)
    assert r['info']['opening_A'] == [None, 0.0] and len(r['map']['concentration_cm3']) == 900 and len(r['lateral']['dose_cm2']) == 30
    assert 'caution' in r['info']['reach'] and any('other simulations only' in t for t in r['info']['notes'])
    page = np.load(os.path.join(runs, name, 'mask2d.npz'))
    from openimplant import __main__ as M                                   # the same request typed as a command, into another folder
    M.main(['mask-edge', os.path.join(runs, name), '--opening=-inf,0', '--edge-angle=0', '--mask-thickness=0', '--lateral=-1500,1500,100',
            '--depth=0,3000,100', '--level=1e16', '-o', str(tmp_path / 'm')])
    cmd = np.load(str(tmp_path / 'm' / 'mask2d.npz'))
    assert all(np.array_equal(page[k], cmd[k]) for k in cmd.files) and page['conc'].max() > 0


def test_run_without_positions_and_damaged_run(server):
    srv, token, url, runs = server
    name = json.loads(call(url, '/api/run', token, FORM)[1])['name']
    assert wait(url, token, name)['state'] == 'done'
    assert [r for r in json.loads(call(url, '/api/runs', token)[1])['runs'] if r['name'] == name][0]['has_ions'] is False
    st, body = call(url, '/api/map', token, dict(MAP, run=name))
    assert st == 400 and 'did not keep its ion positions' in json.loads(body)['error']
    assert 'did not keep its ion positions' in webui.PAGE                   # the page says it without asking the program
    form = dict(FORM, dose='5e14', save_ions=True)
    form.pop('no_damage')
    name = json.loads(call(url, '/api/run', token, form)[1])['name']
    assert wait(url, token, name)['state'] == 'done'
    st, body = call(url, '/api/map', token, dict(MAP, run=name))
    assert st == 400 and 'accumulated damage' in json.loads(body)['error']  # the program's own sentence
    st, body = call(url, '/api/map', token, dict(MAP, run=name, lateral_damage='uniform'))
    assert st == 200 and any('not validated' in t for t in json.loads(body)['info']['notes'])
