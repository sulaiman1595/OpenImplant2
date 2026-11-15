import sys, glob, os, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import openimplant as oi
from openimplant.validation.reference import run_reference
from openimplant.kernels import trim_kernel as K
from lunasrim.trimin import TrimInput
for f in sys.argv[1:]:
    ti = TrimInput.read(f)
    name = f.split('/')[-2]
    if ti.cascade not in (1,2,3): print(name, 'skip type', ti.cascade); continue
    note = ''
    if ti.file_exyz:
        # EXYZ.txt output draws extra random numbers in TRIM (TrimEngine.exyz_check);
        # the option is not ported, so it is switched off in both engines here
        ti.file_exyz = 0; note = ' [EXYZ output switched off]'
    ref = run_reference(ti)
    r = oi.simulate(ti, sequential=True)
    n = ref.n_ions
    same = (ref.FIN[:,4]==r.FIN[:,4]) & (np.abs(ref.FIN[:,:3]-r.FIN[:,:3]).max(axis=1) < 1e-6*(1+np.abs(ref.FIN[:,:3]).max(axis=1)))
    first_bad = n if same.all() else int(np.argmin(same))
    same3 = (ref.FIN[:,4]==r.FIN[:,4]) & (np.abs(ref.FIN[:,:3]-r.FIN[:,:3]).max(axis=1) < 1e-3*(1+np.abs(ref.FIN[:,:3]).max(axis=1)))
    Tr, Tf = ref.T.sum(0), r.T.sum(0)
    den = np.abs(Tr).sum(axis=1)
    rel = np.abs(Tf-Tr).sum(axis=1)/np.where(den>0, den, 1)
    Sr, Sf = ref.S.sum(0), r.S.sum(0)
    print('%-16s casc %d n %4d same fate+pos(1e-6) %4d (1e-3) %4d | T maxrel %.2e | vac %.3f/%.3f disp %.3f/%.3f repl %.3f/%.3f sput %g/%g B %g/%g T %g/%g | ref %.1fs fast %.3fs' % (
        name, ti.cascade, n, same.sum(), same3.sum(), rel.max(), Sf[0]/n, Sr[0]/n, Sf[1]/n, Sr[1]/n, Sf[3]/n, Sr[3]/n, Sf[4], Sr[4], Sf[5], Sr[5], Sf[6], Sr[6], ref.seconds, r.seconds) + note, flush=True)
