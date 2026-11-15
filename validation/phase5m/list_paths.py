"""Phase 5m: list the vector paths on the figure pages of Cai et al., arXiv physics/9901057 (phosphorus)."""
import ctypes, os, sys
import numpy as np, pypdfium2 as pdfium, pypdfium2.raw as R
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
doc = pdfium.PdfDocument(os.path.join(root, 'refs', 'Cai1999_phosphorus_arXiv_physics_9901057.pdf'))
for pg in (5, 6, 7, 8):
    page = doc[pg]; print('PAGE', pg + 1, page.get_size())
    for o in page.get_objects(max_depth=3):
        if o.type != 2:
            continue
        w = ctypes.c_float(); R.FPDFPageObj_GetStrokeWidth(o.raw, w); m = o.get_matrix(); pts = []
        for i in range(R.FPDFPath_CountSegments(o.raw)):
            s = R.FPDFPath_GetPathSegment(o.raw, i); x = ctypes.c_float(); y = ctypes.c_float()
            R.FPDFPathSegment_GetPoint(s, x, y); pts.append(m.on_point(x.value, y.value))
        p = np.array(pts)
        r = ctypes.c_uint(); g = ctypes.c_uint(); b = ctypes.c_uint(); a = ctypes.c_uint(); R.FPDFPageObj_GetStrokeColor(o.raw, r, g, b, a)
        print('   w %.2f n %4d x %.0f-%.0f y %.0f-%.0f rgb %d %d %d' % (w.value * abs(m.a), len(p), p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(), r.value, g.value, b.value))
