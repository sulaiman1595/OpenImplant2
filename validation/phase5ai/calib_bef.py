"""Phase 5ai (addition): axis calibration of Herzog 1995 Fig. 1 panels b, e, f.  Runs the Phase 5ah digitisers
(digitise_bef.py, trace_f.py) unchanged in memory, with their outputs sent to a scratch folder, and keeps the linear
maps depth_um = kx * x + cx, log10 C = ky * y + cy (x, y = pixels of the panel frame) in calib_bef.json.
usage: python validation/phase5ai/calib_bef.py
"""
import json, os, shutil, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = os.path.join(here, '..', 'phase5ah')
tmp = tempfile.mkdtemp(); out = {}
for script, key in (('digitise_bef.py', 'px_per_um=1.0 / kx'), ('trace_f.py', 'px_per_um=1.0 / kx')):
    s = open(os.path.join(src, script), encoding='utf-8').read()
    assert s.count(key) == 1 and s.count("OUT = os.path.join(root, 'data', 'herzog1995'); OV = os.path.join(here, 'overlays')") == 1
    s = s.replace("OUT = os.path.join(root, 'data', 'herzog1995'); OV = os.path.join(here, 'overlays')", 'OUT = %r; OV = %r' % (tmp, tmp))
    s = s.replace("os.path.join(here, '%s')" % script.replace('.py', '.log'), 'os.path.join(%r, "log.txt")' % tmp)
    s = s.replace(key, 'kx=float(kx), cx=float(cx), ky=float(ky), cy=float(cy), ' + key)
    g = {'__file__': os.path.join(src, script), '__name__': 'calib'}
    exec(compile(s, script, 'exec'), g)
    g['logf'].close()
    for name, p in g['meta']['panels'].items():
        out[name] = {k: p[k] for k in ('kx', 'cx', 'ky', 'cy')}
shutil.rmtree(tmp, ignore_errors=True)
json.dump(out, open(os.path.join(here, 'calib_bef.json'), 'w', newline='\n'), indent=1)
print(out)
