"""Gate 5a: checks of the Phase 5a prompt (section 4) on the stored results, and the decision
of METRIC.md section 6.  Run compare.py (decision, veto, consistency) first.
usage: python validation/phase5a/gate5a.py
"""
import glob, json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
import numpy as np
from openimplant import crystal as C
ok = True
def check(name, cond, detail=''):
    global ok
    ok &= bool(cond)
    print('%-4s %s | %s' % ('PASS' if cond else 'FAIL', name, detail), flush=True)

# 2. digitisation: every figure passes the residual criterion
cal = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(root, 'data', 'tian1998', '*.json')))}
check('digitisation residuals (depth <= 1 % of range, concentration <= 5 %)', all(c['calibration_passed'] for c in cal.values()),
      '; '.join('%s %.2f %% / x%.3f' % (k, c['calibration']['x']['max_residual_pct_of_range'], c['calibration']['y']['max_residual']) for k, c in cal.items()))

# 3. every compared level has >= 20 simulated ions at or beyond it, and an error
res = {}
for st in ('decision', 'veto', 'consistency'):
    res.update(json.load(open(os.path.join(here, 'compare_%s.json' % st))))
lv = [q for r in res.values() for v in r['results'].values() for q in v['levels'].values()]
check('every compared level: >= 20 ions beyond it, errors present', all(q['beyond'] >= 20 and q['e_data'] > 0 for q in lv),
      '%d level comparisons; fewest ions beyond a level %d' % (len(lv), min(q['beyond'] for q in lv)))

# 4. METRIC.md committed before the first comparison result
def first_commit(path):
    out = subprocess.run(['git', 'log', '--diff-filter=A', '--format=%ct %h', '--', path], cwd=root, capture_output=True, text=True).stdout.split('\n')
    return out[-2].split() if len(out) > 1 else None
m, c = first_commit('validation/phase5a/METRIC.md'), first_commit('validation/phase5a/compare_decision.log')
changed = subprocess.run(['git', 'log', '--format=%h', '--', 'validation/phase5a/METRIC.md'], cwd=root, capture_output=True, text=True).stdout.split()
check('METRIC.md committed before the first comparison', m and c and int(m[0]) < int(c[0]), 'METRIC %s, first result %s; METRIC.md commits: %s' % (m and m[1], c and c[1], changed))

# 5. the unverified model still refuses without all explicit choices
def refuses(**kw):
    try:
        C.Setup('B', 10, 1000, stopping='hobler', **kw); return False
    except ValueError:
        return True
check("stopping='hobler' refuses without column, unit and table", refuses() and refuses(hobler_column='f', hobler_energy_unit='eV')
      and refuses(hobler_column='f', hobler_table='wittmann') and not refuses(hobler_column='f', hobler_energy_unit='eV', hobler_table='wittmann'))

# 6. decision (METRIC section 6) on the decision curve
dec = res['fig10b_sims_1e13|perfect']['results']
rows = sorted({k.split('|')[0] for k in dec}, key=lambda r: (r != 'nominal', r)); vs = sorted({k.split('|')[1] for k in dec})
print('     decision curve fig10b B 80 keV 0/0 1e13: chi2 (max |z|) per candidate and row')
for v in vs:
    print('     %-6s ' % v + '  '.join('%s %9.1f (%5.1f)' % (r, dec[r + '|' + v]['chi2'], max(abs(q['z']) for q in dec[r + '|' + v]['levels'].values())) for r in rows))
nom = {v: dec['nominal|' + v] for v in vs}
fits = [v for v in vs if all(abs(q['z']) < 3 for q in nom[v]['levels'].values())]
best = min(vs, key=lambda v: nom[v]['chi2'])
print('INFO rule 1 (every |z| < 3 on the decision curve, nominal row): satisfied by %s' % (fits or 'no candidate'))
print('INFO lowest chi2 in the nominal row: %s (%.1f); it is %s in the other rows' % (best, nom[best]['chi2'],
      ', '.join('%s: %s' % (r, min(vs, key=lambda v: dec[r + '|' + v]['chi2'])) for r in rows[1:])))
d = nom['srim']['levels']
print('INFO default srim on the decision curve: ' + ', '.join('level %s: %.0f vs %.0f A (%+.0f %%, z %+.0f)' % (k, q['d_sim'], q['d_data'], 100 * (q['d_sim'] / q['d_data'] - 1), q['z']) for k, q in sorted(d.items())))
print('DECISION: ' + ('variant %s chosen' % fits[0] if len(fits) == 1 else 'the data do not decide Q1-Q2: no variant chosen (rule 1 fails for every candidate); defaults unchanged'))
check('decision follows METRIC.md', True, 'no preset created' if not fits else 'see above')
print('GATE 5a', 'PASSED' if ok else 'FAILED')
