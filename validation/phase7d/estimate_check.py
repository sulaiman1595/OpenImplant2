"""Phase 7d, addition after review: how good was the estimate of the time left in a finished run of the page?

From the run's own progress.log (the time of every dose step): at step k, what does openimplant.progress.read say on
the file cut to its first k lines, against the true time from step k to the last step.  The work after the last step
(writing the files) is in neither number.  One run on one machine: no error bar; it describes this run only.
usage: python validation/phase7d/estimate_check.py RUN_FOLDER > validation/phase7d/estimate_check.log
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from openimplant import progress  # noqa: E402

src = os.path.join(sys.argv[1], 'progress.log')
lines = open(src).read().splitlines(True)
rec = [json.loads(q) for q in lines]
n, t_end, t_1 = len(rec), rec[-1]['t'], rec[0]['t']
print('run: %s' % open(os.path.join(sys.argv[1], 'command.txt')).read().split(' -o ')[0].strip())
print('%d dose steps; step 1 ended at 0 s (the time before it is not in the file), the last step %.1f s later' % (n, t_end - t_1))
print('| at step | estimate (s) | true time to the last step (s) | estimate / true |')
print('|---|---|---|---|')
tmp = os.path.join(tempfile.mkdtemp(), 'p.log')
for k in (3, 10, 40, 83, 160, 238, 315, 390):
    if k >= n:
        continue
    open(tmp, 'w').write(''.join(lines[:k]))
    est = progress.read(tmp)['seconds_left']
    true = t_end - rec[k - 1]['t']
    print('| %d | %.1f | %.1f | %.2f |' % (k, est, true, est / true))
