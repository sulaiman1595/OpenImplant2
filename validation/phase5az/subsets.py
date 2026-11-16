"""Phase 5az, step 1: split the 1,638,400-ion runs of Phase 5ay into 16 disjoint 102,400-ion subsets and compare the
scatter of the level depths with the jackknife error, the subset mean with the full run, and the actual 102,400-ion
runs with the subsets (METRIC.md).  No new simulation.       usage: python validation/phase5az/subsets.py
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); P = os.path.join(here, '..', 'phase5ay')
sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
NG = 20; BIN = 25.0; NSUB = 16; BIG = 1638400; SMALL = BIG // NSUB
DOSES = {'1e13': 1e13, '1e14': 1e14, '8e15': 8e15}
EDGES = np.arange(0.0, 4500.0 + BIN, BIN); CEN = 0.5 * (EDGES[:-1] + EDGES[1:])
old = json.load(open(os.path.join(P, 'compare_gupta.json')))
logf = open(os.path.join(here, 'subsets.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')


def depths(x, n, dose, levels, jack=True):
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, EDGES)[0] * dose / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(CEN, y, L) is None else M.deepest_crossing(CEN, y, L)[0]) for L in levels])
    full = one(x, n)
    full = np.array([q if np.isfinite(q) and np.count_nonzero(x >= q) >= 20 else np.nan for q in full])
    if not jack:
        return full, None
    grp = np.arange(len(x)) % NG; jk = np.array([one(x[grp != g], n * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))


rows = []; left = 0
log('Phase 5az step 1: 16 disjoint 102,400-ion subsets of each 1,638,400-ion run of Phase 5ay')
log('columns: level | full run | subsets mean +- sd | mean subset jackknife error | R = sd / jackknife | bias in standard errors | actual small run, z')
for key, o in old.items():
    if key.split('|')[0] not in DOSES:
        continue
    dose, tilt, rot, sname = key.split('|'); x = np.load(os.path.join(P, 'runs', 'BF2_35_%s_t%s_r%s_%s_16x.npz' % (dose, tilt, rot, sname.split()[0])))['x']
    lv = o['levels']; full, _ = depths(x, BIG, DOSES[dose], lv, jack=False)
    sub = [depths(x[k::NSUB], SMALL, DOSES[dose], lv) for k in range(NSUB)]; sd_ = np.array([s[0] for s in sub]); se_ = np.array([s[1] for s in sub])
    log(''); log('=== %s  %s / %s  %s' % (dose, tilt, rot, sname))
    for i, L in enumerate(lv):
        v = sd_[:, i]; ok = np.isfinite(v)
        if ok.sum() < NSUB or not np.isfinite(full[i]):
            log('   10^%.1f: reached by %d of %d subsets: left out' % (L, ok.sum(), NSUB)); left += 1; continue
        m, sd, jk = v.mean(), v.std(ddof=1), se_[:, i].mean(); R = sd / jk; bias = (m - full[i]) / (sd / 4.0)
        a = o['depth'][i]; a = np.nan if a is None else a; z = (a - m) / sd
        rows.append(dict(key=key, L=L, full=full[i], mean=m, sd=sd, jk=jk, R=R, bias=bias, bias_rel=(m - full[i]) / full[i], z=z))
        log('   10^%.1f | %6.0f | %6.0f +- %4.1f | %4.1f | R %4.1f | bias %+5.1f se (%+.1f %%) | small run %s, z %+5.1f'
            % (L, full[i], m, sd, jk, R, bias, 100 * (m - full[i]) / full[i], '%.0f' % a if a == a else 'none', z))
n = len(rows)
R = np.array([r['R'] for r in rows]); b = np.array([abs(r['bias']) > 3 and abs(r['bias_rel']) > 0.01 for r in rows]); z = np.array([r['z'] for r in rows]); zf = np.isfinite(z)
log(''); log('levels analysed %d (left out %d)' % (n, left))
log('(a) R = subset scatter / jackknife error: median %.2f, maximum %.1f, R > 3 at %d of %d levels (%.0f %%), R > 1.5 at %d -> jackknife %s'
    % (np.median(R), R.max(), (R > 3).sum(), n, 100 * (R > 3).mean(), (R > 1.5).sum(), 'ADEQUATE' if np.median(R) <= 1.5 and (R > 3).mean() < 0.10 else 'UNDERSTATED'))
log('    honest error factor: root mean square of R = %.2f' % np.sqrt(np.mean(R ** 2)))
log('(b) bias beyond 3 standard errors and 1 %% of depth at %d of %d levels (%.0f %%) -> reading %s' % (b.sum(), n, 100 * b.mean(), 'BIASED' if b.mean() > 0.10 else 'not biased'))
log('(c) actual small run against the subsets of the large run: |z| > 3 at %d of %d levels (%.0f %%); root mean square z %.2f -> %s'
    % ((np.abs(z[zf]) > 3).sum(), zf.sum(), 100 * (np.abs(z[zf]) > 3).mean(), np.sqrt(np.mean(z[zf] ** 2)), 'ION-NUMBER DEPENDENCE indicated' if (np.abs(z[zf]) > 3).mean() > 0.10 else 'no ion-number dependence indicated'))
for r in rows:
    if np.isfinite(r['z']) and abs(r['z']) > 3:
        log('    |z| > 3: %s 10^%.1f: small run %+.0f A from the subset mean (%+.1f %%), z %+.1f' % (r['key'], r['L'], r['z'] * r['sd'], 100 * r['z'] * r['sd'] / r['mean'], r['z']))
json.dump(rows, open(os.path.join(here, 'subsets.json'), 'w', newline='\n'), indent=1, default=float)
