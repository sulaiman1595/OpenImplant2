"""Phase 7: the local browser page (openimplant/webui.py)."""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

import pytest

from openimplant import webui

ROOT = webui.ROOT
FORM = dict(ion='B', kev='15', dose='1e13', depth='3000', tilt='7', twist='30', oxide='10', ions='3200', no_damage=True,
            preset='boron_imsil', seed1='0', seed2='0', bin='50', steps='400', divergence='0', divergence_model='gaussian')


@pytest.fixture(scope='module')
def server(tmp_path_factory):
    runs = str(tmp_path_factory.mktemp('ui_runs'))
    srv, token, th, url = webui.serve(port=0, runs_dir=runs, open_browser=False)
    yield srv, token, url, runs
    srv.jobs.cancel()
    srv.shutdown()


def call(url, path, token, body=None, host=None):
    req = urllib.request.Request(url.rstrip('/') + path, data=None if body is None else json.dumps(body).encode(),
                                 headers={'X-Token': token, 'Content-Type': 'application/json'})
    if host:
        req.add_header('Host', host)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def wait(url, token, name, limit=300):
    t0 = time.time()
    while time.time() - t0 < limit:
        s = json.loads(call(url, '/api/status?name=' + name, token)[1])
        if s['state'] != 'running':
            return s
        time.sleep(0.5)
    raise AssertionError('run did not finish')


def test_arguments_are_checked():
    runs = os.path.join(ROOT, 'no_such_dir')
    a = webui.build_args(FORM, runs)
    assert a[:5] == ['crystal', 'B', '15', '1e+13', '--depth=3000'] and '--no-damage' in a and '--preset=boron_imsil' in a
    # values that start with a minus sign must reach the command-line parser as values (found in review: they did not)
    from openimplant.__main__ import build_parser
    b = webui.build_args(dict(FORM, wafer='110', flat='-1,1,0', tilt='-0.00001', twist='-30', seed1='-1', seed2='2', temperature='77'), runs)
    ns = build_parser().parse_args(b + ['-o', 'out'])
    assert ns.flat == '-1,1,0' and ns.tilt == -1e-05 and ns.twist == -30.0 and ns.seed == [-1, 2] and ns.temperature == 77.0 and ns.depth == 3000.0
    assert webui._number('x', '0.1', 'num') == '0.1' and float(webui._number('x', '1.2345678901234567e-5', 'num')) == 1.2345678901234567e-5
    for bad in (dict(ion='B; rm -rf'), dict(kev='abc'), dict(dose='-1'), dict(depth=''), dict(preset='mine'), dict(flat='0,0'), dict(ions='12.5'),
                dict(wafer='110 & calc'), dict(seed1='x'), dict(prior_run='../..'), dict(prior_run='..'), dict(prior_run='.'), dict(tilt='nan')):
        with pytest.raises(webui.FormError):
            webui.build_args(dict(FORM, **bad), runs)
    assert all(isinstance(x, str) for x in a)


def test_form_defaults_are_the_command_line_defaults():
    from openimplant.__main__ import build_parser
    d = vars(build_parser().parse_args(['crystal', 'B', '1', '1', '--depth', '1']))
    w = webui.cli_defaults()
    assert all(w[k] == d[k] for k in w)
    assert '__TOKEN__' in webui.PAGE and 'http://' not in webui.PAGE and 'https://' not in webui.PAGE      # nothing from the internet


def test_page_token_and_host(server):
    srv, token, url, runs = server
    code, body = call(url, '/', token)
    assert code == 200 and token.encode() in body and b'OpenImplant' in body
    assert call(url, '/api/defaults', 'wrong')[0] == 403
    assert call(url, '/api/defaults', token, host='evil.example:80')[0] == 403
    assert call(url, '/api/run', 'wrong', FORM)[0] == 403
    assert srv.server_address[0] == '127.0.0.1'
    d = json.loads(call(url, '/api/defaults', token)[1])
    assert d['defaults']['tilt'] == 7.0 and d['defaults']['ions'] == 102400


def test_run_gives_the_same_files_as_the_command_line(server, tmp_path):
    srv, token, url, runs = server
    code, body = call(url, '/api/run', token, FORM)
    assert code == 200, body
    name = json.loads(body)['name']
    assert call(url, '/api/run', token, FORM)[0] == 400                    # one run at a time
    s = wait(url, token, name)
    assert s['state'] == 'done', s['log']
    out = str(tmp_path / 'cli')
    args = webui.build_args(FORM, runs)
    subprocess.run([sys.executable, '-m', 'openimplant'] + args + ['-o', out], cwd=ROOT, check=True, capture_output=True)
    for f in ('profile.csv', 'damage.csv'):
        assert open(os.path.join(runs, name, f), 'rb').read() == open(os.path.join(out, f), 'rb').read()
    a = json.load(open(os.path.join(runs, name, 'summary.json'))); b = json.load(open(os.path.join(out, 'summary.json')))
    a.pop('seconds'); b.pop('seconds')
    assert a == b
    r = json.loads(call(url, '/api/result?name=' + name, token)[1])
    assert len(r['profile']['depth_A']) == len(r['profile']['stderr_cm3']) > 10 and r['summary']['ion'] == 'B'
    assert any(x['name'] == name for x in json.loads(call(url, '/api/runs', token)[1])['runs'])
    for bad in ('..', '.', '%2e%2e', 'a/b', ''):
        assert call(url, '/api/result?name=' + bad, token)[0] == 404
        assert call(url, '/api/status?name=' + bad, token)[0] == 404


def test_refusal_of_the_program_is_shown_as_it_is(server):
    srv, token, url, runs = server
    code, body = call(url, '/api/run', token, dict(FORM, ion='As'))        # the boron preset with arsenic: the program refuses
    name = json.loads(body)['name']
    s = wait(url, token, name)
    assert s['state'] == 'failed' and "preset 'boron_imsil' is a calibration for Z1 in (5,) only" in s['log']
    assert s['message'] == "ValueError: preset 'boron_imsil' is a calibration for Z1 in (5,) only" and '' not in s['log']
    code, body = call(url, '/api/run', token, dict(FORM, depth=''))        # the form check: no run is started
    assert code == 400 and b'depth' in body


def test_cancel(server):
    """a run that would finish in about 10 s by itself is cancelled after 2 s; if the cancel did not reach the process
    that does the work (the venv's python.exe starts the real interpreter as a child), summary.json would appear"""
    srv, token, url, runs = server
    form = dict(FORM, ions='204800')
    name = json.loads(call(url, '/api/run', token, form)[1])['name']
    time.sleep(2.0)
    assert json.loads(call(url, '/api/cancel', token, {})[1])['cancelled'] is True
    assert wait(url, token, name)['state'] == 'cancelled'
    time.sleep(25.0)
    assert not os.path.exists(os.path.join(runs, name, 'summary.json'))
    name2 = json.loads(call(url, '/api/run', token, form)[1])['name']          # the same run left alone does finish in that time
    t0 = time.time()
    assert wait(url, token, name2)['state'] == 'done' and time.time() - t0 < 25.0


def test_page_script_has_no_broken_string():
    """tripwire for a slip made while writing the page (a line break inside a quoted string stops the whole script);
    the script itself is only checked by hand in a browser (validation/phase7)"""
    import re
    js = re.search(r'<script>(.*)</script>', webui.PAGE, re.S).group(1)
    esc = chr(92) + "'"                                     # an escaped quote inside a string does not count
    assert not [line for line in js.splitlines() if line.replace(esc, '').count("'") % 2]
