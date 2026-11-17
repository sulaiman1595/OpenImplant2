"""Phase 7d: how far a run is, for the page in the browser (openimplant/webui.py).  No physics.

The page's server sets the environment variable OPENIMPLANT_PROGRESS to a file name for the run it starts.  Only then
do the commands `crystal` and `amorphous` hand a function to the engine that appends one short line to that file: per
dose step (crystal) or per stage (amorphous: pilot run, species k of m).  Without the variable nothing is written and
no function is passed.  A file that cannot be written never stops a run.
"""
import json
import os
import time

ENV = 'OPENIMPLANT_PROGRESS'
MIN_STEPS = 3            # no estimate of the time left before this many dose steps are done


def _append(path, rec):
    try:
        with open(path, 'a', newline='\n') as fh:
            fh.write(json.dumps(rec) + '\n')
    except OSError:
        pass


def step_writer():
    """-> None, or f(done, total) for crystal.implant_si(progress=f)"""
    path = os.environ.get(ENV)
    if not path:
        return None
    return lambda done, total: _append(path, {'done': int(done), 'total': int(total), 't': time.time()})


def stage_writer():
    """-> None, or f(stage, k, m, symbol) for tcad.run(progress=f)"""
    path = os.environ.get(ENV)
    if not path:
        return None
    return lambda stage, k, m, symbol: _append(path, {'stage': str(stage), 'k': int(k), 'm': int(m), 'symbol': str(symbol), 't': time.time()})


def read(path):
    """the state told by the last COMPLETE line of a progress file; None if there is none.

    Dose steps: {'kind': 'steps', 'done', 'total', 'seconds_left'}.  seconds_left = (mean time per step over the steps
    after the first one recorded) x (steps left): the first step is left out because it holds the compilation of the
    program.  It is an estimate (later steps can be slower or faster); None before MIN_STEPS steps are done.
    Stages: {'kind': 'stage', 'stage', 'k', 'm', 'symbol'}: no fraction and no time left, they are not known."""
    try:
        with open(path, errors='replace') as fh:
            text = fh.read()
    except OSError:
        return None
    recs = []
    for line in text[:text.rfind('\n') + 1].splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict):
            recs.append(r)
    if not recs:
        return None
    last = recs[-1]
    try:
        if 'stage' in last:
            return {'kind': 'stage', 'stage': str(last['stage']), 'k': int(last['k']), 'm': int(last['m']), 'symbol': str(last['symbol'])}
        steps = [(int(r['done']), float(r['t'])) for r in recs if 'done' in r]
        done, total = int(last['done']), int(last['total'])
        left = None
        (d0, t0), (d1, t1) = steps[0], steps[-1]
        if done >= MIN_STEPS and d1 > d0 and t1 >= t0:
            left = (t1 - t0) / (d1 - d0) * max(total - done, 0)
        return {'kind': 'steps', 'done': done, 'total': total, 'seconds_left': left}
    except (KeyError, TypeError, ValueError):
        return None
