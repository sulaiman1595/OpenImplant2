"""Phase 8a: the page's server of the copy of openimplant that this Python finds: where does it keep its runs, and
is a run started through it the same as the same run in the terminal?
usage: PYTHON validation/phase8a/page_check.py      (run from the folder the copy is used from; the browser is not opened)
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, os.getcwd())
from openimplant import webui  # noqa: E402

FORM = dict(ion='B', kev='15', dose='1e13', depth='3000', tilt='7', twist='30', oxide='10', ions='3200', no_damage=True,
            preset='boron_imsil', seed1='0', seed2='0', bin='50', steps='400', divergence='0', divergence_model='gaussian')
srv, token, th, url = webui.serve(port=0, open_browser=False)
runs = srv.jobs.runs_dir


def call(path, body=None):
    req = urllib.request.Request(url.rstrip('/') + path, data=None if body is None else json.dumps(body).encode(), headers={'X-Token': token, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


print('copy of the program:', os.path.dirname(os.path.abspath(webui.__file__)))
print('in a project folder (start_openimplant.bat next to the package):', webui.IN_PROJECT)
print('folder of the runs:', runs)
print('working folder of the runs:', srv.jobs.cwd)
name = call('/api/run', FORM)['name']
t0 = time.time()
while time.time() - t0 < 600:
    s = call('/api/status?name=' + name)
    if s['state'] != 'running':
        break
    time.sleep(0.5)
print('run started through the page:', name, '->', s['state'])
d = os.path.join(runs, name)
t = os.path.join(tempfile.mkdtemp(), 't')
subprocess.run(webui.program(webui.build_args(FORM, runs) + ['-o', t]), stdout=subprocess.DEVNULL, check=True)
same = all(open(os.path.join(d, f), 'rb').read() == open(os.path.join(t, f), 'rb').read() for f in ('profile.csv', 'damage.csv'))
p, q = json.load(open(os.path.join(d, 'summary.json'))), json.load(open(os.path.join(t, 'summary.json')))
p.pop('seconds'); q.pop('seconds')
print('page run = terminal run (profile.csv, damage.csv byte for byte; summary.json but for the time):', same and p == q)
print('the run folder is inside the folder of the runs and holds:', sorted(os.listdir(d)))
srv.shutdown()
