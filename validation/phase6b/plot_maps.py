"""Phase 6b: pictures of the four 2-D maps of gate part E (our runs with the paper's own stopping set), drawn as the
figures of Hobler and Poetzl 1991 are: cross-section perpendicular to the mask edge, mask on the right, bands of
log10(concentration [cm^-3] / dose [cm^-2]) in steps of 0.5 from 5 down to 1.  The vertical line marks the reach of
the outermost contour read from the paper.  Needs the cached runs of gate6b.py E.
usage: python validation/phase6b/plot_maps.py   -> validation/phase6b/maps_hp91.png"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import gate6b as G
from openimplant import mask2d as M

SC = 0.16            # pixels per A (100 nm = 160 px)
BIN = 50.0
hp = json.load(open(os.path.join(here, 'hp91_reach.json')))
W, H = 720, 470
sheet = Image.new('RGB', (2 * W, 2 * H), 'white')
for i, (fg, c) in enumerate(G.FIGS.items()):
    r = G.run_e(c['tilt'], c['twist'], c['oxide'], 'hobler1991')
    ue = np.arange(-2000.0, 2501.0, BIN); xe = np.arange(0.0, 2501.0, BIN)
    m = M.mask_edge(r, opening=(-np.inf, 0.0), edge_angle=c['edge'], mask_thickness=0.0, lateral_edges=ue, depth_edges=xe, nb=8)
    with np.errstate(divide='ignore'):
        lg = np.log10(m.conc / 1e13)                   # [lateral, depth]
    im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
    x0, y0 = 20, 60                                    # pixel of u = -2000 A, depth 0
    for a in range(len(m.u)):
        for b in range(len(m.x)):
            v = lg[a, b]
            if v < 1.0:
                continue
            k = min(8, int((v - 1.0) / 0.5))           # band 0 (1-1.5) ... 8 (>= 5)
            col = (255 - 26 * k, 235 - 24 * k, 250 - 6 * k)
            dr.rectangle([x0 + ue[a] * SC + 2000 * SC, y0 + xe[b] * SC, x0 + ue[a + 1] * SC + 2000 * SC, y0 + xe[b + 1] * SC], fill=col)
    xe0 = x0 + 2000 * SC
    dr.rectangle([xe0, y0 - 40, x0 + 4500 * SC, y0], fill=(120, 120, 120))                       # the mask
    dr.line([x0, y0, x0 + 4500 * SC, y0], fill='black', width=2)
    dr.line([xe0, y0 - 40, xe0, y0 + 2500 * SC], fill='black', width=1)
    xp = xe0 + hp[fg]['reach_nm'] * 10.0 * SC
    dr.line([xp, y0, xp, y0 + 2500 * SC], fill=(220, 0, 0), width=2)
    v, e = m.reach(1e14, 0.0, 1)
    dr.text((x0, 8), '%s: B 5 keV, %s' % (fg, c['text']), fill='black')
    dr.text((x0, 24), 'outermost band (1e-4 of the top): ours reaches %.0f nm under the mask, paper %.0f nm (red line)' % (v / 10.0, hp[fg]['reach_nm']), fill='black')
    dr.line([x0 + 20, H - 20, x0 + 20 + 1000 * SC, H - 20], fill='black', width=2); dr.text((x0 + 20, H - 40), '100 nm', fill='black')
    dr.text((xe0 + 10, y0 - 30), 'mask', fill='white')
    sheet.paste(im, ((i % 2) * W, (i // 2) * H))
sheet.save(os.path.join(here, 'maps_hp91.png'))
print('written maps_hp91.png')
