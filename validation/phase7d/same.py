"""Phase 7d: compares the folders X_before / X_after (and the printed texts) made by unchanged.sh.  usage: same.py DIR"""
import json, os, re, sys
import numpy as np

b = sys.argv[1]
rd = lambda f: open(os.path.join(b, f), 'rb').read()
cl = lambda t: re.sub(r'in [0-9.]+ s', 'in N s', t.decode()).replace('_after', '_X').replace('_before', '_X').replace('/after ', '/X ').replace('/before ', '/X ')
strip = lambda o: {k: strip(v) for k, v in o.items() if k != 'seconds'} if isinstance(o, dict) else [strip(v) for v in o] if isinstance(o, list) else o     # run times differ
bad = 0
for x, y, name in (('run_before', 'run_after', 'run'), ('before', 'after', 'crystal, damage, oxide'), ('prior_before', 'prior_after', 'crystal, second implant'),
                   ('nd_before', 'nd_after', 'crystal, no damage'), ('amo_before', 'amo_after', 'amorphous BF2')):
    fx, fy = sorted(os.listdir(os.path.join(b, x))), sorted(os.listdir(os.path.join(b, y)))
    res = ['same list of files' if fx == fy else 'DIFFERENT list of files (%s | %s)' % (fx, fy)]
    for f in fx:
        if f not in fy:
            continue
        if f == 'summary.json':
            p, q = strip(json.loads(rd(x + '/' + f))), strip(json.loads(rd(y + '/' + f)))
            ok = cl(json.dumps(p).encode()) == cl(json.dumps(q).encode())     # the second implant names the folder of the first
        elif f.endswith('.npz'):
            p, q = np.load(os.path.join(b, x, f)), np.load(os.path.join(b, y, f))
            ok = sorted(p.files) == sorted(q.files) and all(np.array_equal(p[k], q[k]) for k in p.files)
        else:
            ok = rd(x + '/' + f) == rd(y + '/' + f)
        res.append('%s %s' % (f, 'identical' if ok else 'DIFFERENT'))
    t = cl(rd(x + '.txt')) == cl(rd(y + '.txt'))
    res.append('printed text %s' % ('identical' if t else 'DIFFERENT'))
    bad += sum('DIFFERENT' in r for r in res)
    print('%-26s %s' % (name + ':', '; '.join(res)))
for f, name in (('help', 'crystal --help'), ('helprun', 'run --help'), ('help0', 'top-level help'), ('helpamo', 'amorphous --help')):
    ok = rd(f + '_before.txt') == rd(f + '_after.txt'); bad += not ok
    print('%-26s %s' % (name + ':', 'identical' if ok else 'DIFFERENT'))
print('ALL IDENTICAL' if not bad else '%d DIFFERENCES' % bad)
