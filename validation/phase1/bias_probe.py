import sys, os, numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
import openimplant as oi
from openimplant import rng
from openimplant.kernels import trim_kernel as K
from lunasrim.trimin import TrimInput
case, mode, n, s1, s2 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
ti = TrimInput.read(os.path.join(here, 'refs', case + '.TRIM.IN'))
if mode == 'seq':
    r = oi.simulate(ti, n_ions=n, chunk=64, sequential='units', seed=(s1, s2))
else:
    if mode != 'par':
        rng.JUMP = int(mode)
    r = oi.simulate(ti, n_ions=n, chunk=64, seed=(s1, s2))
out = [case, mode, n, s1]
for k in ('range', 'straggling', 'lateral', 'vacancies'):
    v, e = r.scalar(k, 100); out += ['%s %.6g +- %.2g' % (k, v, e)]
t = r.T.sum(0) / n
out.append('ionz_i %.7g ionz_r %.7g' % (t[0].sum(), t[1].sum()))
print(*out, flush=True)
