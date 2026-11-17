"""Phase 7d: progress of a run in the page's server (criteria 5, 6 of validation/phase7d/METRIC.md)."""
import json
import os
import time

import pytest

from openimplant import progress, webui
from openimplant.tests.test_phase7 import FORM, call
from openimplant.tests.test_phase7c_page import AFORM

LONG = dict(FORM, ions='64000', steps='400', no_damage=False)       # long enough to be watched: 400 dose steps of 160 ions


@pytest.fixture(scope='module')
def server(tmp_path_factory):
    runs = str(tmp_path_factory.mktemp('ui_runs'))
    srv, token, th, url = webui.serve(port=0, runs_dir=runs, open_browser=False)
    yield srv, token, url, runs
    srv.jobs.cancel()
    srv.shutdown()


def status(url, token, name):
    return json.loads(call(url, '/api/status?name=' + name, token)[1])


def watch(url, token, name, until=None, limit=600):
    seen, t0 = [], time.time()
    while time.time() - t0 < limit:
        s = status(url, token, name)
        if s['state'] != 'running':
            return s, seen
        if s['progress'] is not None:
            seen.append(s['progress'])
            if until is not None and until(s['progress']):
                return s, seen
        time.sleep(0.1)
    raise AssertionError('run did not finish')


def test_steps_rise_during_a_run_and_nothing_stays_after_it(server):
    srv, token, url, runs = server
    st, body = call(url, '/api/run', token, LONG)
    assert st == 200
    name = json.loads(body)['name']
    s, seen = watch(url, token, name)
    assert s['state'] == 'done' and s['progress'] is None
    done = [p['done'] for p in seen]
    assert len(set(done)) >= 3, done                               # it was seen moving
    assert done == sorted(done) and all(p['kind'] == 'steps' and p['total'] == 400 and 1 <= p['done'] <= 400 for p in seen)
    assert all(p['seconds_left'] is None for p in seen if p['done'] < progress.MIN_STEPS)
    left = [p['seconds_left'] for p in seen if p['done'] >= progress.MIN_STEPS]
    assert left and all(q is not None and q >= 0 for q in left)
    rec = [json.loads(q) for q in open(os.path.join(runs, name, webui.PROGRESS_FILE)).read().splitlines()]
    assert [r['done'] for r in rec] == list(range(1, 401))
    assert 'OPENIMPLANT_PROGRESS' not in open(os.path.join(runs, name, 'command.txt')).read()
    # the same folder seen by a later start of the page: finished, nothing shown as progress
    srv2, token2, th2, url2 = webui.serve(port=0, runs_dir=runs, open_browser=False)
    try:
        s2 = status(url2, token2, name)
        assert s2['state'] == 'done' and s2['progress'] is None
    finally:
        srv2.shutdown()


def test_nothing_stays_after_cancel_or_refusal(server):
    srv, token, url, runs = server
    name = json.loads(call(url, '/api/run', token, LONG)[1])['name']
    s, seen = watch(url, token, name, until=lambda p: p['done'] >= 2)
    assert s['state'] == 'running' and seen
    assert call(url, '/api/cancel', token, {})[0] == 200
    s = status(url, token, name)
    assert s['state'] == 'cancelled' and s['progress'] is None
    name = json.loads(call(url, '/api/run', token, dict(FORM, ion='As'))[1])['name']       # refused by the program (preset of another ion)
    s, seen = watch(url, token, name)
    assert s['state'] == 'failed' and s['progress'] is None and seen == []


def test_amorphous_run_reports_stages_only(server):
    srv, token, url, runs = server
    name = json.loads(call(url, '/api/run', token, dict(AFORM, a_ion='BF2', a_ions='20000'))[1])['name']
    s, seen = watch(url, token, name)
    assert s['state'] == 'done' and s['progress'] is None
    assert all(p['kind'] == 'stage' and set(p) == {'kind', 'stage', 'k', 'm', 'symbol'} for p in seen)      # no fraction, no time left
    rec = [json.loads(q) for q in open(os.path.join(runs, name, webui.PROGRESS_FILE)).read().splitlines()]
    assert [(r['stage'], r['symbol']) for r in rec] == [('pilot', 'B'), ('pilot', 'F'), ('species', 'B'), ('species', 'F')]


def test_page_words_the_time_left_as_an_estimate():
    js = webui.PAGE
    assert "', about ' + dur(p.seconds_left) + ' left (an estimate)'" in js and 'id="bar"' in js
    assert 'how far it is inside this step is not known' in js and '%' not in js.split('function progressText')[1].split('async function poll')[0]
