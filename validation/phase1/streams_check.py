"""High-statistics check of the only thing parallel mode changes: the random
streams.  Fast engine, sequential stream (the reference algorithm, shown ion
by ion to reproduce lunasrim) against fast engine, one stream per ion."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..'))
import openimplant as oi
from openimplant.validation import compare
from lunasrim.trimin import TrimInput
tot = dict(tests=0, beyond_3sigma=0, beyond_4sigma=0, expected_3sigma=0.0)
for arg in sys.argv[1:]:
    name, n = arg.split(':')
    n = int(n)
    ti = TrimInput.read(os.path.join(here, 'refs', name + '.TRIM.IN'))
    a = oi.simulate(ti, n_ions=n, chunk=64, sequential='units', seed=(424242, 171717))
    b = oi.simulate(ti, n_ions=n, chunk=64, seed=(99991, 88883))
    recs = compare.compare(a, b, nperm_scalar=4000, nperm_profile=1000)
    sm = compare.summarize(recs)
    for k in tot:
        tot[k] += sm[k]
    w = min((r for r in recs if r['tested']), key=lambda r: r['p'])
    rg = [r for r in recs if r['name'] == 'range (A)'][0]
    print('%-24s %8d ions each | range seq %.6g +- %.2g  par %.6g +- %.2g  z %+.2f | tests %d >3s %d >4s %d | worst %s p=%.2g' % (
        name, n, rg['ref'], rg['ref_se'], rg['fast'], rg['fast_se'], rg['z'], sm['tests'], sm['beyond_3sigma'],
        sm['beyond_4sigma'], w['name'], w['p']), flush=True)
print('TOTAL', tot)
