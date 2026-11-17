"""Phase 8a: compares two folders written by outputs.py.  usage: python validation/phase8a/same.py FOLDER_A FOLDER_B

Files of the runs: byte for byte; summary.json and mask2d.json but for the run times and the folder names in them;
*.npz / *.npy: every array equal; printed text but for times and folder names.  where.json is printed, not compared."""
import json
import os
import re
import sys

import numpy as np

A, B = sys.argv[1], sys.argv[2]


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in ('seconds', 'prior_damage', 'run', 'folder')}
    return [strip(v) for v in o] if isinstance(o, list) else o


def text(f, root):
    t = open(f, errors='replace').read().replace(root, 'X').replace(root.replace('\\', '/'), 'X').replace(root.replace('/', '\\'), 'X')
    return re.sub(r'in [0-9.]+ s', 'in N s', t)


bad = 0
for d in sorted(os.listdir(A)):
    pa, pb = os.path.join(A, d), os.path.join(B, d)
    if d == 'where.json':
        continue
    if os.path.isdir(pa):
        fa, fb = sorted(os.listdir(pa)), sorted(os.listdir(pb)) if os.path.isdir(pb) else []
        res = ['same list of %d files' % len(fa) if fa == fb else 'DIFFERENT list of files (%s | %s)' % (fa, fb)]
        for f in fa:
            if f not in fb:
                continue
            x, y = os.path.join(pa, f), os.path.join(pb, f)
            if f.endswith('.json'):
                ok = strip(json.load(open(x))) == strip(json.load(open(y)))
            elif f.endswith('.npz'):
                p, q = np.load(x), np.load(y)
                ok = sorted(p.files) == sorted(q.files) and all(np.array_equal(p[k], q[k]) for k in p.files)
            else:
                ok = open(x, 'rb').read() == open(y, 'rb').read()
            if not ok:
                res.append(f + ' DIFFERENT')
        if len(res) == 1 and 'DIFFERENT' not in res[0]:
            res.append('all identical')
    elif d.endswith('.npy'):
        res = ['identical' if os.path.exists(pb) and np.array_equal(np.load(pa), np.load(pb)) else 'DIFFERENT']
    else:
        res = ['printed text identical' if os.path.exists(pb) and text(pa, os.path.abspath(A)) == text(pb, os.path.abspath(B)) else 'printed text DIFFERENT']
    bad += sum('DIFFERENT' in r for r in res)
    print('%-18s %s' % (d + ':', '; '.join(res)))
for name, f in (('A', A), ('B', B)):
    w = json.load(open(os.path.join(f, 'where.json')))
    print('%s: Python program %s' % (name, w.get('executable', '(not recorded)')))
    print('%s: openimplant from %s | Python %s, numpy %s, numba %s, scipy %s | lunasrim from %s' % (name, w['openimplant'], w['python'], w['numpy'], w['numba'], w['scipy'], w['lunasrim']))
print('ALL IDENTICAL' if not bad else '%d DIFFERENCES' % bad)
