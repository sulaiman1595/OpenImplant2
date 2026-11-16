"""Phase 5w, step 1: digitise the SIMS curves (thick black lines) of Posselt, Maeder, Groetzschel, Behar,
Appl. Phys. Lett. 83, 545 (2003), Figs. 1 and 2 (P 140 keV into (001) Si; raster images embedded in the PDF,
800 px wide, grey scale).

Method:
 - axes: the frame and the labelled tick marks were located on the images (pixel positions in curves.json,
   found from dark-pixel profiles along the frame; depth 0 is the left frame, ticks at 500 and 1000 nm; decade
   ticks on the left frame); linear maps px -> nm and px -> log10 C; the log prints the tick spacing checks;
 - thick lines: pixels darker than DARK that survive a morphological opening with a K x K square (removes the
   thin simulation histograms and tick marks; the grey thick line of Fig. 1(a) is lighter than DARK);
 - a curve is followed from a seed (picked on the image, curves.json) to the left and right: per column the
   run of surviving pixels whose centre is nearest to the straight-line prediction from the last NFIT accepted
   points is accepted if within TOL0 + TOL1 x gap px (at most TOLMAX); first / last columns end a curve where it
   merges with another thick line or runs into the noise.  Columns where nothing is accepted stay empty;
 - steep curves (the 7 deg profiles) are followed row by row instead (mode 'rows' in curves.json: the same
   procedure with the roles of column and row exchanged; first / last are rows then);
 - where a histogram drawn almost as thick runs beside the SIMS line (Fig. 2), 'prefer' in curves.json makes the
   follower take, of the runs within the tolerance, the lower one (column mode) or the deeper one (row mode).
Outputs: data/posselt2003/<curve>.csv (depth_nm, log10_conc), overlays in validation/phase5w/overlays, log.
usage: python validation/phase5w/digitise_posselt.py
"""
import os, json, hashlib
import numpy as np
import pypdfium2 as pdfium
from scipy import ndimage
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'crystal-trim results for P channeling.pdf')
OUT = os.path.join(root, 'data', 'posselt2003'); OV = os.path.join(here, 'overlays')
os.makedirs(OUT, exist_ok=True); os.makedirs(OV, exist_ok=True)
logf = open(os.path.join(here, 'digitise_posselt.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
CFG = json.load(open(os.path.join(here, 'curves.json')))
DARK, K, NFIT, TOL0, TOL1, TOLMAX, RUNMAX = 100, 4, 10, 4.0, 0.6, 18.0, 40
page = pdfium.PdfDocument(PDF)[2]
imgs = [o.get_bitmap().to_pil().convert('L') for o in page.get_objects(max_depth=3) if o.type == 3]
sha = hashlib.sha256(open(PDF, 'rb').read()).hexdigest()


def follow(runs_by_col, seed, x_from, x_to, step, prefer=0):
    sx, sy = seed; acc = []
    for x in range(sx, sx + 12 * step, step):
        rr = runs_by_col.get(x, [])
        if rr:
            y = min(rr, key=lambda t: abs(t - sy))
            if abs(y - sy) < 25:
                acc.append((x, y)); break
    if not acc:
        raise RuntimeError('seed %r: no line found' % (seed,))
    x = acc[-1][0] + step
    while (x <= x_to) if step > 0 else (x >= x_from):
        rr = runs_by_col.get(x, [])
        if rr:
            last = acc[-NFIT:]
            if len(last) >= 4 and abs(last[-1][0] - last[0][0]) >= 3:
                k = float(np.clip(np.polyfit([p[0] for p in last], [p[1] for p in last], 1)[0], -6.0, 6.0))
                pred = last[-1][1] + k * (x - last[-1][0])
            else:
                pred = last[-1][1]
            gap = abs(x - acc[-1][0])
            tol = min(TOL0 + TOL1 * gap, TOLMAX)
            ok = [t for t in rr if abs(t - pred) <= tol]
            if ok:
                # prefer = +1: of the runs within the tolerance take the one with the largest coordinate
                # (the lower one on the image / the deeper one in row mode), where a thick histogram runs beside the line
                acc.append((x, max(ok) if prefer > 0 else min(ok, key=lambda t: abs(t - pred))))
        x += step
    return acc


meta = dict(source='Posselt et al., Appl. Phys. Lett. 83, 545 (2003), Figs. 1, 2', pdf_sha256=sha, curves={})
for fig, fc in CFG.items():
    A = np.asarray(imgs[fc['image']]); D = A < DARK
    kk = fc.get('K', K)
    thick = ndimage.binary_opening(D, structure=np.ones((kk, kk), bool))
    rgb = np.stack([A] * 3, -1).astype(np.uint8)
    for pname, pc in fc['panels'].items():
        x0, x500, x1000 = pc['x_ticks']; yt = pc['y_ticks']                    # px of 0 / 500 / 1000 nm; {decade: px}
        kx = 1000.0 / (x1000 - x0); dec = sorted((int(d), float(y)) for d, y in yt.items())
        ky, cy = np.polyfit([y for d, y in dec], [d for d, y in dec], 1)
        log('%s%s axes: 0 / 500 / 1000 nm at px %.1f / %.1f / %.1f (500 nm tick maps to %.1f nm); decades %s; residual of the decade ticks %.3f decades'
            % (fig, pname, x0, x500, x1000, (x500 - x0) * kx, ' '.join('1e%d at %.1f' % d for d in dec), max(abs(ky * y + cy - d) for d, y in dec)))
        t, b = pc['rows']
        runs_by_col = {}
        for x in range(int(x0) + 3, int(pc['x_right']) - 2):
            ys = np.where(thick[t + 3:b - 2, x])[0] + t + 3
            if len(ys) == 0:
                continue
            rr = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
            rr = [float(r.mean()) for r in rr if 3 <= len(r) <= RUNMAX]
            if rr:
                runs_by_col[x] = rr
        for cname, cv in pc['curves'].items():
            rows_mode = cv.get('mode') == 'rows'
            # a curve is one or more segments, each with its own seed and range (where a histogram crosses the line,
            # a segment ends at the crossing and the next one starts from a seed on the far side)
            segs = cv.get('segments') or [dict(seed=sd_, first=cv['first'], last=cv['last']) for sd_ in cv['seeds']]
            lo = min(g['first'] for g in segs); hi = max(g['last'] for g in segs)
            if rows_mode:
                runs = {}
                for y in range(lo, hi + 1):
                    xx = np.where(thick[y, int(x0) + 3:int(pc['x_right']) - 2])[0] + int(x0) + 3
                    if len(xx) == 0:
                        continue
                    rr = np.split(xx, np.where(np.diff(xx) > 1)[0] + 1)
                    rr = [float(r.mean()) for r in rr if 3 <= len(r) <= RUNMAX]
                    if rr:
                        runs[y] = rr
            else:
                runs = runs_by_col
            pts = {}
            for g in segs:
                sd = (g['seed'][1], g['seed'][0]) if rows_mode else tuple(g['seed'])
                for step in (1, -1):
                    for u, v_ in follow(runs, sd, g['first'], g['last'], step, cv.get('prefer', 0)):
                        if g['first'] <= u <= g['last']:
                            pts[u] = v_
            P2 = sorted(((v_, u) if rows_mode else (u, v_)) for u, v_ in pts.items())          # (x px, y px), by depth
            xs = [q[0] for q in P2]
            with open(os.path.join(OUT, cname + '.csv'), 'w', newline='\n') as fh:
                fh.write('# Posselt et al., APL 83, 545 (2003), %s(%s), SIMS: %s; digitised, validation/phase5w/digitise_posselt.py\n' % (fig, pname, cv['what']))
                fh.write('depth_nm,log10_conc\n')
                for x, y in P2:
                    fh.write('%.2f,%.4f\n' % ((x - x0) * kx, ky * y + cy))
                    rgb[int(y) - 1:int(y) + 2, int(x) - 1:int(x) + 2] = (255, 0, 0)
            d = [(x - x0) * kx for x, y in P2]; v = [ky * y + cy for x, y in P2]
            log('   %-22s %s: %d points, %.0f-%.0f nm, 10^%.2f ... 10^%.2f; maximum 10^%.2f at %.0f nm'
                % (cname, cv['what'], len(xs), d[0], d[-1], v[0], v[-1], max(v), d[int(np.argmax(v))]))
            meta['curves'][cname] = dict(cv, figure=fig + pname, points=len(xs))
    Image.fromarray(rgb).save(os.path.join(OV, '%s.png' % fig))
json.dump(meta, open(os.path.join(OUT, 'digitise.json'), 'w', newline='\n'), indent=1)
