"""Phase 5ba, ADDITION after the result was seen (not judged): the absolute scale.  For each panel of Yang 1992 Fig. 1:
the measured maximum and a rough integral of the upper envelope of the drawn curves (top dark pixel in each column
between the frame and 1e17; near the maximum the curves of all tilts lie within the line width of each other), against
the stated dose 1e14 and against the simulated maximum and its depth (preset, tilt 2, rotation 0).
usage: python validation/phase5ba/addition.py
"""
import os
import numpy as np
import pypdfium2 as pdfium
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'uploaded_2026-11-16', 'Yang1992_MRS235_197_arsenic_tilt_rotation.pdf')
# calibration as found by digitise_yang.py (digitise_yang.log): left frame column, top frame row, left ticks, px per um, zero column, decades
PANEL = {15: dict(box=(1160, 680, 2800, 1920), top=72.5, left=167.0, yl=(165.0, 383.0, 597.5, 816.5), dec=(19, 18, 17, 16), xa=5310.0, xb=161.0, binw=50.0),
         50: dict(box=(1160, 1920, 2800, 3160), top=59.5, left=163.5, yl=(156.0, 376.0, 584.5, 795.0), dec=(19, 18, 17, 16), xa=2651.5, xb=163.3, binw=100.0),
         180: dict(box=(1160, 3160, 2800, 4400), top=97.5, left=171.0, yl=(335.0, 574.0, 817.5), dec=(18, 17, 16), xa=1062.4, xb=172.5, binw=200.0)}
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')
page = pdfium.PdfDocument(PDF)[3].render(scale=600 / 72, grayscale=True).to_pil()
log('Phase 5ba ADDITION (not judged): absolute scale of the SIMS curves of Yang 1992 Fig. 1 against the simulation (preset, tilt 2, rotation 0)')
for kev, P in PANEL.items():
    dark = np.asarray(page.crop(P['box'])) < 128; yl = np.array(P['yl']); dec = np.array(P['dec'], float); step = np.mean(np.diff(yl))
    lev = lambda r: dec[0] + (yl[0] - r) / step if r < yl[0] else float(np.interp(r, yl, dec))
    r17 = float(np.interp(-17.0, -dec, yl)); cols = []; conc = []
    for c in range(int(P['left']) + 40, dark.shape[1] - 60):                      # 40 px clear of the left axis and its tick marks
        r0 = int(P['top']) + 6
        while dark[r0, c]:                                                        # a tick mark hanging from the top frame: skip it
            r0 += 1
        q = np.flatnonzero(dark[r0 + 2:int(r17), c])
        if len(q) == 0:
            break
        cols.append(c); conc.append(10 ** lev(r0 + 2 + q[0] + 3.0))
    d = (np.array(cols) - P['xb']) / P['xa'] * 1e-4; conc = np.array(conc); i = int(conc.argmax())
    integral = float(np.sum(0.5 * (conc[1:] + conc[:-1]) * np.diff(d)))
    cut = 10 ** lev(P['top'] + 11)
    x = np.load(os.path.join(here, 'runs', 'As%d_t2_r0_P_div0.25.npz' % kev))['x']; e = np.arange(0.0, 20000.0, P['binw']); h = np.histogram(x, e)[0] * 1e14 / (819200 * P['binw'] * 1e-8)
    s17 = h >= 1e17; sim_int = float(h[s17].sum() * P['binw'] * 1e-8)
    log('   %3d keV: measured maximum %.1e cm^-3 at %.0f A%s; envelope integral from %.0f A down to 1e17: %.2e cm^-2 (stated dose 1.0e14)'
        % (kev, conc[i], d[i] * 1e8, ' (the frame cuts the figure at %.1e)' % cut if conc[i] > 0.8 * cut else '', d[0] * 1e8, integral))
    log('            upper bound of the whole drawn profile: that integral + (first %.0f A) x (maximum) = %.2e cm^-2 = %.0f %% of the stated dose'
        % (d[0] * 1e8, integral + d[0] * conc[i], 100 * (integral + d[0] * conc[i]) / 1e14))
    log('            simulated maximum %.1e cm^-3 at %.0f A; simulated integral above 1e17: %.2e cm^-2' % (h.max(), 0.5 * (e[h.argmax()] + e[h.argmax() + 1]), sim_int))
