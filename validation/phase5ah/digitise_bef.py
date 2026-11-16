"""Phase 5ah, step 1: digitise the lowest-dose SIMS curves of panels b, e, f of Herzog, Simionescu, Hobler et al., ESSDERC 95,
(the same procedure and constants as validation/phase5ah/digitise_bef.py, which did panels a, c, d)
Fig. 1 (P 25 keV into Si; scan, 3981 x 5794 px bitonal image embedded in the PDF page 4).

Each panel shows, per dose, a simulation histogram (staircase: exactly horizontal and vertical strokes)
and the SIMS curve (a polyline with slanted strokes), about 5 px thick, overlapping in places.
Method:
 1. panel frame = the longest horizontal / vertical dark runs around a seed point; axes from the printed
    labels at the frame edges (depth 0 at the left edge, the last label at the right edge; 1e16 at the
    bottom, 1e21 at the top), checked on the minor ticks of the logarithmic axis (right frame edge);
 2. staircase mask = pixels lying in a horizontal dark run longer than HRUN px or in an upright vertical
    stroke (vertical runs longer than VRUN px forming a component at most VWID px wide), dilated by 2 px;
 3. SIMS candidates = dark pixels outside the staircase mask (slanted strokes only);
 4. the lowest-dose curve = per column the lowest candidate run, followed by continuity from the left
    (a run is accepted if it is at most UP0 + UP1 x gap decades above and DN0 + DN1 x gap decades below
    the last accepted point, gap = columns since that point; this rejects pieces of the higher-dose
    curves showing through where the lowest curve is masked);
 5. where the SIMS line runs flat or coincides with the staircase it is masked out: those columns are
    left empty (no value invented); levels are later interpolated across such gaps.
Outputs: data/herzog1995/<panel>_sims_lowdose.csv, overlay PNGs in validation/phase5ah/overlays, log.
usage: python validation/phase5ah/digitise_bef.py
"""
import os, sys, json, hashlib
import numpy as np
import pypdfium2 as pdfium
from scipy import ndimage
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'IEEE', 'Monte_Carlo_Simulation_of_Channeled_Phosphorus_Implantations_in_Silicon.pdf')
OUT = os.path.join(root, 'data', 'herzog1995'); OV = os.path.join(here, 'overlays')
os.makedirs(OUT, exist_ok=True); os.makedirs(OV, exist_ok=True)
logf = open(os.path.join(here, 'digitise_bef.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
# panel: (seed point inside the plot in image px, depth at the right frame edge (um), number of tick intervals on the
# depth axis (0.02 um each), condition, dose of the lowest curve)
PANELS = {'b': ((3150, 1500), 0.3, 15, 'P 25 keV, (110) Si, tilt 38 / rotate 90 (7 deg off [100])', '1.2e13'),
          'e': ((1450, 4200), 0.5, 25, 'P 25 keV, (110) Si, tilt 10 / rotate 0 (along a (111) plane)', '1.5e13')
          }   # panel f: its lowest-dose line lies inside the staircase most of the way; traced from seeds by trace_f.py
HRUN, VRUN, VWID = 30, 30, 9
UP0, UP1, DN0, DN1 = 0.12, 0.002, 0.25, 0.02     # allowed step from the last accepted point (decades, per column of gap)
UPMAX, DNMAX, BOTTOM = 0.30, 0.60, 32            # caps of that step; rows above the bottom frame left out (tick marks)
page = pdfium.PdfDocument(PDF)[3]
img = [o for o in page.get_objects(max_depth=3) if o.type == 3][0].get_bitmap().to_pil().convert('L')
A = np.asarray(img) < 128
sha = hashlib.sha256(open(PDF, 'rb').read()).hexdigest()


def run_extent(line, i):
    """extent [a, b] of the dark run of the 1-D boolean array containing index i (None if not dark)"""
    if not line[i]:
        return None
    a = i
    while a > 0 and line[a - 1]:
        a -= 1
    b = i
    while b < len(line) - 1 and line[b + 1]:
        b += 1
    return a, b


def frame(seed, half=560):
    """inner edges (left, right, top, bottom) of the plot frame around the seed.  The scan is slightly
    skewed, so a frame line is not one straight run: use the dark-pixel profile over a window of
    +-half px around the seed, smoothed over 9 px, and take on each side of the seed the nearest
    position where it exceeds 40 % of the window (45 % in Phase 5n; the bottom frame of panel f reaches 43 %); the inner edge is where the profile has fallen
    back below 20 % on the seed's side."""
    sx, sy = seed
    win = A[sy - half:sy + half, sx - half:sx + half]
    out = []
    for axis, c0 in ((0, sx), (1, sy)):                 # axis 0: profile over columns (vertical lines)
        prof = ndimage.uniform_filter1d(win.sum(axis).astype(float), 9) / (2 * half)
        mid = half
        lo = max(i for i in range(mid) if prof[i] > 0.40)
        while prof[lo] > 0.20:
            lo += 1
        hi = min(i for i in range(mid, 2 * half) if prof[i] > 0.40)
        while prof[hi] > 0.20:
            hi -= 1
        out += [c0 - half + lo, c0 - half + hi]
    return out[0], out[1], out[2], out[3]


meta = dict(source='Herzog et al., ESSDERC 95, Fig. 1', pdf_sha256=sha, panels={})
for name, (seed, xmax, ntx, cond, dose) in PANELS.items():
    L, Rr, T, B = frame(seed)
    P = A[T:B + 1, L:Rr + 1].copy(); h, w = P.shape
    # axis calibration from the tick marks (the scan is slightly skewed, the frame lines are thick and the
    # frame edge found above is not the axis origin):
    # depth: ticks on the bottom frame every 0.02 um, the long ones at multiples of 0.1 um;
    # concentration: the long decade ticks on the right frame, 1e20 being the first below the top.
    def ticks(count, need, maxw=14):
        idx = [i for i in range(8, len(count) - 8) if count[i] >= need]
        if not idx:
            return []
        g = np.split(np.array(idx), np.where(np.diff(idx) > 2)[0] + 1)
        return [(float(q.mean()), int(count[q].max())) for q in g if len(q) <= maxw]
    bt = ticks(P[h - 30:h, :].sum(0), 3)
    major = [t[0] for t in bt if t[1] >= 12 and t[0] < 0.75 * w]            # right of that the curves reach the axis
    bt = [t for t in bt if t[0] < 0.75 * w]
    s_min = float(np.median(np.diff([t[0] for t in bt])))
    use = []
    for x, _ in bt:
        i = int(round((x - major[0]) / s_min)) + 5                          # the first long tick is 0.1 um
        if abs((x - major[0]) / s_min - (i - 5)) < 0.12 and x < 0.75 * w:
            use.append((x, 0.02 * i))
    kx, cx = np.polyfit([u[0] for u in use], [u[1] for u in use], 1)
    rx = max(abs(kx * u[0] + cx - u[1]) for u in use)
    rt = [t[0] for t in ticks(P[:, w - 30:].sum(1), 12) if t[0] < 0.85 * h]
    log('panel %s: depth ticks at px %s; decade ticks at px %s' % (name, ' '.join('%.0f' % t[0] for t in bt), ' '.join('%.0f' % t for t in rt)))
    assert abs(rt[0] - h / 5.0) < 20, (name, rt)                            # the first decade tick is 1e20
    s_dec = rt[1] - rt[0]                                                   # 1e20 -> 1e19; later ticks may be hidden by curves
    assert abs(s_dec - h / 5.0) < 12, (name, rt)
    usey = []
    for j in range(4):                                                      # 1e20, 1e19, 1e18, 1e17
        y = min(rt, key=lambda t: abs(t - (rt[0] + j * s_dec)))
        if abs(y - (rt[0] + j * s_dec)) < 0.03 * s_dec:
            usey.append((y, 20 - j))
    ky, cy = np.polyfit([u[0] for u in usey], [u[1] for u in usey], 1)
    ry = max(abs(ky * u[0] + cy - u[1]) for u in usey)
    to_um = lambda px: kx * px + cx
    to_log = lambda py: ky * py + cy
    dev = float(ry); tg = usey
    log('panel %s axes: %d depth ticks (0.02 um apart, long at 0.1 um), max residual %.4f um; %d decade ticks, max residual %.4f decades; '
        'frame edges of the crop map to %.4f / %.4f um and 10^%.3f / 10^%.3f'
        % (name, len(use), rx, len(usey), ry, to_um(0), to_um(w - 1), to_log(h - 1), to_log(0)))
    # staircase mask
    hor = ndimage.binary_opening(P, structure=np.ones((1, HRUN), bool))
    ver = ndimage.binary_opening(P, structure=np.ones((VRUN, 1), bool))
    # a staircase edge is upright: its opened component is at most VWID px wide; a steep SIMS stroke is
    # slanted, so its component (tall runs in many neighbouring columns) is wider and is NOT masked
    lab, nl = ndimage.label(ver)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl[1].stop - sl[1].start > VWID:
            ver[sl][lab[sl] == i] = False
    stair = ndimage.binary_dilation(hor | ver, iterations=2)
    cand = P & ~stair
    cand = ndimage.binary_opening(cand, structure=np.ones((2, 2), bool))       # drop specks
    # lowest candidate run per column, continuity from the left
    pts = []; recent = []
    for x in range(15, w - 5):
        ys = np.where(cand[:, x])[0]
        ys = ys[(ys > 5) & (ys < h - BOTTOM)]
        if len(ys) == 0:
            continue
        runs = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
        runs = [r for r in runs if 2 <= len(r) <= 150]
        if not runs:
            continue
        yc = float(runs[-1].mean()); v = to_log(yc)
        if recent:
            gap = x - last_x
            if v > recent[-1] + min(UP0 + UP1 * gap, UPMAX) or v < recent[-1] - min(DN0 + DN1 * gap, DNMAX):
                continue
        pts.append((to_um(x), v, x, yc)); recent.append(v); last_x = x
    pts = np.array(pts)
    with open(os.path.join(OUT, '%s_sims_lowdose.csv' % name), 'w', newline='\n') as fh:
        fh.write('# Herzog et al., ESSDERC 95, Fig. 1%s, SIMS, lowest dose %s cm^-2 (%s); digitised from the scan, validation/phase5ah/digitise_bef.py\n' % (name, dose, cond))
        fh.write('depth_um,log10_conc\n')
        for d, v, _, _ in pts:
            fh.write('%.5f,%.4f\n' % (d, v))
    # overlay: panel in grey, staircase mask in blue, accepted points in red
    rgb = np.stack([np.where(P, 150, 255)] * 3, -1).astype(np.uint8)
    rgb[stair & P] = (120, 150, 255)
    for _, _, x, yc in pts:
        rgb[int(yc) - 1:int(yc) + 2, int(x)] = (255, 0, 0)
    Image.fromarray(rgb).save(os.path.join(OV, 'panel_%s.png' % name))
    cover = len(np.unique(pts[:, 2])) / float(w)
    meta['panels'][name] = dict(condition=cond, dose=dose, frame_px=[int(L), int(Rr), int(T), int(B)], depth_max_um=xmax,
                                log_tick_check_decades=dev, n_ticks=len(tg), points=int(len(pts)), column_coverage=cover,
                                px_per_um=1.0 / kx, px_per_decade=-1.0 / ky, depth_tick_residual_um=float(rx))
    log('panel %s (%s; lowest dose %s): frame %d x %d px; %d points (%.0f %% of the columns)' % (name, cond, dose, w, h, len(pts), 100 * cover))
    log('   peak 10^%.2f at %.4f um; last point %.4f um, 10^%.2f' % (pts[:, 1].max(), pts[pts[:, 1].argmax(), 0], pts[-1, 0], pts[-1, 1]))
json.dump(meta, open(os.path.join(OUT, 'digitise_bef.json'), 'w', newline='\n'), indent=1)
