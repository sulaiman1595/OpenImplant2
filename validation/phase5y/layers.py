"""Phase 5y: amorphous-layer thickness from the dose model's Frenkel-pair profile against the values stated by
Posselt et al. 2003 (P 140 keV, 280 nm by RBS/C) and Tian et al. 1998 (As 50 keV), as fixed in
validation/phase5y/METRIC.md.   usage: python validation/phase5y/layers.py
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
N_SI = 8.0 / C.A_SI ** 3 * 1e24; IONS = 25600; SEEDS = 5
logf = open(os.path.join(here, 'layers.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def edge(z, c, thr):
    """depth where c falls through thr for the last time within the layer that starts at the surface side:
    first bin >= thr, then the first later bin < thr; linear interpolation between the bin centres"""
    i = 0
    while i < len(c) and c[i] < thr:
        i += 1
    if i == len(c):
        return np.nan
    j = i
    while j < len(c) and c[j] >= thr:
        j += 1
    if j == len(c):
        return np.nan
    return z[j - 1] + (c[j - 1] - thr) / (c[j - 1] - c[j]) * (z[j] - z[j - 1])


def threshold_for(z, c, t):
    """value of C at depth t on the falling side behind the damage maximum (the threshold that would give thickness t)"""
    return float(np.interp(t, z, c)) if t > z[int(np.argmax(c))] else np.nan


CASES = []
for stop, skw in (('srim', {}), ('imsil', dict(stopping='hobler', hobler_table='imsil'))):
    for dn, dkw in (('REF', {}), ('H', dict(f_rec=0.8, n_sat=N_SI, dechanneling='interstitial', vacancy_sites='remove'))):
        for geo, dose, tilt, twist in (('[001] 4.8e15', 4.8e15, 0, 0), ('7/22.5 6.71e15', 6.71e15, 7, 22.5)):
            kw = dict(skw); kw.update(dkw)
            CASES.append(('P 140 keV %s, %s, %s' % (geo, stop, dn), 'P', 140, dose, tilt, twist, 6000, 15.0, kw, 2800.0, None))
for dn, dkw in (('REF', {}), ('W', dict(rho_dechannel=2 * N_SI))):
    for dose, sec in ((1e14, 338.0), (5e14, 562.0)):
        CASES.append(('As 50 keV 7/30 %.0e, srim, %s' % (dose, dn), 'As', 50, dose, 7, 30, 2000, 0.0, dict(dkw), 650.0 if dose == 5e14 else None, sec))
res = {}
log('thickness (A) at the code criterion C >= 1e22 cm^-3 (20 %% of the atom density); 5 seeds; stated value; threshold that would give the stated value')
for name, ion, kev, dose, tilt, twist, depth, ox, kw, stated, secondary in CASES:
    t = []; thr = []; thr2 = []; cmax = []
    for sd in range(SEEDS):
        r = C.implant_si(ion, kev, dose, tilt=tilt, twist=twist, n_ions=IONS, depth=depth, oxide=ox, seed=(sd, sd), **kw)
        z = r.depth_grid; c = r.frenkel
        t.append(edge(z, c, 1e22)); cmax.append(c.max())
        if stated:
            thr.append(threshold_for(z, c, stated))
        if secondary:
            thr2.append(threshold_for(z, c, secondary))
    t = np.array(t); m = np.nanmean(t); e = np.nanstd(t, ddof=1)
    line = '%-40s %6.0f +- %-3.0f' % (name, m, e) if np.all(np.isfinite(t)) else '%-40s no layer (max C %.2e)' % (name, np.mean(cmax))
    if stated:
        line += ' | stated %4.0f: %s' % (stated, ('%+5.1f %%%s' % (100 * (m / stated - 1), '  FITS' if abs(m / stated - 1) <= 0.10 else '')) if np.isfinite(m) else 'n/a')
        line += ' | threshold for it: %.2f +- %.2f of N_Si' % (np.mean(thr) / N_SI, np.std(thr, ddof=1) / N_SI)
    if secondary:
        line += ' | RBS edge (Tian measure) %4.0f: %s; threshold %.2f of N_Si' % (secondary, ('%+5.1f %%' % (100 * (m / secondary - 1))) if np.isfinite(m) else 'n/a', np.mean(thr2) / N_SI)
    line += ' | max C %.2f N_Si' % (np.mean(cmax) / N_SI)
    log(line)
    res[name] = dict(thickness=float(m), err=float(e), stated=stated, secondary=secondary, thr=float(np.mean(thr)) / N_SI if thr else None,
                     thr2=float(np.mean(thr2)) / N_SI if thr2 else None, cmax=float(np.mean(cmax)) / N_SI)
json.dump(res, open(os.path.join(here, 'layers.json'), 'w', newline='\n'), indent=1)
