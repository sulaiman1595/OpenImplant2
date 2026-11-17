"""Phase 7e: a TRIM.IN file run from the page (criteria of validation/phase7e/METRIC.md)."""
import base64
import json
import os

import numpy as np
import pytest

from openimplant import __main__ as M
from openimplant import webui
from openimplant.tests.test_phase7 import FORM, call, wait

REF = os.path.join(webui.ROOT, 'third_party', 'LunaSRIM-main', 'tests', 'reference')


def raw(case):
    return open(os.path.join(REF, case, 'TRIM.IN'), 'rb').read()


def form(case='ArSi', data=None, **kw):
    return dict(target='trimin', t_file=base64.b64encode(raw(case) if data is None else data).decode(), **kw)


@pytest.fixture(scope='module')
def server(tmp_path_factory):
    runs = str(tmp_path_factory.mktemp('ui_runs'))
    srv, token, th, url = webui.serve(port=0, runs_dir=runs, open_browser=False)
    yield srv, token, url, runs
    srv.jobs.cancel()
    srv.shutdown()


def start(server, f):
    srv, token, url, runs = server
    st, body = call(url, '/api/run', token, f)
    assert st == 200, body
    name = json.loads(body)['name']
    return name, wait(url, token, name)


def result(server, name):
    srv, token, url, runs = server
    st, body = call(url, '/api/result?name=' + name, token)
    assert st == 200 and b'NaN' not in body, body[:300]
    return json.loads(body)


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k != 'seconds'}
    return [strip(v) for v in o] if isinstance(o, list) else o


def test_the_request_is_checked():
    data, args, dose = webui.trimin_request(form(t_ions='500', t_threads='2', t_dose='1e15', name='../../x', t_out='C:/x'))
    assert data == raw('ArSi') and args == ['--ions=500', '--threads=2'] and dose == 1e15
    assert webui.trimin_request(form(t_ions='', t_dose='', t_threads=''))[1:] == ([], None)
    assert b'\r\n' in raw('ArSi')                                  # the reference files have Windows line ends: kept as they are
    for bad in (dict(t_file=''), dict(t_file=None), dict(t_file='not base64 !!'), dict(t_file=base64.b64encode(b'x' * 50001).decode()),
                dict(t_file=base64.b64encode(b'   \r\n').decode()), dict(t_file=base64.b64encode(b'ab\0cd').decode()),
                dict(t_ions='1.5'), dict(t_ions='0'), dict(t_ions='500 --sequential'), dict(t_ions='-n 5'), dict(t_threads='x'),
                dict(t_dose='-1'), dict(t_dose='0'), dict(t_dose='abc'), dict(t_dose='nan'), dict(t_dose='1e15 -o x')):
        with pytest.raises(webui.FormError):
            webui.trimin_request(dict(form(), **bad))


@pytest.mark.parametrize('case,ions', [('ArSi', '1280'), ('ArSi', ''), ('ArSiFC', '640')])
def test_page_run_equals_terminal_run(case, ions, server, tmp_path, capsys):
    srv, token, url, runs = server
    assert open(os.path.join(REF, case, 'TRIM.IN')).read().splitlines()[4].split()[0] == ('2' if case == 'ArSiFC' else '1')
    name, s = start(server, form(case, t_ions=ions, t_dose='1e15', t_threads='2'))      # same thread count on both sides: it is written into summary.json
    assert s['state'] == 'done', s['log']
    assert name.endswith('_TRIMIN') or '_TRIMIN_' in name
    d = os.path.join(runs, name)
    assert open(os.path.join(d, 'TRIM.IN'), 'rb').read() == raw(case)                # the user's file, byte for byte
    t = str(tmp_path / 't')
    M.main(['run', os.path.join(REF, case, 'TRIM.IN')] + (['-n', ions] if ions else []) + ['-t', '2', '-o', t])
    for f in ('profiles.csv', 'ions.csv'):
        assert open(os.path.join(d, f), 'rb').read() == open(os.path.join(t, f), 'rb').read(), f
    assert strip(json.load(open(os.path.join(d, 'summary.json')))) == strip(json.load(open(os.path.join(t, 'summary.json'))))
    assert 'dose' not in open(os.path.join(d, 'summary.json')).read()               # the page's dose is not in the files of the run
    assert sorted(os.listdir(d)) == sorted(['TRIM.IN', 'command.txt', 'ions.csv', webui.PAGE_FILE, 'profiles.csv', 'run.log', 'summary.json'])
    row = [r for r in json.loads(call(url, '/api/runs', token)[1])['runs'] if r['name'] == name][0]
    assert row['kind'] == 'trimin' and not row['has_damage'] and not row['has_ions']  # not offered for the map or a second implant


def test_the_curve_is_the_range_profile_times_the_dose(server):
    srv, token, url, runs = server
    dose = 3.0e14
    name, s = start(server, form('ArSi', t_ions='6400', t_dose='%g' % dose))
    assert s['state'] == 'done', s['log']
    r = result(server, name)
    assert r['kind'] == 'trimin' and r['dose_cm2'] == dose and r['groups'] == 20
    c = webui._csv(os.path.join(runs, name, 'profiles.csv'))
    binw = c['depth_A'][1] - c['depth_A'][0]
    p = r['profile']
    assert p['depth_A'] == [x - 0.5 * binw for x in c['depth_A']]                     # bin centres (the file has upper edges)
    assert p['concentration_cm3'] == pytest.approx([v * dose * 1e8 for v in c['range_ions_per_A_ion']], rel=1e-12)      # but for rounding of the product
    assert p['stderr_cm3'] == pytest.approx([v * dose * 1e8 for v in c['range_ions_stderr']], rel=1e-12) and max(p['stderr_cm3']) > 0
    fin = np.loadtxt(os.path.join(runs, name, 'ions.csv'), delimiter=',', skiprows=1)
    stopped = float((fin[:, 4] == 0).mean())
    integral = sum(p['concentration_cm3']) * binw * 1e-8                               # atoms per cm^2 under the drawn curve
    assert abs(integral / (dose * stopped) - 1) < 1e-4, (integral, dose * stopped)
    # the same folder seen by a later start of the page: listed and drawn as before
    srv2, token2, th2, url2 = webui.serve(port=0, runs_dir=runs, open_browser=False)
    try:
        r2 = json.loads(call(url2, '/api/result?name=' + name, token2)[1])
        assert r2['profile'] == p and r2['kind'] == 'trimin'
    finally:
        srv2.shutdown()


@pytest.mark.parametrize('case', ['HW', 'ArWLow', 'C02backscatonly'])
def test_the_curve_counts_per_incident_ion(case, server):
    """files where many ions do NOT stop (HW: a quarter scattered back, full cascades; ArWLow: the same, monolayer steps;
    C02backscatonly: nine tenths leave through the back): the area under the curve is dose x STOPPED fraction"""
    srv, token, url, runs = server
    dose = 1.0e15
    name, s = start(server, form(case, t_ions='6400', t_dose='%g' % dose))
    assert s['state'] == 'done', s['log']
    r = result(server, name)
    assert r['window_A'] is None
    fin = np.loadtxt(os.path.join(runs, name, 'ions.csv'), delimiter=',', skiprows=1)
    stopped = float((fin[:, 4] == 0).mean())
    assert 0.05 < stopped < 0.9, stopped
    binw = r['profile']['depth_A'][1] - r['profile']['depth_A'][0]
    integral = sum(r['profile']['concentration_cm3']) * binw * 1e-8
    assert abs(integral / (dose * stopped) - 1) < 1e-4, (integral, dose * stopped)


def test_a_plot_window_in_the_file_is_reported(server):
    srv, token, url, runs = server
    cases = [c for c in sorted(os.listdir(REF)) if os.path.exists(os.path.join(REF, c, 'TRIM.IN')) and webui.trimin_window(os.path.join(REF, c, 'TRIM.IN'))]
    assert len(cases) == 2                                         # two of the 46 reference files set a window
    assert webui.trimin_window(os.path.join(REF, 'ArSi', 'TRIM.IN')) is None and webui.trimin_window(os.path.join(REF, 'no_such')) is None
    case = cases[0]
    lo, hi = webui.trimin_window(os.path.join(REF, case, 'TRIM.IN'))
    dose = 1.0e15
    name, s = start(server, form(case, t_ions='3200', t_dose='%g' % dose))
    assert s['state'] == 'done', s['log']
    r = result(server, name)
    assert r['window_A'] == [lo, hi]
    p = r['profile']
    binw = p['depth_A'][1] - p['depth_A'][0]
    assert abs(p['depth_A'][0] - 0.5 * binw - lo) < 1e-6 * hi and abs(p['depth_A'][-1] + 0.5 * binw - hi) < 1e-6 * hi
    fin = np.loadtxt(os.path.join(runs, name, 'ions.csv'), delimiter=',', skiprows=1)
    inside = float(((fin[:, 4] == 0) & (fin[:, 0] >= lo) & (fin[:, 0] < hi)).mean())      # stopped inside the window, per incident ion
    integral = sum(p['concentration_cm3']) * binw * 1e-8
    assert inside > 0 and abs(integral / (dose * inside) - 1) < 2e-3, (integral, dose * inside)    # ions.csv has 6 digits: a few ions at a bin edge


def test_no_dose_no_curve_and_few_ions_no_invented_errors(server):
    name, s = start(server, form('ArSi', t_ions='50'))
    assert s['state'] == 'done', s['log']
    r = result(server, name)                                       # valid JSON although the files hold 'nan'
    assert r['profile'] is None and r['dose_cm2'] is None and r['groups'] == 1
    assert r['summary']['results']['range']['value'] > 0 and all(q['stderr'] is None for q in r['summary']['results'].values())
    name, s = start(server, form('ArSi', t_ions='200', t_dose='1e15'))      # 4 groups: errors exist, and the page is told how many
    r = result(server, name)
    assert r['groups'] == 4 and r['summary']['results']['range']['stderr'] > 0 and r['profile'] is not None


def test_refusals_are_the_programs_own_sentences(server):
    srv, token, url, runs = server
    for bad in (dict(t_file=''), dict(t_ions='0'), dict(t_dose='-1')):
        st, body = call(url, '/api/run', token, dict(form(), **bad))
        assert st == 400 and json.loads(body)['error']
    name, s = start(server, form(data=b'this is a letter, not an input file\r\n'))
    assert s['state'] == 'failed' and s['message'] and not os.path.exists(os.path.join(runs, name, 'summary.json'))
    lines = raw('ArSi').split(b'\r\n')
    assert lines[4].split()[0] == b'1'
    lines[4] = b'5' + lines[4][1:]                                 # a calculation type that is not ported
    name, s = start(server, form(data=b'\r\n'.join(lines)))
    assert s['state'] == 'failed' and 'only TRIM types 1 (Kinchin-Pease), 2 (full cascades) and' in s['log'], s['log'][-600:]
    names = [r['name'] for r in json.loads(call(url, '/api/runs', token)[1])['runs']]
    assert name not in names                                       # a refused run is not listed as finished


def test_no_stray_files_outside_the_run_folder(server):
    assert raw('ArSi').split(b'\r\n')[6].split()[:4] == [b'1', b'1', b'1', b'1']       # all "Diskfiles" switches of the file are on
    before = sorted(os.listdir(webui.ROOT))
    name, s = start(server, form('ArSi', t_ions='640'))
    assert s['state'] == 'done' and sorted(os.listdir(webui.ROOT)) == before


def test_other_kinds_of_run_are_untouched(server):
    srv, token, url, runs = server
    name, s = start(server, dict(FORM, ions='1600'))
    assert s['state'] == 'done'
    r = result(server, name)
    assert 'kind' not in r and 'concentration_cm3' in r['profile']
    assert [q['kind'] for q in json.loads(call(url, '/api/runs', token)[1])['runs'] if q['name'] == name] == ['crystal']


def test_page_words():
    js = webui.PAGE
    assert '<option value="trimin">' in js and 'id="t_file"' in js and 'id="t_dose" placeholder' in js and 'id="t_dose" value' not in js
    assert 'a TRIM.IN run is one piece of work: there are no steps to report' in js
    assert 'it only scales the curve and is not in the files of the run' in js and "from ' + g + ' groups of ions'" in js
    assert 'this is a run of a TRIM.IN file' in js and 'the file is probably not a TRIM.IN as SRIM writes it' in js
    assert 'for a TRIM.IN run: summary.json, profiles.csv, ions.csv' in js and 'The file sets a plot window from' in js
