"""Phase 5ai, ADDITION after the result of Part A was seen: the same integral check for panels b, e, f (lowest dose),
whose digitised curves of Phase 5ah turned out to lack the maximum (and to contain stray points at tick marks near
the surface).  Simulation: the cached dose-corrected runs of validation/phase5ah (P1, default dose model).
usage: python validation/phase5ai/scale_bef.py
"""
import json, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
DATA = os.path.join(root, 'data', 'herzog1995'); RUNS = os.path.join(here, '..', 'phase5ah', 'runs'); IONS = 102400; NG = 20; PXERR = 5.0
CAL = json.load(open(os.path.join(here, 'calib_bef.json'))); DOSE = {'b': 1.2e13, 'e': 1.5e13, 'f': 1.3e13}
logf = open(os.path.join(here, 'scale_bef.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()
pk = [l.strip().split(',') for l in open(os.path.join(DATA, 'peak_points.csv')) if l[0] in 'bef' and l[1] == ',']
log('Phase 5ai addition: SIMS integral (read surface part + digitised part) of panels b, e, f against the stated dose and the simulation')
for panel in 'bef':
    cal = CAL[panel]; dose = DOSE[panel]
    p = np.array([(float(q[2]), float(q[3])) for q in pk if q[0] == panel]); px = cal['kx'] * p[:, 0] + cal['cx']; py = cal['ky'] * p[:, 1] + cal['cy']
    d = np.loadtxt(os.path.join(DATA, '%s_sims_lowdose.csv' % panel), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    nstray = int(np.count_nonzero(d[:, 0] < px[-1] - 1e-4)); stray = d[d[:, 0] < px[-1] - 1e-4]; d = d[d[:, 0] > px[-1]]
    allx = np.concatenate([px, d[:, 0]]); ally = np.concatenate([py, d[:, 1]]); isread = np.concatenate([np.ones(len(px), bool), np.zeros(len(d), bool)])
    def integ(shift):
        y = 10.0 ** (ally + shift * isread); return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(allx * 1e-4)))
    I = integ(0.0); dI = 0.5 * (integ(abs(cal['ky']) * PXERR) - integ(-abs(cal['ky']) * PXERR)); lo, hi = allx[0] * 1e4, allx[-1] * 1e4
    log('panel %s dose %.1e: window %.0f-%.0f A; maximum read 10^%.2f; SIMS integral / dose = %.3f +- %.3f (reading)' % (panel, dose, lo, hi, py.max(), I / dose, dI / dose))
    log('     digitised points of Phase 5ah before the end of the read part: %d (left out here)%s' % (nstray, '' if not nstray else '; of these %d lie more than 0.1 decade below the read line (stray: tick marks)'
        % int(np.count_nonzero(stray[:, 1] < np.interp(stray[:, 0], px, py) - 0.1))))
    for ox in (0.0, 10.0):
        z = np.load(os.path.join(RUNS, '%s_nominal__P1_REF__ox%g__dosecorr.npz' % (panel, ox))); x, grp = z['d'], z['grp']
        fr = np.count_nonzero((x >= lo) & (x <= hi)) / IONS; jk = np.array([np.count_nonzero((x[grp != g] >= lo) & (x[grp != g] <= hi)) / (IONS * (NG - 1) / NG) for g in range(NG)])
        efr = np.sqrt((NG - 1) / NG * np.sum((jk - jk.mean()) ** 2)); S = I / dose / fr
        log('     oxide %2g A: simulation holds %.3f +- %.3f of the dose in the window; S = SIMS / simulation = %.3f +- %.3f   %s' % (ox, fr, efr, S, S * np.hypot(dI / I, efr / fr), 'agree' if 0.85 <= S <= 1.15 else 'DO NOT AGREE'))
