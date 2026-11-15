"""Same (input, seed, chunk) on 1, 4 and 16 threads must give identical arrays.
Each thread count runs in its own process (NUMBA_NUM_THREADS)."""
import sys, os, subprocess, hashlib
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, '..', '..')
CODE = r'''
import sys, hashlib, numpy as np
sys.path.insert(0, %r)
import openimplant as oi
r = oi.simulate(sys.argv[1], n_ions=int(sys.argv[2]), chunk=64)
h = hashlib.sha256()
for a in (r.T, r.S, r.SP, r.FIN):
    h.update(np.ascontiguousarray(a).tobytes())
print(r.threads, h.hexdigest())
''' % root
ok = True
for case, n in (('KP_As50_Si_7deg', 20000), ('FC_P20_Si', 3000), ('ML_Ar2_Si_45deg', 3000), ('FC_As100_W_SiO2_Si', 600)):
    f = os.path.join(here, 'refs', case + '.TRIM.IN')
    hs = []
    for t in (1, 4, 16):
        env = dict(os.environ, NUMBA_NUM_THREADS=str(t))
        out = subprocess.run([sys.executable, '-c', CODE, f, str(n)], env=env, capture_output=True, text=True).stdout.split()
        hs.append(out[1])
        print('%-22s %6d ions  threads %2s  sha256 %s' % (case, n, out[0], out[1][:20]), flush=True)
    ok &= len(set(hs)) == 1
print('IDENTICAL ON 1/4/16 THREADS' if ok else 'MISMATCH')
