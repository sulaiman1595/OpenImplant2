"""Figures of the paper, made from data and runs that are already stored in this repository (no new simulation).

usage (from the repository root): python paper/make_figures.py [fig1 fig2 ...]      -> paper/figures/*.png, *.pdf, data/*.csv
Each figure: a function that prepares the numbers (and writes them to paper/figures/data/), then draws them.
Profiles are binned as in the validation scripts (50 A bins; Park: 100 A) and, as there, a simulated profile is shifted
so that its maximum equals the maximum of the measured curve, unless said otherwise (Fig. 4 is absolute).
Needs the cached runs in validation/phase5k, 5af, 5bk, 5p, 6b (`runs/` folders; on the PC the work was done on).
"""
import csv
import glob
import json
import math
import os
import sys

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, '..')
sys.path.insert(0, here); sys.path.insert(0, root); sys.path.insert(0, os.path.join(root, 'validation', 'phase5a'))
import figlib as F                                   # noqa: E402
OUT = os.path.join(here, 'figures')
DATA = os.path.join(OUT, 'data')
os.makedirs(DATA, exist_ok=True)
V = os.path.join(root, 'validation')


def write_csv(name, header, rows):
    with open(os.path.join(DATA, name), 'w', newline='\n') as fh:
        fh.write(','.join(header) + '\n')
        for r in rows:
            fh.write(','.join('' if v is None else ('%.6g' % v if isinstance(v, (float, np.floating)) else str(v)) for v in r) + '\n')


def sims(path):
    a = np.loadtxt(path, delimiter=',', comments='#', skiprows=0, usecols=(0, 1), converters=None) if False else None
    rows = [l.split(',') for l in open(path) if l[:1].isdigit() or l[:1] == '-']
    a = np.array([[float(r[0]), float(r[1])] for r in rows])
    return a[:, 0] * 1e4, a[:, 1]                     # depth (A), log10 concentration


def profile(x, top, binw=50.0, xmax=40000.0):
    """histogram of stopped depths (A), as log10, shifted so that its maximum = top (log10 of the measured maximum)"""
    edges = np.arange(0.0, xmax + binw, binw)
    h = np.histogram(x, edges)[0].astype(float)
    with np.errstate(divide='ignore'):
        y = np.log10(h) - np.log10(h.max()) + top
    y[~np.isfinite(y)] = np.nan
    return edges, y, h


# ----------------------------------------------------------------------------------------------- Fig. 1: structure
def fig1():
    img = F.canvas(2600, 1250); dr = F.ImageDraw.Draw(img)

    def box(x, y, w, h, lines, fill=(240, 244, 250)):
        dr.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=fill, outline=F.BLACK, width=4)
        for i, s in enumerate(lines):
            F.text(dr, (x + w / 2, y + 22 + i * 46), s, 36 if i == 0 else 30, anchor='ma', italic=(i > 0))

    def arrow(x0, y0, x1, y1):
        dr.line((x0, y0, x1, y1), fill=F.BLACK, width=5)
        a = math.atan2(y1 - y0, x1 - x0)
        for s in (-0.42, 0.42):
            dr.line((x1, y1, x1 - 30 * math.cos(a + s), y1 - 30 * math.sin(a + s)), fill=F.BLACK, width=5)

    box(60, 60, 620, 190, ['Input', 'ion, energy, dose, tilt, twist,', 'layers / crystal depth, options'])
    box(60, 360, 620, 190, ['Page in the browser', 'or command line (same command)', 'or Python'], fill=(250, 246, 236))
    box(980, 60, 700, 240, ['Amorphous engine', 'TRIM physics (port of lunasrim):', 'random target, free flight,', 'universal potential, SRIM stopping'])
    box(980, 400, 700, 300, ['Crystal engine', 'diamond lattice, thermal vibration,', 'simultaneous binary collisions,', 'local / non-local stopping,', 'oxide handled by the amorphous engine'])
    box(980, 800, 700, 250, ['Damage and dose', 'statistical model (per dose step):', 'Kinchin-Pease, recombination,', 'saturation, de-channeling'], fill=(238, 248, 238))
    box(1960, 60, 580, 240, ['Dose layer', 'atoms per cm^{3} with errors,', 'moments, Pearson curves,', 'molecular ions'])
    box(1960, 400, 580, 300, ['Results', 'profile and damage against depth,', 'amorphous layers,', 'summary with notes and warnings'], fill=(250, 246, 236))
    box(1960, 800, 580, 250, ['Post-processing', '2-D map at a mask edge', '(sum of point responses)'])
    arrow(370, 250, 370, 360); arrow(680, 430, 980, 190); arrow(680, 470, 980, 540)
    arrow(1680, 180, 1960, 180); arrow(1680, 540, 1960, 540); arrow(2250, 300, 2250, 400); arrow(2250, 700, 2250, 800)
    arrow(1330, 700, 1330, 800); arrow(1250, 800, 1250, 700); arrow(1330, 300, 1330, 400)
    F.text(dr, (1345, 730), 'ions of a step', 28, anchor='la', italic=True)
    F.text(dr, (1235, 730), 'damage profile', 28, anchor='ra', italic=True)
    F.text(dr, (1345, 330), 'ions leaving the oxide', 28, anchor='la', italic=True)
    F.text(dr, (60, 1130), 'One random stream per ion (jump-ahead in TRIM\'s own generator): the result does not depend on the number of threads.', 30, italic=True)
    F.save(img, os.path.join(OUT, 'fig1_structure.png'))


# ------------------------------------------------------------------------- Fig. 2: amorphous engine against lunasrim
def fig2():
    zs = []; kinds = {}
    for f in sorted(glob.glob(os.path.join(V, 'pc_run', 'gate1_json', '*.json'))):
        for t in json.load(open(f)).get('tests', []):
            if t.get('tested') and t.get('z') is not None and math.isfinite(t['z']):
                zs.append(t['z']); kinds[t.get('kind')] = kinds.get(t.get('kind'), 0) + 1
    zs = np.array(zs)
    edges = np.arange(-5.0, 5.01, 0.5)
    h = np.histogram(zs, edges)[0]
    dens = h / (len(zs) * 0.5)
    write_csv('fig2a_z_histogram.csv', ['z_low', 'z_high', 'tests', 'density'], [(edges[i], edges[i + 1], int(h[i]), dens[i]) for i in range(len(h))])
    # speeds: BENCHMARKS.md, table "User's PC (2026-11-14)", ions per second (reference lunasrim 1.0.0 on one core; this code on 1, 8, 16 threads)
    speed = [('B 30 keV, quick', 546, 39090, 266493, 398211), ('As 50 keV 7^{o}, quick', 504, 37192, 243950, 378449), ('P 20 keV, full cascades', 19.9, 1454, 10176, 15031),
             ('As 100 keV, full cascades', 4.3, 330, 2278, 3452), ('Ar 2 keV 45^{o}, monolayer', 112, 6532, 40652, 58346)]
    write_csv('fig2b_speed.csv', ['case', 'lunasrim_ions_per_s', 'threads1', 'threads8', 'threads16'], [(s[0].replace('^{o}', ' deg'),) + s[1:] for s in speed])
    img = F.canvas(2700, 1100)
    ax = F.Axes(img, (230, 80, 1230, 900), (-5, 5), (0, 0.5), xlabel='z = difference / standard error', ylabel='density of tests',
                xticks=[-4, -2, 0, 2, 4], yticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5], title='(a)  %d tests, 47 cases' % len(zs))
    ax.steps(edges, dens, F.BLUE, 5)
    xs = np.linspace(-5, 5, 201)
    ax.line(xs, np.exp(-xs ** 2 / 2) / math.sqrt(2 * math.pi), F.BLACK, 4, dash=(18, 12))
    ax.legend([('this code against lunasrim', F.BLUE, 'line', None), ('standard normal', F.BLACK, 'line', True)], xy=(260, 150))
    ax2 = F.Axes(img, (1560, 80, 2640, 900), (-0.6, 4.6), (0, 6), ylabel='ions per second', xticks=[], yticks=[0, 1, 2, 3, 4, 5, 6], ylog=True,
                 title='(b)')
    cols = [F.GREY, F.BLUE, F.GREEN, F.RED]
    for i, s in enumerate(speed):
        for k in range(4):
            x0 = i - 0.36 + k * 0.18
            ax2.dr.rectangle((ax2.X(x0), ax2.Y(math.log10(s[1 + k])), ax2.X(x0 + 0.16), ax2.Y(0)), fill=cols[k], outline=F.BLACK)
        F.text(ax2.dr, (ax2.X(i), 915 + (i % 2) * 40), s[0], 26, anchor='ma')
    ax2.legend([('lunasrim, 1 core', F.GREY, 's', None), ('this code, 1 thread', F.BLUE, 's', None), ('8 threads', F.GREEN, 's', None), ('16 threads', F.RED, 's', None)],
               xy=(2060, 150), size=28)
    F.save(img, os.path.join(OUT, 'fig2_amorphous.png'))
    print('   kinds of the tests with a z value:', kinds)
    print('   tests %d; |z| > 3: %d; |z| > 4: %d; mean %.3f; sd %.3f' % (len(zs), int((np.abs(zs) > 3).sum()), int((np.abs(zs) > 4).sum()), zs.mean(), zs.std(ddof=1)))


# ------------------------------------------------------------- Fig. 3: boron 1e13, on axis and 7 / 30 (Cai et al. 1999)
def fig3():
    img = F.canvas(2700, 1750)
    rows = []
    lim = {('fig1', 15): 3500, ('fig1', 35): 6000, ('fig1', 80): 10000, ('fig3', 15): 2500, ('fig3', 35): 4500, ('fig3', 80): 7500}
    for r, (fg, lab) in enumerate((('fig1', 'tilt 0^{o}, on the <100> axis'), ('fig3', 'tilt 7^{o}, rotation 30^{o}'))):
        for c, kev in enumerate((15, 35, 80)):
            d, y = sims(os.path.join(root, 'data', 'cai1999', '%s_sims_%dkeV.csv' % (fg, kev)))
            top = y.max(); xmax = lim[(fg, kev)]
            x0, y0 = 230 + c * 840, 80 + r * 830
            ax = F.Axes(img, (x0, y0, x0 + 700, y0 + 640), (0, xmax / 10.0), (top - 3.3, top + 0.3), xlabel='depth (nm)' if r == 1 else '',
                        ylabel='boron (cm^{-3})' if c == 0 else '', xticks=list(np.arange(0, xmax / 10.0 + 1, {3500: 100, 6000: 200, 10000: 250, 2500: 50, 4500: 100, 7500: 250}[xmax])),
                        yticks=[v for v in range(13, 20) if top - 3.3 <= v <= top + 0.3], ylog=True, title='%d keV, %s' % (kev, lab), size=28)
            for tag, col, dash, w in (('srim', F.BLUE, (20, 12), 4), ('K1_imsil', F.RED, None, 5)):
                x = np.load(os.path.join(V, 'phase5k', 'runs', '%s_%d_%s.npz' % (fg, kev, tag)))['x']
                e, ys, h = profile(x, top)
                ax.steps(e / 10.0, ys, col, w, dash)
                rows += [(fg, kev, tag, 0.5 * (e[i] + e[i + 1]) / 10.0, ys[i], int(h[i])) for i in range(len(h)) if e[i] < xmax and h[i] > 0]
            ax.line(d / 10.0, y, F.BLACK, 5)
            rows += [(fg, kev, 'sims', dd / 10.0, yy, None) for dd, yy in zip(d, y)]
            if r == 0 and c == 0:
                ax.legend([('SIMS (Cai et al.)', F.BLACK, 'line', None), ('default stopping', F.BLUE, 'line', True), ('channel stopping (preset)', F.RED, 'line', None)],
                          xy=(x0 + 30, y0 + 480), size=26)
    write_csv('fig3_boron_low_dose.csv', ['panel', 'keV', 'curve', 'depth_nm', 'log10_conc', 'ions_in_bin'], rows)
    F.save(img, os.path.join(OUT, 'fig3_boron_low_dose.png'))


# ------------------------------------------------- Fig. 4: boron 80 keV through thermal oxide (Park et al. 1991), absolute
def fig4():
    import compare as M
    IONS, BIN, DEPTH = 102400, 100.0, 34000
    meas = {}
    for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'park1991', 'fig2_fig3_levels.csv')) if not l.startswith('#')):
        meas[(r['figure'], int(r['oxide_nm']), float(r['level_cm3']))] = (float(r['depth_um']) * 1e3, float(r['half_width_um']) * 1e3)      # nm

    def depths(x, grp):
        edges = np.arange(0.0, DEPTH + 500 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])

        def one(xx, nn):
            with np.errstate(divide='ignore'):
                y = np.log10(np.histogram(xx, edges)[0] * 1e14 / (nn * BIN * 1e-8))
            y[~np.isfinite(y)] = -30.0
            return M.deepest_crossing(c, y, 17.0)[0]
        # error: the 20 stored groups of ions (interleaved, 5,120 ions each) as 20 disjoint subsets
        ng = int(grp.max()) + 1
        sub = np.array([one(x[grp == g], IONS / float(ng)) for g in range(ng)])
        return one(x, IONS) / 10.0, sub.std(ddof=1) / math.sqrt(ng) / 10.0

    img = F.canvas(2500, 1050); rows = []
    for c, (fg, lab) in enumerate((('fig2', 'tilt 0^{o}'), ('fig3', 'tilt 7^{o}, rotation 30^{o}'))):
        x0 = 250 + c * 1180
        ax = F.Axes(img, (x0, 80, x0 + 980, 860), (-4, 44), (300, 760), xlabel='thermal oxide (nm)', ylabel='depth at 10^{17} cm^{-3} (nm)' if c == 0 else '',
                    xticks=[0, 10, 20, 40], yticks=[300, 400, 500, 600, 700], title='B 80 keV, 10^{14} cm^{-2}, ' + lab)
        ox = [0, 10, 20, 40]
        for tag, col, mk, dash in (('srim', F.BLUE, 's', (20, 12)), ('preset', F.RED, '^', None)):
            dd = []
            for o in ox:
                z = np.load(os.path.join(V, 'phase5af', 'runs', '%s_ox%d_%s_div0.npz' % (fg, o * 10, tag)))
                v, e = depths(z['x'], z['grp']); dd.append(v)
                rows.append((fg, o, tag, v, e))
            ax.line(ox, dd, col, 4, dash); ax.points(ox, dd, col, marker=mk, fill=col)
        mm = [meas[(fg, o, 1e17)] for o in ox]
        ax.points(ox, [q[0] for q in mm], F.BLACK, r=11, fill=F.BLACK, yerr=[q[1] for q in mm])
        rows += [(fg, o, 'sims', q[0], q[1]) for o, q in zip(ox, mm)]
        if c == 0:
            ax.legend([('SIMS (Park et al.)', F.BLACK, 'o', None), ('default stopping', F.BLUE, 's', None), ('channel stopping (preset)', F.RED, '^', None)], xy=(x0 + 430, 150), size=28)
    write_csv('fig4_screen_oxide.csv', ['panel', 'oxide_nm', 'curve', 'depth_nm_at_1e17', 'error_nm'], rows)
    F.save(img, os.path.join(OUT, 'fig4_screen_oxide.png'))
    for r in rows:
        print('  ', r)


# --------------------------------------- Fig. 5: boron 20 keV on real (110) and (100) wafers (Hobler et al. 1995)
def fig5():
    img = F.canvas(2500, 1900); rows = []
    title = {'fig3': '(a)  along [110], (110) wafer', 'fig4': '(b)  along [100], (100) wafer', 'fig5': '(c)  (111) plane, tilt 10^{o}', 'fig6': '(d)  along [211], tilt 30^{o}'}
    col = {'1e13': F.RED, '1e14': F.GREEN, '1e15': F.BLUE}
    for i, fg in enumerate(('fig3', 'fig4', 'fig5', 'fig6')):
        x0, y0 = 250 + (i % 2) * 1180, 80 + (i // 2) * 900
        ax = F.Axes(img, (x0, y0, x0 + 980, y0 + 720), (0, 700), (15.8, 20.6), xlabel='depth (nm)' if i > 1 else '', ylabel='boron (cm^{-3})' if i % 2 == 0 else '',
                    xticks=[0, 100, 200, 300, 400, 500, 600, 700], yticks=[16, 17, 18, 19, 20], ylog=True, title=title[fg], size=30)
        for dose in ('1e13', '1e14', '1e15'):
            d, y = sims(os.path.join(root, 'data', 'hobler1995', '%s_%s.csv' % (fg, dose)))
            f = os.path.join(V, 'phase5bk', 'runs', '%s_%s_preset_damage.npz' % (fg, dose))
            e, ys, h = profile(np.load(f)['x'], y.max())
            ax.steps(e / 10.0, ys, col[dose], 4)
            ax.line(d / 10.0, y, F.BLACK, 4)
            rows += [(fg, dose, 'simulation', 0.5 * (e[k] + e[k + 1]) / 10.0, ys[k], int(h[k])) for k in range(len(h)) if e[k] < 7000 and h[k] > 0]
            rows += [(fg, dose, 'sims', dd / 10.0, yy, None) for dd, yy in zip(d, y)]
        if i == 1:
            ax.legend([('SIMS (Hobler et al.)', F.BLACK, 'line', None), ('simulation, 10^{13} cm^{-2}', F.RED, 'line', None), ('simulation, 10^{14}', F.GREEN, 'line', None),
                       ('simulation, 10^{15}', F.BLUE, 'line', None)], xy=(x0 + 440, y0 + 70), size=26)
    write_csv('fig5_boron_110_wafers.csv', ['panel', 'dose', 'curve', 'depth_nm', 'log10_conc', 'ions_in_bin'], rows)
    F.save(img, os.path.join(OUT, 'fig5_boron_wafers.png'))


# ---------------------------------------------- Fig. 6: boron 15 keV, 7 / 30, dose series (Tian et al. 1998, Fig. 10a)
def fig6():
    img = F.canvas(1500, 1150); rows = []
    ax = F.Axes(img, (260, 80, 1420, 950), (0, 250), (17.5, 21.5), xlabel='depth (nm)', ylabel='boron (cm^{-3})', xticks=[0, 50, 100, 150, 200, 250],
                yticks=[18, 19, 20, 21], ylog=True, title='B 15 keV, tilt 7^{o}, rotation 30^{o}')
    for dose, col in (('5e14', F.RED), ('2e15', F.GREEN), ('8e15', F.BLUE)):
        d, y = sims(os.path.join(root, 'data', 'tian1998', 'fig10a_sims_%s.csv' % dose))
        for model, dash, w in (('stat', None, 5), ('kadm', (20, 12), 4)):
            f = os.path.join(V, 'phase5p', 'runs', 'fig10a_sims_%s__%s__preset.npz' % (dose, model))
            e, ys, h = profile(np.load(f)['x'], y.max())
            ax.steps(e / 10.0, ys, col, w, dash)
            rows += [(dose, model, 0.5 * (e[k] + e[k + 1]) / 10.0, ys[k], int(h[k])) for k in range(len(h)) if e[k] < 3500 and h[k] > 0]
        ax.line(d / 10.0, y, F.BLACK, 5)
        rows += [(dose, 'sims', dd / 10.0, yy, None) for dd, yy in zip(d, y)]
    ax.legend([('SIMS (Tian et al.)', F.BLACK, 'line', None), ('statistical dose model', F.GREY, 'line', None), ('kinetic model', F.GREY, 'line', True),
               ('5x10^{14}, 2x10^{15}, 8x10^{15} cm^{-2}: red, green, blue', (255, 255, 255), 'line', None)], xy=(600, 150), size=27)
    write_csv('fig6_boron_dose.csv', ['dose', 'curve', 'depth_nm', 'log10_conc', 'ions_in_bin'], rows)
    F.save(img, os.path.join(OUT, 'fig6_boron_dose.png'))


# ------------------------------------------------------------------- Fig. 7: two-dimensional map at a mask edge
def fig7():
    sys.path.insert(0, os.path.join(V, 'phase6b'))
    import gate6b as G
    from openimplant import mask2d as M
    c = G.FIGS['fig2']
    f = os.path.join(G.RUNS, 'B5_t%g_r%g_ox%g_%s_n%d.npz' % (c['tilt'], c['twist'], c['oxide'], 'boron_imsil', G.NE))
    if not os.path.exists(f):
        raise SystemExit('cached run missing: %s (the figure is made from stored runs only)' % f)
    r = G.run_e(c['tilt'], c['twist'], c['oxide'], 'boron_imsil')
    BIN = 50.0
    ue = np.arange(-1500.0, 1501.0, BIN); xe = np.arange(0.0, 2001.0, BIN)
    m = M.mask_edge(r, opening=(-np.inf, 0.0), edge_angle=c['edge'], mask_thickness=0.0, lateral_edges=ue, depth_edges=xe, nb=8)
    with np.errstate(divide='ignore'):
        lg = np.log10(m.conc / 1e13)                   # log10 of concentration (cm^-3) per unit dose (cm^-2)
    img = F.canvas(2100, 1350); dr = F.ImageDraw.Draw(img)
    ax = F.Axes(img, (260, 170, 1760, 1170), (-150, 150), (200, 0), xlabel='lateral position (nm); the mask covers x > 0', ylabel='depth (nm)',
                xticks=[-150, -100, -50, 0, 50, 100, 150], yticks=[0, 50, 100, 150, 200], grid=False)
    pal = [(253, 231, 37), (181, 222, 43), (110, 206, 88), (53, 183, 121), (31, 158, 137), (38, 130, 142), (49, 104, 142), (62, 74, 137), (72, 40, 120)][::-1]
    rows = []
    for a in range(len(m.u)):
        for b in range(len(m.x)):
            v = lg[a, b]
            rows.append((m.u[a] / 10.0, m.x[b] / 10.0, m.conc[a, b] / 1e13, m.err[a, b] / 1e13))
            if not np.isfinite(v) or v < 1.0:
                continue
            k = min(8, int((v - 1.0) / 0.5))
            dr.rectangle((ax.X(ue[a] / 10.0), ax.Y(xe[b] / 10.0), ax.X(ue[a + 1] / 10.0), ax.Y(xe[b + 1] / 10.0)), fill=pal[k])
    dr.rectangle((ax.X(0), 110, ax.X(150), 170), fill=(110, 110, 110), outline=F.BLACK)
    F.text(dr, (ax.X(75), 122), 'mask', 30, fill=(255, 255, 255), anchor='ma')
    dr.rectangle((ax.x0, ax.y0, ax.x1, ax.y1), outline=F.BLACK, width=3)
    dr.line((ax.X(0), ax.y0, ax.X(0), ax.y1), fill=F.BLACK, width=2)
    for k in range(9):
        y = 230 + (8 - k) * 70
        dr.rectangle((1830, y, 1890, y + 70), fill=pal[k], outline=F.BLACK)
        F.text(dr, (1905, y + 35), '%.1f' % (1.0 + 0.5 * k) + (' +' if k == 8 else ''), 28, anchor='lm')
    F.text(dr, (1830, 160), 'log_{10}(C / dose)', 28)
    F.text(dr, (1830, 195), 'C in cm^{-3}, dose in cm^{-2}', 22)
    write_csv('fig7_mask_edge.csv', ['lateral_nm', 'depth_nm', 'conc_per_dose_cm-1', 'error'], rows)
    F.save(img, os.path.join(OUT, 'fig7_mask_edge.png'))
    print('   one ion in a depth bin of the open region = %.3g cm^-1 per unit dose; the lowest band (10 cm^-1) = %.1f ions' % (1.0 / (len(r.FIN) * BIN * 1e-8), 10.0 * len(r.FIN) * BIN * 1e-8))
    v, e = m.reach(1e14, 0.0, 1)
    print('   ions %d; reach of 1e14 cm^-3 under the mask at dose 1e13: %s +- %s A' % (len(r.FIN), v, e))


if __name__ == '__main__':
    todo = sys.argv[1:] or ['fig1', 'fig2', 'fig3', 'fig4', 'fig5', 'fig6', 'fig7']
    for name in todo:
        print(name); globals()[name]()
