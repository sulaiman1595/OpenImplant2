"""Phase 7e, criterion 10 in numbers: a TRIM.IN run of the page against an amorphous run of the same implant.

Both runs were started from the page (reference file ArSi: argon 50 keV into 2000 A silicon, 20,000 ions; and the
`amorphous` choice with Ar, 50 keV, substrate Si, width 2000 A, 20,000 ions).  Same physics, different random numbers
and different binding energies of the target atoms (which do not change ion positions, Phase 7c): the mean depth and
the straggling should agree within their errors.
usage: python validation/phase7e/overlay_check.py TRIMIN_RUN_FOLDER AMORPHOUS_RUN_FOLDER > validation/phase7e/overlay_check.log
"""
import json
import math
import os
import sys

a = json.load(open(os.path.join(sys.argv[1], 'summary.json')))['results']
b = json.load(open(os.path.join(sys.argv[2], 'summary.json')))['species'][0]['moments']
print('| quantity | TRIM.IN run | amorphous run | difference in standard errors |')
print('|---|---|---|---|')
for name, k1, k2 in (('mean depth (A)', 'range', 'Rp_A'), ('straggling (A)', 'straggling', 'sigma_A')):
    v1, e1, v2, e2 = a[k1]['value'], a[k1]['stderr'], b[k2]['value'], b[k2]['stderr']
    print('| %s | %.1f +- %.1f | %.1f +- %.1f | %.2f |' % (name, v1, e1, v2, e2, (v1 - v2) / math.hypot(e1, e2)))
