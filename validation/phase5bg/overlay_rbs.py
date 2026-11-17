"""Phase 5bg, check added after the review: the by-eye readings of data/tian1998/rbs_edges_by_eye.csv drawn back on Tian's
Figs. 4(b) and 9(b) (red circle: edge at 75 %; blue square: the boron maximum as read; green line: the level of the flat RBS
tail as read here), -> runs/overlay_fig4b.png, runs/overlay_fig9b.png.   usage: python validation/phase5bg/overlay_rbs.py
Axis positions in the crops were found from the frame and the tick marks (pixels at 300 dpi; see the numbers below).
"""
import os
import pypdfium2 as pdfium
from PIL import ImageDraw, Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
doc = pdfium.PdfDocument(os.path.join(root, 'refs', 'Tian1998_KADM_IEEE_TED45_1226.pdf')); os.makedirs(os.path.join(here, 'runs'), exist_ok=True)
# page, crop box, (left, right) columns of 0 and xmax, xmax in A, rows of 100 % and 0 %
FIG = {'4b': (8, (1280, 1030, 2330, 1880), (149, 968), 3000.0, (100.0, 704.0)), '9b': (11, (180, 1060, 1240, 1910), (152, 979), 6000.0, (106.5, 713.0))}
EDGE = {'4b': [1440.0, 1590.0], '9b': [480.0, 1380.0, 2600.0]}
PEAK = {'9b': [(375.0, 85.0), (1250.0, 90.0), (2100.0, 90.0)]}
TAIL = {'4b': [(2300.0, 3000.0, 25.0), (2300.0, 3000.0, 33.0)], '9b': [(1050.0, 1300.0, 18.0), (1900.0, 2350.0, 39.0), (3300.0, 4000.0, 42.0)]}   # (from, to, level %) as read
for name, (page, box, (l, r), xmax, (y100, y0)) in FIG.items():
    im = doc[page - 1].render(scale=300 / 72, grayscale=True).to_pil().crop(box).convert('RGB'); dr = ImageDraw.Draw(im)
    X = lambda d: l + (r - l) * d / xmax; Y = lambda p: y0 + (y100 - y0) * p / 100.0
    for d in EDGE[name]:
        dr.ellipse((X(d) - 9, Y(75) - 9, X(d) + 9, Y(75) + 9), outline=(230, 0, 0), width=3)
    for d, p in PEAK.get(name, []):
        dr.rectangle((X(d) - 9, Y(p) - 9, X(d) + 9, Y(p) + 9), outline=(0, 0, 230), width=3)
    for a, b, p in TAIL[name]:
        dr.line((X(a), Y(p), X(b), Y(p)), fill=(0, 160, 0), width=3)
    im.resize((im.size[0] * 2, im.size[1] * 2), Image.LANCZOS).crop((200, 100, 2120, 1500)).save(os.path.join(here, 'runs', 'overlay_fig%s.png' % name))
print('written runs/overlay_fig4b.png, overlay_fig9b.png')
