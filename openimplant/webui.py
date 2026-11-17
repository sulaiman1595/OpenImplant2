"""Phase 7: a local page in the browser for the crystal implant command.

    python -m openimplant ui            (or double-click start_openimplant.bat)

What it is: a small web server on THIS computer only (address 127.0.0.1) that shows a form, starts
`python -m openimplant crystal ...` as a separate process with the values of the form, and draws the
profile.csv that the command writes.  It adds no physics and no defaults of its own: every default shown in the
form is read from the command-line parser, and a run started here writes the same files as the same command typed
in a terminal (tested: openimplant/tests/test_phase7.py).  Messages of the program (refusals, notes, warnings) are
shown as they are.

Phase 7b: a run made with the box "Keep the ion positions" (crystal --save-ions) can be turned into a map at a mask
edge: the page starts `python -m openimplant mask-edge ...` the same way and draws its mask2d.csv.  The map form has
no pre-filled value (validation/phase7b/METRIC.md; tests: test_phase7b_page.py).

Safety: only the Python standard library; the server listens on 127.0.0.1 only; nothing is loaded from the
internet; every request must carry the token of this server start and the right Host header (so that another web
page open in the browser cannot start runs); the values of the form are checked and passed to the command as a
list of arguments, never through a shell.
"""
import datetime
import json
import math
import os
import re
import secrets
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from . import progress

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Phase 8a.  In the project folder (the repository, or the unzipped folder: both hold start_openimplant.bat next to the
# package) everything is as before: runs in ROOT/ui_runs, started with ROOT as the working folder.  Installed with pip
# ROOT is Python's site-packages: then (a choice of this code) the runs go to 'OpenImplant runs' in the user's home
# folder and are started there.
IN_PROJECT = os.path.exists(os.path.join(ROOT, 'start_openimplant.bat'))


def default_runs_dir():
    return os.path.join(ROOT, 'ui_runs') if IN_PROJECT else os.path.join(os.path.expanduser('~'), 'OpenImplant runs')


def program(args):
    """the command line that runs this program with `args` (one place, for every run the page starts)"""
    return [sys.executable, '-m', 'openimplant'] + list(args)

# form field -> (command-line flag, kind).  kinds: num (finite number), pos (number > 0), nonneg (number >= 0),
# int (integer > 0), or a tuple of allowed words
FIELDS = {
    'tilt': ('--tilt', 'num'), 'twist': ('--twist', 'num'), 'oxide': ('--oxide', 'nonneg'),
    'divergence': ('--divergence', 'nonneg'), 'divergence_model': ('--divergence-model', ('gaussian', 'cone')),
    'temperature': ('--temperature', 'pos'), 'ions': ('--ions', 'int'), 'bin': ('--bin', 'pos'), 'steps': ('--steps', 'int'),
    'preset': ('--preset', ('boron_imsil', 'phosphorus_imsil', 'arsenic_weak')),
    'bf2_damage': ('--bf2-damage', ('bohmayr',)), 'f_rec': ('--f-rec', 'pos'), 'n_sat': ('--n-sat', 'pos'),
    'rho_dechannel': ('--rho-dechannel', 'pos'), 'amorphous_density': ('--amorphous-density', 'pos'),
    'prior_rule': ('--prior-rule', ('continue', 'sum')), 'threads': ('--threads', 'int'),
}
RE_ION = re.compile(r'^[A-Za-z][A-Za-z0-9]{0,3}$')
RE_VEC = re.compile(r'^-?\d+(\.\d+)?(,-?\d+(\.\d+)?){2}$')
RE_RUN = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$')        # a plain folder name: no dots, no separators


class FormError(ValueError):
    pass


def _number(name, v, kind):
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise FormError('%s: a number is needed (got %r)' % (name, v))
    if not math.isfinite(x) or (kind == 'pos' and not x > 0) or (kind == 'nonneg' and x < 0):
        raise FormError('%s: %s' % (name, {'pos': 'must be larger than 0', 'nonneg': 'must not be negative'}.get(kind, 'not a finite number')))
    if kind == 'int':
        if x != int(x) or x < 1:
            raise FormError('%s: a whole number of at least 1' % name)
        return str(int(x))
    for s in ('%g' % x, '%.15g' % x):                # the shortest form that gives back exactly the same number
        if float(s) == x:
            return s
    return repr(x)


RE_MAT = re.compile(r'^[A-Za-z][A-Za-z0-9]{0,19}$')              # an element, a formula or one word of a compound name
AMO_LAYERS = 3                                                   # layers on top of the substrate offered by the page


def build_amorphous_args(form):
    """checked form values -> argument list for `python -m openimplant amorphous` (Phase 7c), without the output folder"""
    ion = str(form.get('a_ion', '')).strip()
    if not RE_ION.match(ion):
        raise FormError('ion: an element symbol such as B, P, As, or a molecule such as BF2')
    args = ['amorphous', ion, _number('energy', form.get('a_kev'), 'pos'), _number('dose', form.get('a_dose'), 'pos')]
    sub = str(form.get('a_substrate', '')).strip()
    if not RE_MAT.match(sub):
        raise FormError('substrate: a material such as Si, Ge, SiO2, Si3N4, W (letters and digits only)')
    args.append('--substrate=' + sub)
    for i in range(1, AMO_LAYERS + 1):
        mat, w = str(form.get('a_mat%d' % i) or '').strip(), str(form.get('a_w%d' % i) or '').strip()
        if not mat and not w:
            continue
        if not RE_MAT.match(mat):
            raise FormError('layer %d: a material such as SiO2 (letters and digits only)' % i)
        args.append('--layer=%s,%s' % (mat, _number('layer %d thickness' % i, w, 'pos')))
    for name, flag, kind in (('a_width', '--width', 'pos'), ('a_tilt', '--tilt', 'num'), ('a_twist', '--twist', 'num'), ('a_ions', '--ions', 'int'),
                             ('a_bins', '--bins', 'int'), ('a_threads', '--threads', 'int')):
        v = form.get(name)
        if v is not None and str(v).strip() != '':
            args.append(flag + '=' + _number(name[2:], v, kind))
    calc = form.get('a_calc')
    if calc not in (None, ''):
        if calc not in ('1', '2'):
            raise FormError('damage calculation: 1 or 2')
        args.append('--calc=' + calc)
    s1, s2 = form.get('a_seed1'), form.get('a_seed2')
    if (s1 not in (None, '')) or (s2 not in (None, '')):
        try:
            a, b = int(s1), int(s2)
        except (TypeError, ValueError):
            raise FormError('seed: two whole numbers')
        args += ['--seed', str(a), str(b)]
    return args


def build_args(form, runs_dir):
    """checked form values -> argument list for `python -m openimplant crystal` (without the output folder).
    Every option is written as ONE token, --name=value: a value that starts with a minus sign (flat -1,1,0; a tilt of
    -1e-05) would otherwise be taken for an option by the command-line parser."""
    if form.get('target') == 'amorphous':
        return build_amorphous_args(form)
    ion = str(form.get('ion', '')).strip()
    if not RE_ION.match(ion):
        raise FormError('ion: an element symbol such as B, P, As, or BF2')
    args = ['crystal', ion, _number('energy', form.get('kev'), 'pos'), _number('dose', form.get('dose'), 'pos'),
            '--depth=' + _number('depth', form.get('depth'), 'pos')]
    for name, (flag, kind) in FIELDS.items():
        v = form.get(name)
        if v is None or str(v).strip() == '':
            continue
        if isinstance(kind, tuple):
            if v not in kind:
                raise FormError('%s: one of %s' % (name, ', '.join(kind)))
            args.append(flag + '=' + v)
        else:
            args.append(flag + '=' + _number(name, v, kind))
    if form.get('no_damage'):
        args.append('--no-damage')
    if form.get('save_ions'):
        args.append('--save-ions')
    wafer, flat = str(form.get('wafer') or '').strip(), str(form.get('flat') or '').strip()
    if wafer:
        if wafer not in ('100', '110', '111') and not RE_VEC.match(wafer):
            raise FormError('wafer: 100, 110, 111 or three numbers h,k,l')
        args.append('--wafer=' + wafer)
    if flat:
        if not RE_VEC.match(flat):
            raise FormError('flat: three numbers u,v,w separated by commas, e.g. 0,0,1')
        args.append('--flat=' + flat)
    s1, s2 = form.get('seed1'), form.get('seed2')
    if (s1 not in (None, '')) or (s2 not in (None, '')):
        try:
            a, b = int(s1), int(s2)
        except (TypeError, ValueError):
            raise FormError('seed: two whole numbers')
        args += ['--seed', str(a), str(b)]
    prior = str(form.get('prior_run') or '').strip()
    if prior:
        if not RE_RUN.match(prior) or not os.path.isdir(os.path.join(runs_dir, prior)):
            raise FormError('earlier run: not found')
        args.append('--prior-damage=' + os.path.join(runs_dir, prior))
    return args


RE_END = re.compile(r'^(-?inf|-?\d+(\.\d+)?([eE][-+]?\d+)?)$')        # one end of the open region: a number, -inf or inf
MAP_CELLS = 20000                                                    # limit of the page (the picture), not of the command


def build_map_args(form, runs_dir):
    """checked form values -> argument list for `python -m openimplant mask-edge` (Phase 7b).  Nothing has a default here:
    every value but the level must be given; tilt, twist and dose are not asked for (the command reads them from the run)."""
    name = str(form.get('run') or '')
    if not RE_RUN.match(name) or not os.path.exists(os.path.join(runs_dir, name, 'summary.json')):
        raise FormError('run: not found')
    ends = []
    for key, label in (('open_from', 'open region, from'), ('open_to', 'open region, to')):
        v = str(form.get(key) or '').strip()
        if not RE_END.match(v):
            raise FormError('%s: a number in A, or -inf / inf for no mask on that side' % label)
        ends.append(v if 'inf' in v else _number(label, v, 'num'))
    args = ['mask-edge', os.path.join(runs_dir, name), '--opening=' + ','.join(ends),
            '--edge-angle=' + _number('edge angle', form.get('edge_angle'), 'num'),
            '--mask-thickness=' + _number('mask thickness', form.get('mask_thickness'), 'nonneg')]
    cells = 1
    for flag, key, label in (('--lateral', 'lat', 'lateral'), ('--depth', 'dep', 'depth')):
        lo, hi = _number(label + ' from', form.get(key + '_from'), 'num'), _number(label + ' to', form.get(key + '_to'), 'num')
        step = _number(label + ' bin width', form.get(key + '_bin'), 'pos')
        if not float(hi) > float(lo):
            raise FormError('%s: "to" must be larger than "from"' % label)
        cells *= (float(hi) - float(lo)) / float(step)
        args.append('%s=%s,%s,%s' % (flag, lo, hi, step))
    if cells > MAP_CELLS:
        raise FormError('the map would have %d cells; the page draws at most %d (use wider bins; the command line takes more)' % (cells, MAP_CELLS))
    ld = form.get('lateral_damage')
    if ld not in (None, ''):
        if ld != 'uniform':
            raise FormError('lateral damage: not given, or uniform')
        args.append('--lateral-damage=uniform')
    lv = form.get('level')
    if lv is not None and str(lv).strip() != '':
        args.append('--level=' + _number('level', lv, 'pos'))
    return args


TRIMIN_MAX = 50000            # bytes; the files SRIM writes are 1-3 kB
PAGE_FILE = 'page.json'       # what only the page knows about a run (the dose for the chart of a TRIM.IN run)


def trimin_request(form):
    """Phase 7e: checked form of a TRIM.IN run -> (the bytes of the file, options of `run`, dose for the chart or None).
    The bytes are written unchanged into the run's folder; the name the file had in the browser is not used."""
    import base64
    import binascii
    b64 = form.get('t_file')
    if not isinstance(b64, str) or not b64.strip():
        raise FormError('choose a TRIM.IN file')
    try:
        data = base64.b64decode(b64, validate=True)
    except (binascii.Error, ValueError):
        raise FormError('the file did not arrive whole; choose it again')
    if len(data) > TRIMIN_MAX:
        raise FormError('the file has more than %d bytes: this is not a TRIM.IN (they have a few thousand)' % TRIMIN_MAX)
    if not data.strip() or b'\0' in data:
        raise FormError('the file is empty or is not a text file: this is not a TRIM.IN')
    args = []
    for name, label, flag in (('t_ions', 'number of ions', '--ions'), ('t_threads', 'threads', '--threads')):
        v = form.get(name)
        if v is not None and str(v).strip() != '':
            args.append(flag + '=' + _number(label, v, 'int'))
    v = form.get('t_dose')
    dose = None if v is None or str(v).strip() == '' else float(_number('dose for the chart', v, 'pos'))
    return data, args, dose


def _no_nan(o):
    """NaN -> None, so that the reply is valid JSON (a run with fewer than 2 groups of ions has no errors: 'nan')"""
    if isinstance(o, float):
        return o if math.isfinite(o) else None
    if isinstance(o, dict):
        return {k: _no_nan(v) for k, v in o.items()}
    return [_no_nan(v) for v in o] if isinstance(o, list) else o


def trimin_curve(cols, dose):
    """Phase 7e: the curve of a TRIM.IN run for the chart.  profiles.csv has the ions stopped per Angstrom and per ion in
    TRIM's 100 bins, the depth column being the UPPER edge of a bin.  With a dose (ions per cm^2 of wafer surface, as
    tcad takes it): concentration = that number x dose x 1e8 (1 A = 1e-8 cm), drawn at the bin centre."""
    dep = cols['depth_A']
    half = 0.5 * (dep[1] - dep[0])
    f = dose * 1.0e8
    return {'depth_A': [d - half for d in dep], 'concentration_cm3': [v * f for v in cols['range_ions_per_A_ion']],
            'stderr_cm3': [v * f for v in cols['range_ions_stderr']]}


def trimin_window(path):
    """the plot window of a TRIM.IN (the line after the one that starts with 'PlotType': type, Xmin, Xmax in A), or
    None when it is '0 0' (= the full target) or cannot be read.  TRIM tallies its profiles inside this window only."""
    try:
        with open(path, errors='replace') as fh:
            lines = fh.read().splitlines()
        k = [i for i, q in enumerate(lines) if q.strip().startswith('PlotType')][0]
        lo, hi = [float(v) for v in lines[k + 1].split()[1:3]]
        return None if lo == 0 and hi == 0 else [lo, hi]
    except (OSError, IndexError, ValueError):
        return None


def _kind(summ):
    return 'amorphous' if summ.get('kind') == 'amorphous' else 'trimin' if 'results' in summ and 'kind' not in summ else 'crystal'


def _csv(path):
    with open(path) as fh:
        head = fh.readline().strip().split(',')
        cols = {k: [] for k in head}
        for line in fh:
            for k, v in zip(head, line.strip().split(',')):
                cols[k].append(float(v))
    return cols


def cli_defaults():
    """the defaults of the crystal command, read from its parser (the form shows these and nothing else)"""
    from .__main__ import build_parser
    d = vars(build_parser().parse_args(['crystal', 'B', '1', '1', '--depth', '1']))
    return {k: d[k] for k in ('tilt', 'twist', 'oxide', 'divergence', 'divergence_model', 'ions', 'bin', 'steps', 'seed')}


def amorphous_defaults():
    """the same for the amorphous command (Phase 7c)"""
    from .__main__ import build_parser
    a = vars(build_parser().parse_args(['amorphous', 'B', '1', '1', '--substrate', 'Si']))
    return {k: a[k] for k in ('tilt', 'twist', 'calc', 'ions', 'bins', 'seed')}


PROGRESS_FILE = 'progress.log'


class Jobs(object):
    """one run at a time, as a separate process"""

    def __init__(self, runs_dir):
        self.runs_dir = runs_dir
        self.cwd = ROOT if IN_PROJECT else runs_dir          # working folder of the runs (Phase 8a)
        self.lock = threading.Lock()
        self.proc = None
        self.current = None
        self.state = {}                               # run name -> 'running' | 'done' | 'failed' | 'cancelled'
        self.started = {}

    def start(self, form):
        with self.lock:
            if self.proc is not None and self.proc.poll() is None:
                raise FormError('a run is still going on; wait for it or cancel it')
            trim = form.get('target') == 'trimin'
            if trim:
                data, targs, dose = trimin_request(form)
            else:
                args = build_args(form, self.runs_dir)
            os.makedirs(self.runs_dir, exist_ok=True)
            base = datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + ('_TRIMIN' if trim else '_%s_%skeV' % (args[1], re.sub(r'[^0-9A-Za-z]', '', ('%g' % float(args[2])).replace('.', 'p'))) + ('_amorphous' if args[0] == 'amorphous' else ''))
            name, k = base, 1
            while os.path.exists(os.path.join(self.runs_dir, name)):
                k += 1
                name = '%s_%d' % (base, k)
            out = os.path.join(self.runs_dir, name)
            os.makedirs(out)
            if trim:                                  # Phase 7e: the file as it was sent, then the existing command `run` on it
                with open(os.path.join(out, 'TRIM.IN'), 'wb') as fh:
                    fh.write(data)
                with open(os.path.join(out, PAGE_FILE), 'w', newline='\n') as fh:
                    json.dump({'dose_for_the_chart_cm2': dose}, fh)
                args = ['run', os.path.join(out, 'TRIM.IN')] + targs
            cmd = program(args + ['-o', out])
            with open(os.path.join(out, 'command.txt'), 'w', newline='\n') as fh:
                fh.write('python -m openimplant ' + ' '.join('"%s"' % a if ' ' in a else a for a in args + ['-o', out]) + '\n')
            log = open(os.path.join(out, 'run.log'), 'w')
            env = dict(os.environ, NO_COLOR='1', PYTHON_COLORS='0', PYTHONUNBUFFERED='1')     # plain text in run.log
            env[progress.ENV] = os.path.join(out, PROGRESS_FILE)     # Phase 7d: the run notes its dose steps / stages there
            self.proc = subprocess.Popen(cmd, cwd=self.cwd, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env)     # same console as this server: closing its window stops the run too
            log.close()
            self.current = name
            self.state[name] = 'running'
            self.started[name] = time.time()
            return name

    def _refresh(self):
        if self.proc is not None and self.current is not None and self.state.get(self.current) == 'running':
            rc = self.proc.poll()
            if rc is not None:
                self.state[self.current] = 'done' if rc == 0 else 'failed'

    def status(self, name):
        with self.lock:
            self._refresh()
            st = self.state.get(name)
            out = os.path.join(self.runs_dir, name)
            if st is None:                            # a run of an earlier start of the page
                st = 'done' if os.path.exists(os.path.join(out, 'summary.json')) else 'failed'
            log = ''
            try:
                with open(os.path.join(out, 'run.log'), errors='replace') as fh:
                    log = fh.read()[-20000:]
            except OSError:
                pass
            lines = [q for q in log.splitlines() if q.strip()]
            # a refusal of the program ends its output: the last line is its own sentence, shown as it is
            return {'name': name, 'state': st, 'seconds': time.time() - self.started[name] if st == 'running' else None, 'log': log,
                    'progress': progress.read(os.path.join(out, PROGRESS_FILE)) if st == 'running' else None,
                    'message': lines[-1] if st == 'failed' and lines else ''}

    def cancel(self):
        with self.lock:
            if self.proc is not None and self.proc.poll() is None:
                self.proc.terminate()
                try:
                    self.proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
                self.state[self.current] = 'cancelled'
                return True
            return False

    def map(self, form):
        """the mask-edge command on a finished run, as a separate process (it takes seconds); -> what the page draws"""
        args = build_map_args(form, self.runs_dir)
        d = args[1]
        env = dict(os.environ, NO_COLOR='1', PYTHON_COLORS='0')
        p = subprocess.run(program(args), cwd=self.cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           stdin=subprocess.DEVNULL, env=env, timeout=600)
        text = p.stdout.decode('utf-8', errors='replace')
        if p.returncode != 0:                         # a refusal of the program: its own last line, as it is
            lines = [q for q in text.splitlines() if q.strip()]
            raise FormError(lines[-1] if lines else 'the program stopped without a message')
        with open(os.path.join(d, 'mask2d.json')) as fh:
            js = json.load(fh)
        return {'info': js, 'map': _csv(os.path.join(d, 'mask2d.csv')), 'lateral': _csv(os.path.join(d, 'mask2d_lateral.csv')), 'printed': text,
                'command': 'python -m openimplant ' + ' '.join('"%s"' % a if ' ' in a else a for a in args)}

    def runs(self):
        with self.lock:
            self._refresh()
            out = []
            if os.path.isdir(self.runs_dir):
                for name in sorted(os.listdir(self.runs_dir), reverse=True):
                    d = os.path.join(self.runs_dir, name)
                    if RE_RUN.match(name) and os.path.exists(os.path.join(d, 'summary.json')) and self.state.get(name, 'done') == 'done':
                        try:
                            with open(os.path.join(d, 'summary.json')) as fh:
                                kind = _kind(json.load(fh))
                        except (OSError, ValueError):
                            continue
                        out.append({'name': name, 'has_damage': os.path.exists(os.path.join(d, 'damage.npz')), 'has_ions': os.path.exists(os.path.join(d, 'ions.npz')), 'kind': kind})
            return out

    def result(self, name):
        d = os.path.join(self.runs_dir, name)
        with open(os.path.join(d, 'summary.json')) as fh:
            summ = json.load(fh)
        cmd = ''
        try:
            with open(os.path.join(d, 'command.txt')) as fh:
                cmd = fh.read().strip()
        except OSError:
            pass
        if _kind(summ) == 'trimin':                          # Phase 7e: no dose in the files; the curve only with the page's dose
            dose = None
            try:
                with open(os.path.join(d, PAGE_FILE)) as fh:
                    dose = json.load(fh).get('dose_for_the_chart_cm2')
            except (OSError, ValueError):
                pass
            curve = trimin_curve(_csv(os.path.join(d, 'profiles.csv')), dose) if dose else None
            return _no_nan({'name': name, 'folder': d, 'kind': 'trimin', 'summary': summ, 'profile': curve, 'dose_cm2': dose,
                            'groups': summ.get('batches_for_errors'), 'window_A': trimin_window(os.path.join(d, 'TRIM.IN')), 'command': cmd})
        cols = _csv(os.path.join(d, 'profile.csv'))         # crystal: one concentration column; amorphous: one pair per species
        return {'name': name, 'folder': d, 'summary': summ, 'profile': cols, 'command': cmd}


def make_handler(jobs, token, port_holder):
    class Handler(BaseHTTPRequestHandler):
        server_version = 'OpenImplantUI'

        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype='application/json'):
            if not isinstance(body, bytes):
                body = json.dumps(body).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', ctype + '; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'")
            self.end_headers()
            self.wfile.write(body)

        def _host_ok(self):
            return self.headers.get('Host', '') in ('127.0.0.1:%d' % port_holder[0], 'localhost:%d' % port_holder[0])

        def _api_ok(self):
            if not self._host_ok():
                self._send(403, {'error': 'wrong Host header'})
                return False
            if not secrets.compare_digest(self.headers.get('X-Token', ''), token):
                self._send(403, {'error': 'missing or wrong token (reload the page)'})
                return False
            return True

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path == '/':
                if not self._host_ok():
                    return self._send(403, b'wrong Host header', 'text/plain')
                return self._send(200, PAGE.replace('__TOKEN__', token).encode('utf-8'), 'text/html')
            if not u.path.startswith('/api/'):
                return self._send(404, b'not found', 'text/plain')
            if not self._api_ok():
                return
            try:
                if u.path == '/api/defaults':
                    return self._send(200, {'defaults': cli_defaults(), 'amorphous_defaults': amorphous_defaults(), 'runs_dir': jobs.runs_dir})
                if u.path == '/api/runs':
                    return self._send(200, {'runs': jobs.runs()})
                name = (q.get('name') or [''])[0]
                if not RE_RUN.match(name) or not os.path.isdir(os.path.join(jobs.runs_dir, name)):
                    return self._send(404, {'error': 'no such run'})
                if u.path == '/api/status':
                    return self._send(200, jobs.status(name))
                if u.path == '/api/result':
                    return self._send(200, jobs.result(name))
            except Exception as e:                    # shown on the page as it is
                return self._send(500, {'error': '%s: %s' % (type(e).__name__, e)})
            self._send(404, {'error': 'not found'})

        def do_POST(self):
            if not self._api_ok():
                return
            try:
                n = int(self.headers.get('Content-Length', '0'))
                if n > 100000:
                    return self._send(413, {'error': 'too large'})
                form = json.loads(self.rfile.read(n).decode('utf-8') or '{}')
                if self.path == '/api/run':
                    return self._send(200, {'name': jobs.start(form)})
                if self.path == '/api/map':
                    return self._send(200, jobs.map(form))
                if self.path == '/api/cancel':
                    return self._send(200, {'cancelled': jobs.cancel()})
            except FormError as e:
                return self._send(400, {'error': str(e)})
            except Exception as e:
                return self._send(500, {'error': '%s: %s' % (type(e).__name__, e)})
            self._send(404, {'error': 'not found'})

    return Handler


def serve(port=8765, runs_dir=None, open_browser=True, token=None):
    """start the server; returns (server, token, thread).  port 0 = any free port."""
    runs_dir = os.path.abspath(runs_dir or default_runs_dir())
    token = token or secrets.token_urlsafe(24)
    jobs = Jobs(runs_dir)
    holder = [port]
    srv = ThreadingHTTPServer(('127.0.0.1', port), make_handler(jobs, token, holder))
    holder[0] = srv.server_address[1]
    srv.jobs = jobs
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    url = 'http://127.0.0.1:%d/' % holder[0]
    if open_browser:
        import webbrowser
        webbrowser.open(url)
    return srv, token, th, url


_JOB = None


def tie_runs_to_this_process():
    """Windows: put this process into a job object that the system closes when this process ends, with the rule 'end
    every process of the job when the job is closed'.  Runs started afterwards belong to the job, so a run that is still
    going is stopped whenever the page's server ends, in whatever way (window closed, task ended, crash).  Found
    necessary by test: without it, ending the server left the run going unseen (validation/phase7/stop_server.ps1).
    Called after the browser has been opened, so that the browser is not part of the job.  Other systems: nothing is
    done (not needed for the Windows PC this was built for; stated in VALIDATION.md)."""
    global _JOB
    if os.name != 'nt':
        return False
    import ctypes
    from ctypes import wintypes

    class Basic(ctypes.Structure):
        _fields_ = [('PerProcessUserTimeLimit', ctypes.c_int64), ('PerJobUserTimeLimit', ctypes.c_int64), ('LimitFlags', wintypes.DWORD),
                    ('MinimumWorkingSetSize', ctypes.c_size_t), ('MaximumWorkingSetSize', ctypes.c_size_t), ('ActiveProcessLimit', wintypes.DWORD),
                    ('Affinity', ctypes.c_size_t), ('PriorityClass', wintypes.DWORD), ('SchedulingClass', wintypes.DWORD)]

    class Extended(ctypes.Structure):
        _fields_ = [('BasicLimitInformation', Basic), ('IoInfo', ctypes.c_uint64 * 6), ('ProcessMemoryLimit', ctypes.c_size_t),
                    ('JobMemoryLimit', ctypes.c_size_t), ('PeakProcessMemoryUsed', ctypes.c_size_t), ('PeakJobMemoryUsed', ctypes.c_size_t)]

    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.CreateJobObjectW.restype = wintypes.HANDLE
    k.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    k.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    k.GetCurrentProcess.restype = wintypes.HANDLE
    job = k.CreateJobObjectW(None, None)
    if not job:
        return False
    info = Extended()
    info.BasicLimitInformation.LimitFlags = 0x2000              # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):      # 9 = extended limit information
        return False
    if not k.AssignProcessToJobObject(job, k.GetCurrentProcess()):
        return False
    _JOB = job                                                  # kept open until this process ends
    return True


def main(port=8765, runs_dir=None, open_browser=True):
    try:
        srv, token, th, url = serve(port, runs_dir, open_browser)
        tied = tie_runs_to_this_process()
    except OSError:
        url = 'http://127.0.0.1:%d/' % port
        print('Port %d on this computer is already in use: most likely the OpenImplant page is already running in another window.' % port)
        print('Open %s in your browser, or start a second one with: python -m openimplant ui --port %d' % (url, port + 1))
        if open_browser:
            import webbrowser
            webbrowser.open(url)
        return 1
    print('OpenImplant page: %s   (this computer only; results go to %s)' % (url, srv.jobs.runs_dir))
    print('Leave this window open while you use the page.  Close it, or press Ctrl+C, to stop.')
    if os.name == 'nt' and not tied:
        print('NOTE: a run that is still going may keep running after this window is closed (the system refused the link); '
              'use Cancel on the page first.')
    try:
        while th.is_alive():
            th.join(0.5)
    except KeyboardInterrupt:
        pass
    srv.jobs.cancel()
    srv.shutdown()


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>OpenImplant</title>
<style>
:root { --bg:#f6f7f9; --card:#ffffff; --ink:#1c2330; --dim:#5d6878; --line:#d5dae2; --accent:#1f5fbf; --bad:#b3261e; --ok:#1b7a3d; --band:#1f5fbf33; --amo:#e0a80033; }
@media (prefers-color-scheme: dark) { :root { --bg:#14171c; --card:#1d2128; --ink:#e6e9ee; --dim:#9aa5b5; --line:#343b47; --accent:#6ea8ff; --bad:#ff8a80; --ok:#6fd08c; --band:#6ea8ff33; --amo:#e0a80040; } }
* { box-sizing:border-box; } body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.45 system-ui, "Segoe UI", sans-serif; }
header { padding:14px 20px; border-bottom:1px solid var(--line); background:var(--card); } header h1 { margin:0; font-size:19px; } header p { margin:2px 0 0; color:var(--dim); font-size:13px; }
main { display:grid; grid-template-columns:minmax(300px, 400px) 1fr; gap:16px; padding:16px 20px; max-width:1500px; } @media (max-width:900px) { main { grid-template-columns:1fr; } }
.card { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:14px 16px; margin-bottom:16px; }
h2 { font-size:15px; margin:0 0 10px; } label { display:block; font-size:13px; color:var(--dim); margin:8px 0 2px; } label b { color:var(--ink); font-weight:600; }
input, select { width:100%; padding:6px 8px; font:inherit; color:var(--ink); background:var(--bg); border:1px solid var(--line); border-radius:5px; }
input[type=checkbox] { width:auto; margin-right:6px; } .row { display:grid; grid-template-columns:1fr 1fr; gap:10px; } .hint { font-size:12px; color:var(--dim); margin-top:2px; }
button { font:inherit; padding:8px 16px; border-radius:6px; border:1px solid var(--accent); background:var(--accent); color:#fff; cursor:pointer; } button.plain { background:transparent; color:var(--accent); } button:disabled { opacity:.5; cursor:default; }
details { margin-top:10px; } summary { cursor:pointer; color:var(--accent); font-size:13px; }
#msg { white-space:pre-wrap; font-size:13px; margin-top:10px; } .bad { color:var(--bad); } .ok { color:var(--ok); }
pre { background:var(--bg); border:1px solid var(--line); border-radius:6px; padding:8px 10px; font:12px/1.4 Consolas, monospace; white-space:pre-wrap; max-height:260px; overflow:auto; margin:6px 0 0; }
table { border-collapse:collapse; font-size:14px; } td { padding:3px 14px 3px 0; vertical-align:top; overflow-wrap:anywhere; } td:first-child { color:var(--dim); overflow-wrap:normal; }
main > div { min-width:0; } #chart, #map { overflow-x:auto; } #chart svg, #map svg { min-width:560px; } .hint, .note, #msg, #runs label { overflow-wrap:anywhere; }
svg text { fill:var(--ink); font:12px system-ui, sans-serif; } .note { font-size:13px; margin:4px 0; padding-left:10px; border-left:3px solid var(--line); }
#runs label { display:flex; align-items:center; color:var(--ink); margin:3px 0; font-size:13px; }
</style></head><body>
<header><h1>OpenImplant &ndash; implant into a silicon crystal</h1>
<p>Runs on this computer only. Fill in the implant, press Run, and the depth profile is drawn when the run has finished. Empty fields use the program's own defaults.</p></header>
<main><div>
<form class="card" id="form" onsubmit="return false">
<h2>The implant</h2>
<label><b>Target</b></label><select id="target"><option value="crystal">silicon crystal (channeling and dose effects)</option><option value="amorphous">amorphous layers (SRIM-type physics, no channeling)</option><option value="trimin">a TRIM.IN file made by SRIM (amorphous, no channeling)</option></select>
<div id="crystal_fields">
<div class="row"><div><label><b>Ion</b></label><select id="ion"><option>B</option><option>P</option><option>As</option><option>BF2</option><option value="other">other&hellip;</option></select>
<input id="ion_other" placeholder="element symbol, e.g. Sb" style="display:none;margin-top:4px"></div>
<div><label><b>Energy</b> (keV)</label><input id="kev" inputmode="decimal" placeholder="e.g. 35"></div></div>
<div class="row"><div><label><b>Dose</b> (ions per cm&sup2;)</label><input id="dose" placeholder="e.g. 1e13"></div>
<div><label><b>Depth of the simulated crystal</b> (&Aring;)</label><input id="depth" placeholder="required, e.g. 20000"></div></div>
<div class="hint">The depth must be larger than the deepest ion (10 &Aring; = 1 nm). The program warns if ions leave through the back.</div>
<div class="row"><div><label><b>Tilt</b> (degrees)</label><input id="tilt"></div><div><label><b>Twist / rotation</b> (degrees)</label><input id="twist"></div></div>
<div class="row"><div><label><b>Oxide on top</b> (&Aring;)</label><input id="oxide"></div><div><label><b>Beam divergence</b> (degrees)</label><input id="divergence"></div></div>
<label><b>Setting (preset)</b></label><select id="preset"><option value="">none (program default)</option><option value="boron_imsil">boron_imsil (boron)</option><option value="phosphorus_imsil">phosphorus_imsil (phosphorus)</option><option value="arsenic_weak">arsenic_weak (arsenic)</option></select>
<div class="hint">A preset is a published calibration for one ion; README.md lists what each was checked against.</div>
<div id="bf2box" style="display:none"><label><b>BF2: source of the damage numbers</b></label><select id="bf2_damage"><option value="">not given</option><option value="bohmayr">bohmayr</option></select>
<div class="hint">Only the boron atom of the molecule is followed; there is no fluorine profile.</div></div>
<label style="margin-top:10px"><input type="checkbox" id="no_damage"> <b>No damage build-up</b> (perfect crystal for every ion; for low doses)</label>
<label><input type="checkbox" id="save_ions"> <b>Keep the ion positions</b> (needed for the map at a mask edge; one more file, ions.npz)</label>
<div class="row"><div><label><b>Number of simulated ions</b></label><input id="ions"></div><div><label><b>Bin width of the profile</b> (&Aring;)</label><input id="bin"></div></div>
<details><summary>More options</summary>
<div class="row"><div><label>Wafer orientation</label><select id="wafer"><option value="">(100), the default</option><option>110</option><option>111</option></select></div>
<div><label>Flat direction u,v,w</label><input id="flat" placeholder="needed for 110 / 111, e.g. 0,0,1"></div></div>
<div class="row"><div><label>Divergence model</label><select id="divergence_model"><option>gaussian</option><option>cone</option></select></div>
<div><label>Temperature (K)</label><input id="temperature" placeholder="program default"></div></div>
<div class="row"><div><label>Dose steps of the damage model</label><input id="steps"></div><div><label>Threads</label><input id="threads" placeholder="all"></div></div>
<div class="row"><div><label>Random seed, first number</label><input id="seed1"></div><div><label>Random seed, second number</label><input id="seed2"></div></div>
<div class="row"><div><label>f_rec</label><input id="f_rec" placeholder="program default"></div><div><label>N_sat (cm&#8315;&sup3;)</label><input id="n_sat" placeholder="program default"></div></div>
<div class="row"><div><label>rho_dechannel (cm&#8315;&sup3;)</label><input id="rho_dechannel" placeholder="program default"></div><div><label>Amorphous criterion (cm&#8315;&sup3;)</label><input id="amorphous_density" placeholder="program default"></div></div>
<label>Second implant into the wafer of an earlier run (starts from its damage)</label>
<div class="row"><select id="prior_run"><option value="">no earlier run</option></select><select id="prior_rule"><option value="">rule: not given</option><option>continue</option><option>sum</option></select></div>
<div class="hint">Same depth and oxide as the earlier run; use another random seed. Experimental (README.md).</div>
</details>
</div>
<div id="amo_fields" style="display:none">
<div class="hint">Every ion sees the same undamaged amorphous target: no channeling, no dose effect. In crystalline silicon real profiles reach deeper. Lay a run of each kind over the other to see the difference.</div>
<div class="row"><div><label><b>Ion</b> (element symbol, or a molecule such as BF2)</label><input id="a_ion" placeholder="e.g. B"></div>
<div><label><b>Energy</b> (keV)</label><input id="a_kev" inputmode="decimal" placeholder="e.g. 35"></div></div>
<div class="row"><div><label><b>Dose</b> (ions per cm&sup2;)</label><input id="a_dose" placeholder="e.g. 1e13"></div>
<div><label><b>Substrate material</b></label><input id="a_substrate" placeholder="required, e.g. Si"></div></div>
<div class="hint">Materials: an element (Si, Ge, W), a formula with a known density (SiO2, Si3N4) or a compound name of the SRIM dictionary. Compared with the reference: Si, Ge, SiO2, Si3N4, W.</div>
<label><b>Layers on top of the substrate</b>, from the surface down (leave empty for none)</label>
<div class="row"><input id="a_mat1" placeholder="layer 1 material, e.g. SiO2" aria-label="layer 1 material"><input id="a_w1" placeholder="thickness in &Aring;" aria-label="layer 1 thickness in Angstrom"></div>
<div class="row" style="margin-top:4px"><input id="a_mat2" placeholder="layer 2 material" aria-label="layer 2 material"><input id="a_w2" placeholder="thickness in &Aring;" aria-label="layer 2 thickness in Angstrom"></div>
<div class="row" style="margin-top:4px"><input id="a_mat3" placeholder="layer 3 material" aria-label="layer 3 material"><input id="a_w3" placeholder="thickness in &Aring;" aria-label="layer 3 thickness in Angstrom"></div>
<div class="row"><div><label><b>Tilt</b> (degrees)</label><input id="a_tilt"></div><div><label><b>Twist / rotation</b> (degrees)</label><input id="a_twist"></div></div>
<div class="row"><div><label><b>Number of simulated ions</b> (per atom of a molecule)</label><input id="a_ions"></div>
<div><label><b>Damage calculation</b></label><select id="a_calc"><option value="1">1: quick estimate (Kinchin-Pease)</option><option value="2">2: full cascades (slower)</option></select></div></div>
<details><summary>More options</summary>
<div class="row"><div><label>Substrate thickness (&Aring;)</label><input id="a_width" placeholder="chosen by the program"></div><div><label>Number of depth bins</label><input id="a_bins"></div></div>
<div class="row"><div><label>Random seed, first number</label><input id="a_seed1"></div><div><label>Random seed, second number</label><input id="a_seed2"></div></div>
<label>Threads</label><input id="a_threads" placeholder="all">
</details>
</div>
<div id="trim_fields" style="display:none">
<div class="hint">Runs an input file of SRIM as it is (calculation types 1, 2 and 3), with this program's fast engine. The target is amorphous: no channeling, no dose effect. The file is not changed and stays on this computer.</div>
<label><b>The TRIM.IN file</b></label><input type="file" id="t_file">
<div class="row"><div><label><b>Number of simulated ions</b></label><input id="t_ions" placeholder="the number in the file"></div>
<div><label><b>Dose for the chart</b> (ions per cm&sup2;)</label><input id="t_dose" placeholder="e.g. 1e15"></div></div>
<div class="hint">A TRIM.IN has no dose. The dose given here only scales the curve in the chart (stopped ions per &Aring; and ion &times; dose &times; 1e8); the files of the run do not contain it. Without a dose the run is made and its numbers are shown, but no curve is drawn.</div>
<label>Threads</label><input id="t_threads" placeholder="all">
</div>
<div style="margin-top:14px;display:flex;gap:10px;align-items:center"><button id="run">Run</button><button id="cancel" class="plain" disabled>Cancel</button><progress id="bar" max="1" value="0" style="display:none;width:160px"></progress><span id="clock" class="hint"></span></div>
<div id="msg"></div>
</form>
<div class="card"><h2>Finished runs</h2><div class="hint">Tick runs to draw them together.</div><div id="runs"></div><div class="hint" id="where"></div></div>
</div>
<div><div class="card"><h2>Depth profile</h2><div id="chart"><div class="hint">No run shown yet.</div></div>
<div class="hint">Concentration against depth, logarithmic scale. Vertical bars: statistical error (one standard error, from 20 groups of ions; for a TRIM.IN run the number of groups is in its table). Shaded: amorphous layer(s) of the last run shown (crystal runs).</div></div>
<div class="card" id="numbers" style="display:none"><h2>Numbers of this run</h2><div id="tbl"></div><div id="notes"></div><div class="hint" id="cmd"></div></div>
<div class="card"><h2>Two-dimensional map at a mask edge</h2>
<div class="hint">Made from a finished run that kept its ion positions: the wafer is flat, a mask with a straight edge covers part of it, and the picture shows the dopant in the cross-section across that edge. Tilt, twist and dose are those of the run. Nothing is pre-filled: every value but the last is needed.</div>
<label><b>Run</b></label><select id="map_run"><option value="">choose a finished run</option></select>
<div id="map_none" class="hint"></div>
<div id="map_form" style="display:none">
<div class="row"><div><label><b>Open region (not covered by the mask), from</b> (&Aring;)</label><input id="m_open_from" placeholder="a number, or -inf for no mask on this side"></div>
<div><label><b>Open region, to</b> (&Aring;)</label><input id="m_open_to" placeholder="a number, or inf for no mask on this side"></div></div>
<div class="row"><div><label><b>Angle between the mask edge and the wafer flat</b> (degrees)</label><input id="m_edge_angle"></div>
<div><label><b>Mask thickness</b> (&Aring;; 0 = no shadow)</label><input id="m_mask_thickness"></div></div>
<div class="hint">(100) wafer: 0 = edge along &lt;110&gt;, 45 = along &lt;100&gt;. A beam whose twist equals this angle is tilted towards larger lateral positions.</div>
<div class="row"><div><label><b>Picture: lateral position from</b> (&Aring;)</label><input id="m_lat_from"></div><div><label><b>Picture: lateral position to</b> (&Aring;)</label><input id="m_lat_to"></div></div>
<div class="row"><div><label><b>Lateral bin width</b> (&Aring;)</label><input id="m_lat_bin"></div><div><label><b>Depth bin width</b> (&Aring;)</label><input id="m_dep_bin"></div></div>
<div class="row"><div><label><b>Picture: depth from</b> (&Aring;)</label><input id="m_dep_from"></div><div><label><b>Picture: depth to</b> (&Aring;)</label><input id="m_dep_to"></div></div>
<div class="row"><div><label>For a run with damage build-up</label><select id="m_lateral_damage"><option value="">not given (such a run is refused)</option><option value="uniform">uniform: its damage profile is taken to hold everywhere</option></select></div>
<div><label>Concentration whose reach under the mask is reported (cm&#8315;&sup3;, optional)</label><input id="m_level"></div></div>
<div style="margin-top:12px"><button id="map_go">Draw the map</button></div>
</div>
<div id="map_msg" class="hint" style="white-space:pre-wrap"></div>
<div id="map"></div><div class="hint" id="map_hint" style="display:none">Colour = concentration on a logarithmic scale. Single dark cells far from the rest are single simulated ions, not a result. Lower picture: the dopant per cm&sup2; at each lateral position.</div><div id="map_tbl"></div><div id="map_notes"></div><div class="hint" id="map_cmd"></div></div>
<div class="card"><h2>What the program printed</h2><pre id="log">(nothing yet)</pre></div></div>
</main>
<script>
const TOKEN = "__TOKEN__"; const $ = id => document.getElementById(id);
const FIELDS = ['kev','dose','depth','tilt','twist','oxide','divergence','divergence_model','temperature','ions','bin','steps','preset','bf2_damage','f_rec','n_sat','rho_dechannel','amorphous_density','prior_rule','threads','wafer','flat','seed1','seed2','prior_run'];
let current = null, timer = null, shown = [], cache = {};
async function api(path, body) {
  const r = await fetch(path, {method: body === undefined ? 'GET' : 'POST', headers: {'X-Token': TOKEN, 'Content-Type': 'application/json'}, body: body === undefined ? undefined : JSON.stringify(body)});
  const j = await r.json(); if (!r.ok) throw new Error(j.error || r.statusText); return j;
}
function esc(s) { return String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function say(text, cls) { $('msg').textContent = text; $('msg').className = cls || ''; }
const AFIELDS = ['a_ion', 'a_kev', 'a_dose', 'a_substrate', 'a_mat1', 'a_w1', 'a_mat2', 'a_w2', 'a_mat3', 'a_w3', 'a_tilt', 'a_twist', 'a_ions', 'a_calc', 'a_width', 'a_bins', 'a_seed1', 'a_seed2', 'a_threads'];
$('target').onchange = () => { const t = $('target').value; $('crystal_fields').style.display = t === 'crystal' ? '' : 'none'; $('amo_fields').style.display = t === 'amorphous' ? '' : 'none'; $('trim_fields').style.display = t === 'trimin' ? '' : 'none'; };
$('ion').onchange = () => { $('ion_other').style.display = $('ion').value === 'other' ? '' : 'none'; $('bf2box').style.display = $('ion').value === 'BF2' ? '' : 'none'; };
// every label belongs to the field that follows it (for screen readers and for clicking the label)
document.querySelectorAll('label').forEach(l => { const n = l.nextElementSibling; if (n && (n.tagName === 'INPUT' || n.tagName === 'SELECT') && n.id) l.htmlFor = n.id; });
$('ion_other').setAttribute('aria-label', 'other ion: element symbol'); $('prior_run').setAttribute('aria-label', 'earlier run to start from'); $('prior_rule').setAttribute('aria-label', 'rule for the earlier damage');
async function init() {
  const d = await api('/api/defaults');
  for (const k of ['tilt','twist','oxide','divergence','ions','bin','steps']) $(k).value = d.defaults[k];
  $('divergence_model').value = d.defaults.divergence_model; $('seed1').value = d.defaults.seed[0]; $('seed2').value = d.defaults.seed[1];
  const A = d.amorphous_defaults; for (const k of ['tilt', 'twist', 'ions', 'bins', 'calc']) $('a_' + k).value = A[k]; $('a_seed1').value = A.seed[0]; $('a_seed2').value = A.seed[1];
  $('where').textContent = 'Each run is kept as a folder in ' + d.runs_dir + ' (summary.json, profile.csv, and damage.csv or vacancies.csv; for a TRIM.IN run: summary.json, profiles.csv, ions.csv).';
  await listRuns();
}
async function listRuns() {
  const r = await api('/api/runs'); const box = $('runs'); box.innerHTML = r.runs.length ? '' : '<div class="hint">none yet</div>';
  const sel = $('prior_run'), keep = sel.value; sel.innerHTML = '<option value="">no earlier run</option>';
  for (const run of r.runs) {
    const l = document.createElement('label'); const c = document.createElement('input'); c.type = 'checkbox'; c.checked = shown.includes(run.name);
    c.onchange = () => { if (c.checked) shown.push(run.name); else shown = shown.filter(n => n !== run.name); draw(); };
    l.appendChild(c); l.appendChild(document.createTextNode(run.name)); box.appendChild(l);
    if (run.has_damage) { const o = document.createElement('option'); o.textContent = run.name; sel.appendChild(o); }
  }
  sel.value = keep;
  mapRuns = r.runs; const ms = $('map_run'), mk = ms.value; ms.innerHTML = '<option value="">choose a finished run</option>';
  for (const run of r.runs) { const o = document.createElement('option'); o.value = run.name; o.textContent = run.name + (run.kind === 'amorphous' ? '  (amorphous run)' : run.kind === 'trimin' ? '  (TRIM.IN run)' : run.has_ions ? '' : '  (no ion positions kept)'); ms.appendChild(o); }
  ms.value = mk; mapPick();
}
let mapRuns = [];
function mapPick() {
  const name = $('map_run').value, r = mapRuns.find(q => q.name === name);
  $('map_form').style.display = r && r.has_ions ? '' : 'none';
  $('map_none').textContent = name && r && r.kind === 'amorphous' ? 'The map at a mask edge is made from silicon-crystal runs only; this is an amorphous run.' : name && r && r.kind === 'trimin' ? 'The map at a mask edge is made from silicon-crystal runs only; this is a run of a TRIM.IN file.' : name && !(r && r.has_ions) ? 'This run did not keep its ion positions, so no map can be made from it. Run the implant again with the box "Keep the ion positions" ticked.' : '';
}
$('map_run').onchange = mapPick;
const MAPF = ['open_from', 'open_to', 'edge_angle', 'mask_thickness', 'lat_from', 'lat_to', 'lat_bin', 'dep_from', 'dep_to', 'dep_bin', 'lateral_damage', 'level'];
$('map_go').onclick = async () => {
  const form = {run: $('map_run').value}; for (const k of MAPF) form[k] = $('m_' + k).value;
  $('map_msg').textContent = 'Working ...'; $('map_msg').className = 'hint'; $('map_go').disabled = true;
  try { const r = await api('/api/map', form); $('map_msg').textContent = ''; drawMap(r); }
  catch (e) { $('map_msg').textContent = e.message; $('map_msg').className = 'bad'; }
  $('map_go').disabled = false;
};
const VIR = ['#440154', '#3b528b', '#21918c', '#5ec962', '#fde725'];
function vir(t) {
  t = Math.max(0, Math.min(1, t)) * 4; const i = Math.min(3, Math.floor(t)), f = t - i; let s = '#';
  for (let k = 1; k < 7; k += 2) { const v = Math.round(parseInt(VIR[i].substr(k, 2), 16) * (1 - f) + parseInt(VIR[i + 1].substr(k, 2), 16) * f); s += (v < 16 ? '0' : '') + v.toString(16); }
  return s;
}
function ticks(a, b) { const st = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000].find(v => (b - a) / v <= 10) || 5000; const out = []; for (let v = Math.ceil(a / st - 1e-9) * st; v <= b + 1e-9; v += st) out.push(Math.round(v * 1000) / 1000); return out; }
function drawMap(r) {
  const I = r.info, M = r.map, D = r.lateral, lat = I.lateral.split(',').map(Number), dep = I.depth.split(',').map(Number);
  const W = 900, H = 480, L = 70, R = 16, T = 40, B = 92, u0 = lat[0] / 10, u1 = lat[1] / 10, x0 = dep[0] / 10, x1 = dep[1] / 10, du = lat[2] / 10, dx = dep[2] / 10;
  const X = v => L + (W - L - R) * (v - u0) / (u1 - u0), Y = v => T + (H - T - B) * (v - x0) / (x1 - x0), peak = I.peak_concentration_cm3;
  const f = (v, p) => Number(v).toPrecision(p || 3), side = v => v === null ? 'no mask on this side' : (Math.round(v) / 10) + ' nm';
  let s = '';
  if (!(peak > 0)) s = '<div class="hint">The map is empty: no ion stopped inside the picture.</div>';
  else {
    const hi = Math.ceil(Math.log10(peak) + 0.02), lo = hi - 5, cw = ((W - L - R) * du / (u1 - u0) + 0.4).toFixed(1), ch = ((H - T - B) * dx / (x1 - x0) + 0.4).toFixed(1);
    s = '<svg viewBox="0 0 ' + W + ' ' + H + '" width="100%" role="img" aria-label="map of the concentration at the mask edge"><defs><linearGradient id="virg">' + VIR.map((c, i) => '<stop offset="' + (i * 25) + '%" stop-color="' + c + '"/>').join('') + '</linearGradient></defs>';
    s += '<rect x="' + L + '" y="' + T + '" width="' + (W - L - R) + '" height="' + (H - T - B) + '" fill="var(--bg)"/>';
    for (let i = 0; i < M.concentration_cm3.length; i++) {
      const c = M.concentration_cm3[i]; if (!(c > 0)) continue; const lg = Math.log10(c); if (lg < lo) continue;
      s += '<rect x="' + X(M.lateral_A[i] / 10 - du / 2).toFixed(1) + '" y="' + Y(M.depth_A[i] / 10 - dx / 2).toFixed(1) + '" width="' + cw + '" height="' + ch + '" fill="' + vir((lg - lo) / (hi - lo)) + '"/>';
    }
    for (const v of ticks(u0, u1)) s += '<line x1="' + X(v) + '" x2="' + X(v) + '" y1="' + (H - B) + '" y2="' + (H - B + 5) + '" stroke="var(--dim)"/><text x="' + X(v) + '" y="' + (H - B + 18) + '" text-anchor="middle">' + v + '</text>';
    for (const v of ticks(x0, x1)) s += '<line x1="' + (L - 5) + '" x2="' + L + '" y1="' + Y(v) + '" y2="' + Y(v) + '" stroke="var(--dim)"/><text x="' + (L - 8) + '" y="' + (Y(v) + 4) + '" text-anchor="end">' + v + '</text>';
    const a = I.opening_A[0], b = I.opening_A[1], a2 = I.opening_after_shadow_A[0], b2 = I.opening_after_shadow_A[1];
    const bar = (p, q) => { if (q > p) s += '<rect x="' + X(p) + '" y="' + (T - 18) + '" width="' + (X(q) - X(p)) + '" height="16" fill="var(--dim)"/><text x="' + ((X(p) + X(q)) / 2) + '" y="' + (T - 6) + '" text-anchor="middle" style="fill:var(--card)">' + (X(q) - X(p) > 50 ? 'mask' : '') + '</text>'; };
    if (a !== null) bar(u0, Math.min(Math.max(a / 10, u0), u1)); if (b !== null) bar(Math.max(Math.min(b / 10, u1), u0), u1);
    const p2 = Math.max(a2 === null ? u0 : a2 / 10, u0), q2 = Math.min(b2 === null ? u1 : b2 / 10, u1);
    if (q2 > p2) s += '<line x1="' + X(p2) + '" x2="' + X(q2) + '" y1="' + (T - 1) + '" y2="' + (T - 1) + '" stroke="var(--accent)" stroke-width="3"/>';
    s += '<text x="' + L + '" y="14">Grey bars: the mask. Blue line: where the beam reaches the wafer surface.</text>';
    s += '<text x="' + ((L + W - R) / 2) + '" y="' + (H - B + 36) + '" text-anchor="middle">lateral position (nm)</text><text transform="translate(16,' + ((T + H - B) / 2) + ') rotate(-90)" text-anchor="middle">depth below the surface (nm)</text>';
    s += '<rect x="' + L + '" y="' + (H - 36) + '" width="300" height="10" fill="url(#virg)"/>';
    for (let k = lo; k <= hi; k++) s += '<text x="' + (L + 300 * (k - lo) / (hi - lo)) + '" y="' + (H - 10) + '" text-anchor="middle">1e' + k + '</text>';
    s += '<text x="' + (L + 322) + '" y="' + (H - 27) + '">atoms per cm&#179; (cells below 1e' + lo + ' are not coloured)</text>';
    s += '<rect x="' + L + '" y="' + T + '" width="' + (W - L - R) + '" height="' + (H - T - B) + '" fill="none" stroke="var(--dim)"/></svg>';
    const dmax = Math.max.apply(null, D.dose_cm2.map((d, i) => d + D.stderr_cm2[i])), H2 = 230, T2 = 14, B2 = 44, Y2 = v => T2 + (H2 - T2 - B2) * (1 - v / dmax);
    if (dmax > 0) {
      let path = '', bars = '';
      D.dose_cm2.forEach((d, i) => { const x = X(D.lateral_A[i] / 10).toFixed(1); path += (i ? 'L' : 'M') + x + ' ' + Y2(d).toFixed(1); bars += 'M' + x + ' ' + Y2(d + D.stderr_cm2[i]).toFixed(1) + 'V' + Y2(Math.max(0, d - D.stderr_cm2[i])).toFixed(1); });
      s += '<svg viewBox="0 0 ' + W + ' ' + H2 + '" width="100%" role="img" aria-label="dose against lateral position">';
      for (const v of [0, 0.5, 1]) s += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + Y2(v * dmax) + '" y2="' + Y2(v * dmax) + '" stroke="var(--line)"/><text x="' + (L - 8) + '" y="' + (Y2(v * dmax) + 4) + '" text-anchor="end">' + (v ? (v * dmax).toExponential(1) : '0') + '</text>';
      for (const v of ticks(u0, u1)) s += '<text x="' + X(v) + '" y="' + (H2 - B2 + 16) + '" text-anchor="middle">' + v + '</text>';
      s += '<path d="' + bars + '" stroke="var(--accent)" stroke-opacity=".45" fill="none"/><path d="' + path + '" stroke="var(--accent)" stroke-width="1.8" fill="none"/>';
      s += '<text x="' + ((L + W - R) / 2) + '" y="' + (H2 - 8) + '" text-anchor="middle">lateral position (nm): dopant per cm&#178; inside the depth range of the picture, with its statistical error</text>';
      s += '<rect x="' + L + '" y="' + T2 + '" width="' + (W - L - R) + '" height="' + (H2 - T2 - B2) + '" fill="none" stroke="var(--dim)"/></svg>';
    }
  }
  $('map').innerHTML = s; $('map_hint').style.display = '';
  let rows = [['Run', esc(I.ion) + ', ' + I.energy_keV + ' keV, ' + f(I.dose_cm2) + ' per cm&sup2;, tilt ' + I.tilt_deg + '&deg;, twist ' + I.twist_deg + '&deg;, ' + I.ions + ' ions'],
    ['Open region as given', side(I.opening_A[0]) + ' to ' + side(I.opening_A[1])], ['Open region after the shadow of the mask', side(I.opening_after_shadow_A[0]) + ' to ' + side(I.opening_after_shadow_A[1])],
    ['Mask', (I.mask_thickness_A / 10) + ' nm thick, edge at ' + I.edge_angle_deg + '&deg; to the flat'], ['Highest concentration in the picture', f(peak) + ' per cm&sup3;'], ['Errors', esc(I.errors)]];
  if (I.reach) {
    for (const k of ['under_the_mask_below_A', 'under_the_mask_above_B']) { const q = I.reach[k]; if (!q) continue;
      rows.push([f(I.reach.level_cm3) + ' per cm&sup3; reaches under the mask edge at ' + (q.mask_edge_A / 10) + ' nm', q.reach_A === null ? 'not reached there' : (q.reach_A / 10).toFixed(1) + ' nm' + (q.stderr_A === null ? ' (no error available)' : ' &plusmn; ' + (q.stderr_A / 10).toFixed(1) + ' nm')]); }
    rows.push(['<span class="bad">Caution on the reach</span>', esc(I.reach.caution)]);
  }
  $('map_tbl').innerHTML = '<table>' + rows.map(q => '<tr><td>' + q[0] + '</td><td>' + q[1] + '</td></tr>').join('') + '</table>';
  $('map_notes').innerHTML = (I.notes || []).map(t => '<div class="note">Note of the program: ' + esc(t) + '</div>').join('');
  $('map_cmd').textContent = 'The same map from a terminal: ' + r.command + '   (files: mask2d.json, mask2d.csv, mask2d_lateral.csv, mask2d.npz in the folder of the run)';
}
$('run').onclick = async () => {
  const form = {ion: $('ion').value === 'other' ? $('ion_other').value : $('ion').value, no_damage: $('no_damage').checked, save_ions: $('save_ions').checked};
  for (const k of FIELDS) form[k] = $(k).value;
  if ($('target').value === 'amorphous') { for (const k in form) delete form[k]; form.target = 'amorphous'; for (const k of AFIELDS) form[k] = $(k).value; }
  if ($('target').value === 'trimin') {
    const fl = $('t_file').files[0];
    if (!fl) { say('Choose a TRIM.IN file first.', 'bad'); return; }
    if (fl.size > 50000) { say('This file has ' + fl.size + ' bytes: it is not a TRIM.IN (they have a few thousand).', 'bad'); return; }
    let bin = ''; for (const b of new Uint8Array(await fl.arrayBuffer())) bin += String.fromCharCode(b);
    for (const k in form) delete form[k]; form.target = 'trimin'; form.t_file = btoa(bin); for (const k of ['t_ions', 't_dose', 't_threads']) form[k] = $(k).value;
  }
  currentKind = $('target').value;
  try { const r = await api('/api/run', form); current = r.name; say('Running: ' + r.name); $('run').disabled = true; $('cancel').disabled = false; poll(); }
  catch (e) { say(e.message, 'bad'); }
};
$('cancel').onclick = async () => { try { await api('/api/cancel', {}); } catch (e) { say(e.message, 'bad'); } };
function dur(s) { return s < 90 ? Math.max(1, Math.round(s)) + ' s' : Math.round(s / 60) + ' min'; }
let currentKind = '';
function progressText(p) {
  const bar = $('bar');
  if (p && p.kind === 'steps') { bar.style.display = ''; bar.max = p.total; bar.value = p.done;
    return ' - dose step ' + p.done + ' of ' + p.total + (p.seconds_left === null ? '' : ', about ' + dur(p.seconds_left) + ' left (an estimate)'); }
  bar.style.display = 'none';
  if (p && p.kind === 'stage') return ' - ' + (p.stage === 'pilot' ? 'short run that sizes the substrate' : 'main run') + ', atom ' + p.k + ' of ' + p.m + ' (' + p.symbol + '); how far it is inside this step is not known';
  return currentKind === 'trimin' ? ' - a TRIM.IN run is one piece of work: there are no steps to report' : ' - preparing (no step finished yet)';
}
async function poll() {
  clearTimeout(timer); if (!current) return;
  let s; try { s = await api('/api/status?name=' + encodeURIComponent(current)); } catch (e) { say(e.message, 'bad'); return; }
  $('log').textContent = s.log || '(nothing yet)';
  if (s.state === 'running') { $('clock').textContent = 'running for ' + Math.round(s.seconds) + ' s' + progressText(s.progress); timer = setTimeout(poll, 1000); return; }
  $('clock').textContent = ''; $('bar').style.display = 'none'; $('run').disabled = false; $('cancel').disabled = true;
  if (s.state === 'done') { say('Finished: ' + current, 'ok'); shown = shown.filter(n => n !== current); shown.push(current); await listRuns(); draw(); }
  else if (s.state === 'cancelled') say('Cancelled.', 'bad');
  else say('The program stopped with this message:\n' + (s.message || '(no message)') + '\n(Everything it printed is in the box "What the program printed".)' + (currentKind === 'trimin' ? '\nIf the message is about converting or reading a value, the file is probably not a TRIM.IN as SRIM writes it.' : ''), 'bad');
}
async function get(name) { if (!cache[name]) cache[name] = await api('/api/result?name=' + encodeURIComponent(name)); return cache[name]; }
const COLORS = ['#1f77b4', '#d62728', '#2ca02c', '#9467bd', '#ff7f0e', '#17becf', '#8c564b'];
const TRIM_NAMES = {range: 'Mean depth of the stopped ions', straggling: 'Straggling in depth', lateral: 'Mean sideways distance', lateral_straggling: 'Sideways straggling', radial: 'Mean radial distance', radial_straggling: 'Radial straggling',
  vacancies: 'Vacancies', displacements: 'Displacements', replacements: 'Replacement collisions', interstitials: 'Interstitials', sputtered: 'Sputtered atoms', backscattered: 'Ions scattered back', transmitted: 'Ions that left through the back'};
function trimNumbers(d) {
  const m = d.summary, f = v => Number(v).toPrecision(4), g = d.groups;
  let rows = [['Run', esc(d.name)], ['Ion and energy, read from the file', 'atomic number ' + m.ion_z + ', mass ' + Number(m.ion_mass).toPrecision(6) + ' u, ' + m.energy_keV + ' keV, angle to the surface normal ' + m.angle_deg + '&deg;'],
    ['Target', 'amorphous layers as described in the file: no channeling, no dose effect'],
    ['Simulated ions, time', m.ions + ', ' + f(m.seconds) + ' s'], ['Damage calculation', m.calculation_type === 1 ? 'quick estimate (Kinchin-Pease)' : m.calculation_type === 2 ? 'full cascades' : m.calculation_type === 3 ? 'monolayer steps' : 'type ' + m.calculation_type]];
  for (const k in m.results) { const q = m.results[k], u = q.unit === 'A' ? ' &Aring;' : q.unit === 'fraction' ? ' (fraction of the ions)' : q.unit === '/ion' ? ' per ion' : ' ' + esc(q.unit);
    rows.push([TRIM_NAMES[k] || esc(k), f(q.value) + (q.stderr === null ? '' : ' &plusmn; ' + Number(q.stderr).toPrecision(2)) + u]); }
  rows.push(['Dose for the chart', d.dose_cm2 ? f(d.dose_cm2) + ' per cm&sup2; (given in the page; it only scales the curve and is not in the files of the run)' : 'none given: no curve']);
  if (d.window_A) rows.push(['Depth range of the profile', 'The file sets a plot window from ' + d.window_A[0] + ' to ' + d.window_A[1] + ' &Aring;: the curve and profiles.csv cover only this range; ions that stopped outside it are not in the curve.']);
  rows.push(['Errors', g >= 2 ? 'one standard error, from ' + g + ' groups of ions' + (g < 20 ? ' (fewer than the usual 20, because the run has fewer than 1280 ions: the errors themselves are uncertain)' : '') : '<span class="bad">none: the run is too small to form an error (fewer than 2 groups of 64 ions). Run more ions.</span>']);
  rows.push(['Files', esc(d.folder) + ' (summary.json, profiles.csv, ions.csv, and the TRIM.IN as it was given)']);
  if (m.results.transmitted && m.results.transmitted.value > 0.001) rows.push(['<span class="bad">Note</span>', '<span class="bad">' + (100 * m.results.transmitted.value).toFixed(2) + ' % of the ions left through the back of the target described in the file.</span>']);
  $('tbl').innerHTML = '<table>' + rows.map(r => '<tr><td>' + r[0] + '</td><td>' + r[1] + '</td></tr>').join('') + '</table>';
  $('notes').innerHTML = ''; $('cmd').textContent = d.command ? 'The same run from a terminal: ' + d.command : ''; $('numbers').style.display = '';
}
async function draw() {
  if (!shown.length) { $('chart').innerHTML = '<div class="hint">No run shown yet.</div>'; $('numbers').style.display = 'none'; return; }
  let data; try { data = await Promise.all(shown.map(get)); } catch (e) { say(e.message, 'bad'); return; }
  let top = 0, xmax = 0; const curves = [];
  for (const d of data) {
    if (d.kind === 'trimin') { if (d.profile) curves.push({name: d.name, x: d.profile.depth_A, c: d.profile.concentration_cm3, e: d.profile.stderr_cm3.map(v => v || 0)}); }
    else if (d.summary.kind === 'amorphous') for (const q of d.summary.species) curves.push({name: d.name + (d.summary.species.length > 1 ? ', ' + q.symbol : ''), x: d.profile.depth_A, c: d.profile[q.symbol + '_cm3'], e: d.profile[q.symbol + '_stderr_cm3']});
    else curves.push({name: d.name, x: d.profile.depth_A, c: d.profile.concentration_cm3, e: d.profile.stderr_cm3});
  }
  for (const d of curves) d.c.forEach((c, i) => { if (c > 0) { top = Math.max(top, c); xmax = Math.max(xmax, d.x[i]); } });
  const lastRun = data[data.length - 1];
  if (!(top > 0) && lastRun.kind === 'trimin') { $('chart').innerHTML = '<div class="hint">' + (lastRun.profile ? 'The profile is empty (no ion stopped in the target).' : 'No curve: this TRIM.IN run was made without a dose for the chart. Its numbers are below.') + '</div>'; trimNumbers(lastRun); return; }
  if (!(top > 0)) { $('chart').innerHTML = '<div class="hint">The profile is empty (no ion stopped in the crystal).</div>'; return; }
  const W = 900, H = 460, L = 70, R = 16, T = 14, B = 46; const hi = Math.ceil(Math.log10(top) + 0.05), lo = hi - 6; xmax = xmax / 10 * 1.03;
  const X = nm => L + (W - L - R) * nm / xmax, Y = lg => T + (H - T - B) * (hi - lg) / (hi - lo);
  let s = '<svg viewBox="0 0 ' + W + ' ' + H + '" width="100%" role="img" aria-label="depth profile">';
  const last = data[data.length - 1];
  for (const a of (last.summary.amorphous_layers_A || [])) s += '<rect x="' + X(Math.min(a[0] / 10, xmax)) + '" y="' + T + '" width="' + Math.max(0, X(Math.min(a[1] / 10, xmax)) - X(Math.min(a[0] / 10, xmax))) + '" height="' + (H - T - B) + '" fill="var(--amo)"/>';
  for (let k = lo; k <= hi; k++) s += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + Y(k) + '" y2="' + Y(k) + '" stroke="var(--line)"/><text x="' + (L - 8) + '" y="' + (Y(k) + 4) + '" text-anchor="end">1e' + k + '</text>';
  const step = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000].find(v => xmax / v <= 10) || 5000;
  for (let v = 0; v <= xmax; v += step) s += '<line x1="' + X(v) + '" x2="' + X(v) + '" y1="' + T + '" y2="' + (H - B) + '" stroke="var(--line)"/><text x="' + X(v) + '" y="' + (H - B + 16) + '" text-anchor="middle">' + v + '</text>';
  s += '<text x="' + ((L + W - R) / 2) + '" y="' + (H - 8) + '" text-anchor="middle">depth below the surface (nm)</text><text transform="translate(16,' + ((T + H - B) / 2) + ') rotate(-90)" text-anchor="middle">concentration (atoms per cm&#179;)</text>';
  curves.forEach((d, n) => {
    const col = COLORS[n % COLORS.length]; let path = '', pen = false, bars = '';
    d.c.forEach((c, i) => {
      const nm = d.x[i] / 10, e = d.e[i];
      if (!(c > 0) || Math.log10(c) < lo) { pen = false; return; }
      path += (pen ? 'L' : 'M') + X(nm).toFixed(1) + ' ' + Y(Math.log10(c)).toFixed(1); pen = true;
      const up = Math.min(hi, Math.log10(c + e)), dn = c - e > 0 ? Math.max(lo, Math.log10(c - e)) : lo;
      bars += 'M' + X(nm).toFixed(1) + ' ' + Y(up).toFixed(1) + 'V' + Y(dn).toFixed(1);
    });
    s += '<path d="' + bars + '" stroke="' + col + '" stroke-opacity=".45" fill="none"/><path d="' + path + '" stroke="' + col + '" stroke-width="1.8" fill="none"/>';
    s += '<rect x="' + (L + 12) + '" y="' + (T + 8 + 18 * n) + '" width="14" height="3" fill="' + col + '"/><text x="' + (L + 32) + '" y="' + (T + 14 + 18 * n) + '">' + esc(d.name) + '</text>';
  });
  s += '<rect x="' + L + '" y="' + T + '" width="' + (W - L - R) + '" height="' + (H - T - B) + '" fill="none" stroke="var(--dim)"/></svg>';
  $('chart').innerHTML = s;
  if (last.kind === 'trimin') { trimNumbers(last); return; }
  const m = last.summary, f = (v, p) => Number(v).toPrecision(p || 4);
  if (m.kind === 'amorphous') {
    let rows = [['Run', esc(last.name)], ['Implant', esc(m.ion) + ', ' + m.energy_keV + ' keV, ' + f(m.dose_cm2, 3) + ' per cm&sup2;, tilt ' + m.tilt_deg + '&deg;, twist ' + m.twist_deg + '&deg;'],
      ['Target (amorphous), from the surface down', m.layers.map(l => esc(l.name) + ' ' + (l.width_A / 10) + ' nm (' + f(l.density_g_cm3) + ' g per cm&sup3;)').join(', ')],
      ['Simulated ions, time', m.ions + ' per atomic species, ' + f(m.seconds, 3) + ' s'], ['Damage calculation', m.calculation_type === 1 ? 'quick estimate (Kinchin-Pease)' : m.calculation_type === 2 ? 'full cascades' : 'type ' + m.calculation_type]];
    for (const q of m.species) { const o = q.moments, pm = (k, s) => (o[k].value * s).toFixed(2) + ' &plusmn; ' + (o[k].stderr * s).toFixed(2);
      rows.push([esc(q.symbol) + ' (' + f(q.energy_keV_per_atom) + ' keV per atom, ' + f(q.dose_cm2, 3) + ' atoms per cm&sup2;)', 'mean depth ' + pm('Rp_A', 0.1) + ' nm, straggling ' + pm('sigma_A', 0.1) + ' nm, skewness ' + pm('skewness', 1) + ', kurtosis ' + pm('kurtosis', 1)
        + '; stopped / scattered back / left through the back: ' + (100 * o.stopped_fraction.value).toFixed(2) + ' % / ' + (100 * o.backscattered_fraction.value).toFixed(2) + ' % / ' + (100 * o.transmitted_fraction.value).toFixed(2) + ' %']); }
    rows.push(['Errors', esc(m.errors)], ['Files', esc(last.folder)]);
    $('tbl').innerHTML = '<table>' + rows.map(r => '<tr><td>' + r[0] + '</td><td>' + r[1] + '</td></tr>').join('') + '</table>';
    $('notes').innerHTML = (m.notes || []).map(t => '<div class="note' + (t.startsWith('WARNING') ? ' bad' : '') + '">Note of the program: ' + esc(t) + '</div>').join('');
    $('cmd').textContent = last.command ? 'The same run from a terminal: ' + last.command : ''; $('numbers').style.display = ''; return;
  }
  let rows = [['Run', esc(last.name)], ['Implant', esc(m.ion) + ', ' + m.energy_keV + ' keV, ' + f(m.dose_cm2, 3) + ' per cm&sup2;, tilt ' + m.tilt_deg + '&deg;, twist ' + m.twist_deg + '&deg;, oxide ' + m.oxide_A + ' &Aring;'],
    ['Simulated ions, time', m.ions + ', ' + f(m.seconds, 3) + ' s'], ['Stopped / scattered back / left through the back', (100 * m.fraction_stopped).toFixed(2) + ' % / ' + (100 * m.fraction_backscattered).toFixed(2) + ' % / ' + (100 * m.fraction_transmitted).toFixed(2) + ' %'],
    ['Mean depth', (m.mean_depth_A.value / 10).toFixed(2) + ' &plusmn; ' + (m.mean_depth_A.stderr / 10).toFixed(2) + ' nm'], ['99 % of the ions are shallower than', (m.depth_99_percent_A / 10).toFixed(1) + ' nm'],
    ['Damage build-up', m.damage ? 'on (' + m.dose_steps + ' dose steps)' : 'off'], ['Amorphous layer(s)', (m.amorphous_layers_A || []).length ? m.amorphous_layers_A.map(a => (a[0] / 10).toFixed(1) + ' &ndash; ' + (a[1] / 10).toFixed(1) + ' nm').join(', ') : 'none'],
    ['Errors', esc(m.errors)], ['Files', esc(last.folder)]];
  if (m.fraction_transmitted > 0.001) rows.push(['<span class="bad">Warning</span>', '<span class="bad">' + (100 * m.fraction_transmitted).toFixed(2) + ' % of the ions left through the back: increase the depth of the simulated crystal.</span>']);
  $('tbl').innerHTML = '<table>' + rows.map(r => '<tr><td>' + r[0] + '</td><td>' + r[1] + '</td></tr>').join('') + '</table>';
  $('notes').innerHTML = (m.notes || []).map(t => '<div class="note">Note of the program: ' + esc(t) + '</div>').join('');
  $('cmd').textContent = last.command ? 'The same run from a terminal: ' + last.command : ''; $('numbers').style.display = '';
}
init().catch(e => say(e.message, 'bad'));
</script></body></html>
"""
