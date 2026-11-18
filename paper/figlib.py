"""Small plotting helper for the paper's figures (Pillow only: no plotting library is installed in this project).
Print resolution: 300 dpi; a panel is laid out in pixels.  Text markup: ^{..} superscript, _{..} subscript."""
import math
import os
import re

from PIL import Image, ImageDraw, ImageFont

FONT = 'C:/Windows/Fonts/times.ttf' if os.path.exists('C:/Windows/Fonts/times.ttf') else None
FONT_I = 'C:/Windows/Fonts/timesi.ttf' if os.path.exists('C:/Windows/Fonts/timesi.ttf') else FONT
BLACK, GREY, RED, BLUE, GREEN, ORANGE, PURPLE = (0, 0, 0), (120, 120, 120), (200, 30, 30), (20, 80, 190), (20, 140, 60), (225, 130, 0), (130, 40, 160)


def font(size, italic=False):
    f = FONT_I if italic else FONT
    return ImageFont.truetype(f, size) if f else ImageFont.load_default()


def text(dr, xy, s, size=34, fill=BLACK, anchor='la', italic=False):
    """draws s with ^{..} / _{..} markup; anchor: first letter l / m / r (horizontal), second a (top) / m (middle)"""
    parts = [p for p in re.split(r'(\^\{[^}]*\}|_\{[^}]*\})', s) if p]
    fs, fsm = font(size, italic), font(int(size * 0.68), italic)
    widths = []
    for p in parts:
        small = p[0] in '^_' and p[1:2] == '{'
        widths.append(dr.textlength(p[2:-1] if small else p, font=fsm if small else fs))
    total = sum(widths)
    x = xy[0] - (0 if anchor[0] == 'l' else total / 2 if anchor[0] == 'm' else total)
    y = xy[1] - (size * 0.55 if anchor[1] == 'm' else 0)
    for p, w in zip(parts, widths):
        if p[0] == '^' and p[1:2] == '{':
            dr.text((x, y - size * 0.22), p[2:-1], font=fsm, fill=fill)
        elif p[0] == '_' and p[1:2] == '{':
            dr.text((x, y + size * 0.42), p[2:-1], font=fsm, fill=fill)
        else:
            dr.text((x, y), p, font=fs, fill=fill)
        x += w
    return total


def vtext(img, xy, s, size=34, fill=BLACK):
    """text rotated by 90 degrees (reading upwards), centred at xy"""
    tmp = Image.new('RGBA', (1600, int(size * 2.2)), (255, 255, 255, 0))
    d = ImageDraw.Draw(tmp)
    w = text(d, (10, int(size * 0.35)), s, size, fill)
    tmp = tmp.crop((0, 0, int(w) + 20, int(size * 2.2))).rotate(90, expand=True)
    img.paste(tmp, (int(xy[0] - tmp.size[0] / 2), int(xy[1] - tmp.size[1] / 2)), tmp)


class Axes(object):
    """a rectangular plot area with linear or log10 axes; y data for a log axis are given as log10 values when
    ylog='given' (the SIMS files hold log10 of the concentration)"""

    def __init__(self, img, box, xlim, ylim, xlabel='', ylabel='', title='', xticks=None, yticks=None, ylog=False, size=32, xfmt='%g', yfmt='%g',
                 ytick_labels=None, grid=True):
        self.img, self.dr = img, ImageDraw.Draw(img)
        self.x0, self.y0, self.x1, self.y1 = box            # left, top, right, bottom in pixels
        self.xlim, self.ylim, self.size = xlim, ylim, size
        dr = self.dr
        for i, v in enumerate(xticks or []):
            px = self.X(v)
            if grid:
                dr.line((px, self.y0, px, self.y1), fill=(225, 225, 225), width=2)
            dr.line((px, self.y1, px, self.y1 + 12), fill=BLACK, width=3)
            text(dr, (px, self.y1 + 18), xfmt % v, size, anchor='ma')
        for i, v in enumerate(yticks or []):
            py = self.Y(v)
            if grid:
                dr.line((self.x0, py, self.x1, py), fill=(225, 225, 225), width=2)
            dr.line((self.x0 - 12, py, self.x0, py), fill=BLACK, width=3)
            lab = ytick_labels[i] if ytick_labels else ('10^{%d}' % round(v) if ylog else yfmt % v)
            text(dr, (self.x0 - 18, py), lab, size, anchor='rm')
        dr.rectangle((self.x0, self.y0, self.x1, self.y1), outline=BLACK, width=3)
        if xlabel:
            text(dr, ((self.x0 + self.x1) / 2, self.y1 + 18 + size * 1.25), xlabel, size, anchor='ma')
        if ylabel:
            vtext(img, (self.x0 - size * 4.3, (self.y0 + self.y1) / 2), ylabel, size)
        if title:
            text(dr, (self.x0 + 14, self.y0 + 10), title, size, anchor='la')

    def X(self, v):
        return self.x0 + (self.x1 - self.x0) * (v - self.xlim[0]) / (self.xlim[1] - self.xlim[0])

    def Y(self, v):
        return self.y1 - (self.y1 - self.y0) * (v - self.ylim[0]) / (self.ylim[1] - self.ylim[0])

    def _clip(self, xs, ys):
        """list of runs of points inside the box (a run is broken where the curve leaves it)"""
        runs, cur = [], []
        for x, y in zip(xs, ys):
            ok = (x is not None and y is not None and not (isinstance(y, float) and math.isnan(y))
                  and self.xlim[0] <= x <= self.xlim[1] and self.ylim[0] <= y <= self.ylim[1])
            if ok:
                cur.append((self.X(x), self.Y(y)))
            elif cur:
                runs.append(cur); cur = []
        if cur:
            runs.append(cur)
        return runs

    def line(self, xs, ys, color=BLACK, width=5, dash=None):
        for run in self._clip(xs, ys):
            if len(run) < 2:
                continue
            if dash is None:
                self.dr.line(run, fill=color, width=width, joint='curve')
            else:
                on, off = dash
                pos, draw = 0.0, True
                for (ax, ay), (bx, by) in zip(run, run[1:]):
                    seg = math.hypot(bx - ax, by - ay)
                    t = 0.0
                    while t < seg:
                        step = min((on if draw else off) - pos, seg - t)
                        if draw:
                            f0, f1 = t / seg, (t + step) / seg
                            self.dr.line((ax + (bx - ax) * f0, ay + (by - ay) * f0, ax + (bx - ax) * f1, ay + (by - ay) * f1), fill=color, width=width)
                        t += step; pos += step
                        if pos >= (on if draw else off) - 1e-9:
                            pos, draw = 0.0, not draw

    def steps(self, edges, ys, color=BLACK, width=5, dash=None):
        """histogram outline: value ys[i] between edges[i] and edges[i + 1]"""
        xs, yy = [], []
        for i, v in enumerate(ys):
            xs += [edges[i], edges[i + 1]]; yy += [v, v]
        self.line(xs, yy, color, width, dash)

    def points(self, xs, ys, color=BLACK, r=9, fill=None, yerr=None, marker='o'):
        for i, (x, y) in enumerate(zip(xs, ys)):
            if not (self.xlim[0] <= x <= self.xlim[1] and self.ylim[0] <= y <= self.ylim[1]):
                continue
            px, py = self.X(x), self.Y(y)
            if yerr is not None:
                e = yerr[i]
                self.dr.line((px, self.Y(min(y + e, self.ylim[1])), px, self.Y(max(y - e, self.ylim[0]))), fill=color, width=3)
            if marker == 'o':
                self.dr.ellipse((px - r, py - r, px + r, py + r), outline=color, fill=fill, width=4)
            elif marker == 's':
                self.dr.rectangle((px - r, py - r, px + r, py + r), outline=color, fill=fill, width=4)
            else:
                self.dr.polygon([(px, py - r * 1.2), (px - r, py + r * 0.8), (px + r, py + r * 0.8)], outline=color, fill=fill)

    def legend(self, items, xy=None, size=None):
        """items: (label, color, kind, dash) with kind 'line', 'o', 's', '^'"""
        size = size or int(self.size * 0.92)
        x, y = xy or (self.x0 + 30, self.y0 + 60)
        for label, color, kind, dash in items:
            if kind == 'line':
                if dash:
                    for k in range(3):
                        self.dr.line((x + k * 32, y + size * 0.55, x + k * 32 + 20, y + size * 0.55), fill=color, width=5)
                else:
                    self.dr.line((x, y + size * 0.55, x + 90, y + size * 0.55), fill=color, width=5)
            else:
                px, py, r = x + 45, y + size * 0.55, 9
                if kind == 'o':
                    self.dr.ellipse((px - r, py - r, px + r, py + r), outline=color, fill=color, width=4)
                elif kind == 's':
                    self.dr.rectangle((px - r, py - r, px + r, py + r), outline=color, fill=color, width=4)
                else:
                    self.dr.polygon([(px, py - r * 1.2), (px - r, py + r * 0.8), (px + r, py + r * 0.8)], outline=color, fill=color)
            text(self.dr, (x + 108, y), label, size)
            y += int(size * 1.3)


def canvas(w, h):
    return Image.new('RGB', (w, h), 'white')


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, dpi=(300, 300))
    img.convert('RGB').save(os.path.splitext(path)[0] + '.pdf', resolution=300.0)
    print('written', os.path.relpath(path), img.size)
