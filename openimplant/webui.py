"""Phase 7: a local page in the browser for the crystal implant command.

    python -m openimplant ui            (or double-click start_openimplant.bat)

What it is: a small web server on THIS computer only (address 127.0.0.1) that shows a form, starts
`python -m openimplant crystal ...` as a separate process with the values of the form, and draws the
profile.csv that the command writes.  It adds no physics and no defaults of its own: every default shown in the
form is read from the command-line parser, and a run started here writes the same files as the same command typed
in a terminal (tested: openimplant/tests/test_phase7.py).  Messages of the program (refusals, notes, warnings) are
shown as they are.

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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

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


def build_args(form, runs_dir):
    """checked form values -> argument list for `python -m openimplant crystal` (without the output folder).
    Every option is written as ONE token, --name=value: a value that starts with a minus sign (flat -1,1,0; a tilt of
    -1e-05) would otherwise be taken for an option by the command-line parser."""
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


def cli_defaults():
    """the defaults of the crystal command, read from its parser (the form shows these and nothing else)"""
    from .__main__ import build_parser
    d = vars(build_parser().parse_args(['crystal', 'B', '1', '1', '--depth', '1']))
    return {k: d[k] for k in ('tilt', 'twist', 'oxide', 'divergence', 'divergence_model', 'ions', 'bin', 'steps', 'seed')}


class Jobs(object):
    """one run at a time, as a separate process"""

    def __init__(self, runs_dir):
        self.runs_dir = runs_dir
        self.lock = threading.Lock()
        self.proc = None
        self.current = None
        self.state = {}                               # run name -> 'running' | 'done' | 'failed' | 'cancelled'
        self.started = {}

    def start(self, form):
        with self.lock:
            if self.proc is not None and self.proc.poll() is None:
                raise FormError('a run is still going on; wait for it or cancel it')
            args = build_args(form, self.runs_dir)
            os.makedirs(self.runs_dir, exist_ok=True)
            base = datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '_%s_%skeV' % (args[1], re.sub(r'[^0-9A-Za-z]', '', ('%g' % float(args[2])).replace('.', 'p')))
            name, k = base, 1
            while os.path.exists(os.path.join(self.runs_dir, name)):
                k += 1
                name = '%s_%d' % (base, k)
            out = os.path.join(self.runs_dir, name)
            os.makedirs(out)
            cmd = [sys.executable, '-m', 'openimplant'] + args + ['-o', out]
            with open(os.path.join(out, 'command.txt'), 'w', newline='\n') as fh:
                fh.write('python -m openimplant ' + ' '.join('"%s"' % a if ' ' in a else a for a in args + ['-o', out]) + '\n')
            log = open(os.path.join(out, 'run.log'), 'w')
            env = dict(os.environ, NO_COLOR='1', PYTHON_COLORS='0', PYTHONUNBUFFERED='1')     # plain text in run.log
            self.proc = subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env)     # same console as this server: closing its window stops the run too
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

    def runs(self):
        with self.lock:
            self._refresh()
            out = []
            if os.path.isdir(self.runs_dir):
                for name in sorted(os.listdir(self.runs_dir), reverse=True):
                    d = os.path.join(self.runs_dir, name)
                    if RE_RUN.match(name) and os.path.exists(os.path.join(d, 'summary.json')) and self.state.get(name, 'done') == 'done':
                        out.append({'name': name, 'has_damage': os.path.exists(os.path.join(d, 'damage.npz'))})
            return out

    def result(self, name):
        d = os.path.join(self.runs_dir, name)
        with open(os.path.join(d, 'summary.json')) as fh:
            summ = json.load(fh)
        cols = {'depth_A': [], 'concentration_cm3': [], 'stderr_cm3': [], 'ions_in_or_beyond_bin': []}
        with open(os.path.join(d, 'profile.csv')) as fh:
            head = fh.readline().strip().split(',')
            for line in fh:
                for k, v in zip(head, line.strip().split(',')):
                    cols[k].append(float(v))
        cmd = ''
        try:
            with open(os.path.join(d, 'command.txt')) as fh:
                cmd = fh.read().strip()
        except OSError:
            pass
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
                    return self._send(200, {'defaults': cli_defaults(), 'runs_dir': jobs.runs_dir})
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
    runs_dir = os.path.abspath(runs_dir or os.path.join(ROOT, 'ui_runs'))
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
main > div { min-width:0; } #chart { overflow-x:auto; } #chart svg { min-width:560px; } .hint, .note, #msg, #runs label { overflow-wrap:anywhere; }
svg text { fill:var(--ink); font:12px system-ui, sans-serif; } .note { font-size:13px; margin:4px 0; padding-left:10px; border-left:3px solid var(--line); }
#runs label { display:flex; align-items:center; color:var(--ink); margin:3px 0; font-size:13px; }
</style></head><body>
<header><h1>OpenImplant &ndash; implant into a silicon crystal</h1>
<p>Runs on this computer only. Fill in the implant, press Run, and the depth profile is drawn when the run has finished. Empty fields use the program's own defaults.</p></header>
<main><div>
<form class="card" id="form" onsubmit="return false">
<h2>The implant</h2>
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
<div style="margin-top:14px;display:flex;gap:10px;align-items:center"><button id="run">Run</button><button id="cancel" class="plain" disabled>Cancel</button><span id="clock" class="hint"></span></div>
<div id="msg"></div>
</form>
<div class="card"><h2>Finished runs</h2><div class="hint">Tick runs to draw them together.</div><div id="runs"></div><div class="hint" id="where"></div></div>
</div>
<div><div class="card"><h2>Depth profile</h2><div id="chart"><div class="hint">No run shown yet.</div></div>
<div class="hint">Concentration against depth, logarithmic scale. Vertical bars: statistical error (one standard error, from 20 groups of ions). Shaded: amorphous layer(s) of the last run shown.</div></div>
<div class="card" id="numbers" style="display:none"><h2>Numbers of this run</h2><div id="tbl"></div><div id="notes"></div><div class="hint" id="cmd"></div></div>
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
$('ion').onchange = () => { $('ion_other').style.display = $('ion').value === 'other' ? '' : 'none'; $('bf2box').style.display = $('ion').value === 'BF2' ? '' : 'none'; };
// every label belongs to the field that follows it (for screen readers and for clicking the label)
document.querySelectorAll('label').forEach(l => { const n = l.nextElementSibling; if (n && (n.tagName === 'INPUT' || n.tagName === 'SELECT') && n.id) l.htmlFor = n.id; });
$('ion_other').setAttribute('aria-label', 'other ion: element symbol'); $('prior_run').setAttribute('aria-label', 'earlier run to start from'); $('prior_rule').setAttribute('aria-label', 'rule for the earlier damage');
async function init() {
  const d = await api('/api/defaults');
  for (const k of ['tilt','twist','oxide','divergence','ions','bin','steps']) $(k).value = d.defaults[k];
  $('divergence_model').value = d.defaults.divergence_model; $('seed1').value = d.defaults.seed[0]; $('seed2').value = d.defaults.seed[1];
  $('where').textContent = 'Each run is kept as a folder in ' + d.runs_dir + ' (summary.json, profile.csv, damage.csv).';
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
}
$('run').onclick = async () => {
  const form = {ion: $('ion').value === 'other' ? $('ion_other').value : $('ion').value, no_damage: $('no_damage').checked};
  for (const k of FIELDS) form[k] = $(k).value;
  try { const r = await api('/api/run', form); current = r.name; say('Running: ' + r.name); $('run').disabled = true; $('cancel').disabled = false; poll(); }
  catch (e) { say(e.message, 'bad'); }
};
$('cancel').onclick = async () => { try { await api('/api/cancel', {}); } catch (e) { say(e.message, 'bad'); } };
async function poll() {
  clearTimeout(timer); if (!current) return;
  let s; try { s = await api('/api/status?name=' + encodeURIComponent(current)); } catch (e) { say(e.message, 'bad'); return; }
  $('log').textContent = s.log || '(nothing yet)';
  if (s.state === 'running') { $('clock').textContent = 'running for ' + Math.round(s.seconds) + ' s'; timer = setTimeout(poll, 1000); return; }
  $('clock').textContent = ''; $('run').disabled = false; $('cancel').disabled = true;
  if (s.state === 'done') { say('Finished: ' + current, 'ok'); shown = shown.filter(n => n !== current); shown.push(current); await listRuns(); draw(); }
  else if (s.state === 'cancelled') say('Cancelled.', 'bad');
  else say('The program stopped with this message:\n' + (s.message || '(no message)') + '\n(Everything it printed is in the box "What the program printed".)', 'bad');
}
async function get(name) { if (!cache[name]) cache[name] = await api('/api/result?name=' + encodeURIComponent(name)); return cache[name]; }
const COLORS = ['#1f77b4', '#d62728', '#2ca02c', '#9467bd', '#ff7f0e', '#17becf', '#8c564b'];
async function draw() {
  if (!shown.length) { $('chart').innerHTML = '<div class="hint">No run shown yet.</div>'; $('numbers').style.display = 'none'; return; }
  let data; try { data = await Promise.all(shown.map(get)); } catch (e) { say(e.message, 'bad'); return; }
  let top = 0, xmax = 0;
  for (const d of data) d.profile.concentration_cm3.forEach((c, i) => { if (c > 0) { top = Math.max(top, c); xmax = Math.max(xmax, d.profile.depth_A[i]); } });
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
  data.forEach((d, n) => {
    const col = COLORS[n % COLORS.length]; let path = '', pen = false, bars = '';
    d.profile.concentration_cm3.forEach((c, i) => {
      const nm = d.profile.depth_A[i] / 10, e = d.profile.stderr_cm3[i];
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
  const m = last.summary, f = (v, p) => Number(v).toPrecision(p || 4);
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
