"""Independent repeat of a case that showed a >3 sigma deviation in gate1:
new reference sample (other seed, more ions), new fast sample."""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..'))
import openimplant as oi
from openimplant.validation import reference, compare
from lunasrim.trimin import TrimInput
name, nref = sys.argv[1], int(sys.argv[2])
ti = TrimInput.read(os.path.join(here, 'refs', name + '.TRIM.IN'))
ti.seed1, ti.seed2 = 987654, 4321
ref = reference.run_reference(ti, nref, unit=64)
reference.save(ref, os.path.join(here, 'refs', name + '.recheck.npz'))
fast = oi.simulate(ti, n_ions=20 * nref, chunk=64, seed=(55555, 31337))
recs = compare.compare(ref, fast)
print(name, 'recheck: ref', ref.n_ions, 'fast', fast.n_ions, compare.summarize(recs))
for r in recs:
    if r['kind'] == 'scalar' and r['tested']:
        print('  %-34s ref %.6g +- %.2g   fast %.6g +- %.2g   z %+.2f  p %.3g' % (r['name'], r['ref'], r['ref_se'], r['fast'], r['fast_se'], r['z'], r['p']))
    elif r['tested']:
        print('  %-34s p %.3g' % (r['name'], r['p']))
