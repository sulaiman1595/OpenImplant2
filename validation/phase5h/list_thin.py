"""Phase 5h: list the thin (0.88) paths inside each of Figs. 1-3 of Cai et al. (page 9) to find the
simulated curves of the paper (Phase 5f used only the thick SIMS lines)."""
import ctypes, os
import numpy as np
import pypdfium2 as pdfium, pypdfium2.raw as R
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'Phenomenological electronic stopping power model.pdf')
page = pdfium.PdfDocument(PDF)[8]
paths = []
for o in page.get_objects(max_depth=3):
    if o.type != 2:
        continue
    w = ctypes.c_float(); R.FPDFPageObj_GetStrokeWidth(o.raw, w); m = o.get_matrix(); pts = []
    for i in range(R.FPDFPath_CountSegments(o.raw)):
        s = R.FPDFPath_GetPathSegment(o.raw, i); x = ctypes.c_float(); y = ctypes.c_float()
        R.FPDFPathSegment_GetPoint(s, x, y); pts.append(m.on_point(x.value, y.value))
    paths.append((round(w.value, 2), np.array(pts)))
frames = sorted([p for p in paths if p[0] == 7.88], key=lambda p: -p[1][:, 1].max())
for name, fr in zip(('fig1', 'fig2', 'fig3'), frames):
    L, Rr, B, T = fr[1][:, 0].min(), fr[1][:, 0].max(), fr[1][:, 1].min(), fr[1][:, 1].max()
    inside = [p for p in paths if p[0] != 7.88 and p[1][:, 0].min() >= L - 1 and p[1][:, 0].max() <= Rr + 1
              and p[1][:, 1].min() >= B - 1 and p[1][:, 1].max() <= T + 1]
    print(name, 'frame', round(L), round(Rr), round(B), round(T))
    for w, p in inside:
        print('   w %.2f  n %4d  x %.0f-%.0f  y %.0f-%.0f' % (w, len(p), p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()))
