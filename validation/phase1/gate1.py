"""Gate 1: statistical equivalence of the fast engine (parallel mode, one
random stream per ion) with the reference engine, over the test matrix.
usage: gate1.py [fast ions / reference ions, default 10]"""
import sys, os, json, time
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..'))
import numpy as np
import openimplant as oi
from openimplant.validation import cases, reference, compare
from lunasrim.trimin import TrimInput

ratio = int(sys.argv[1]) if len(sys.argv) > 1 else 10
refs = os.path.join(here, 'refs')
outd = os.path.join(here, 'gate1')
os.makedirs(outd, exist_ok=True)
UNIT = 64


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


allrec = {}
for name, ion, kev, layers, calc, angle in cases.MATRIX:
    npz = os.path.join(refs, name + '.npz')
    if not os.path.exists(npz):
        print('%-26s reference missing' % name, flush=True)
        continue
    ti = TrimInput.read(os.path.join(refs, name + '.TRIM.IN'))
    ref = reference.load(npz, ti)
    nref = (ref.n_ions // UNIT) * UNIT
    nfast = ratio * nref
    # a seed different from the reference's, so the two samples are independent
    fast = oi.simulate(ti, n_ions=nfast, chunk=UNIT, seed=(20261114, 777))
    recs = compare.compare(ref, fast)
    sm = compare.summarize(recs)
    sm.update(case=name, type=calc, ref_ions=int(ref.n_ions), fast_ions=int(nfast),
              ref_seconds=ref.seconds, fast_seconds=fast.seconds, threads=fast.threads,
              ref_ions_per_s=ref.n_ions / ref.seconds, fast_ions_per_s=nfast / fast.seconds)
    worst = min((r for r in recs if r['tested']), key=lambda r: r['p'])
    sm['worst_test'] = worst['name']
    sm['worst_p'] = worst['p']
    allrec[name] = {'summary': sm, 'tests': recs}
    json.dump(clean(allrec[name]), open(os.path.join(outd, name + '.json'), 'w'), indent=1)
    print('%-26s ref %5d fast %6d | tests %3d  >3s %d (exp %.2f)  >4s %d  prof<1e-3 %d | worst %-32s p=%.2g | speed x%.0f' % (
        name, ref.n_ions, nfast, sm['tests'], sm['beyond_3sigma'], sm['expected_3sigma'], sm['beyond_4sigma'],
        sm['profiles_below_0.001'], worst['name'], worst['p'],
        sm['fast_ions_per_s'] / sm['ref_ions_per_s']), flush=True)
json.dump(clean({k: v['summary'] for k, v in allrec.items()}), open(os.path.join(outd, '_summary.json'), 'w'), indent=1)
