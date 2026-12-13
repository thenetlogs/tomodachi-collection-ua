"""Redraw text labels in NCGR graphics (4bpp, OBJ cells or BG screens) with Ukrainian text."""
import struct, ndspy.rom, ndspy.lz10 as lz, ndspy.narc, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import nftr
from nitro import *
from collections import Counter

class Font:
    def __init__(self, data):
        self.cmap, self.glyphs, self.widths, info = nftr.full(data)
        c = info['cglp']; self.cw, self.ch, self.bpp = c['cellw'], c['cellh'], c['bpp']
    def glyph(self, ch):
        g = self.cmap.get(ord(ch), self.cmap.get(ord('?')))
        rows = nftr.render(self.glyphs[g], self.cw, self.ch, self.bpp)
        left, gw, adv = self.widths.get(g, (0, self.cw, self.cw))
        return rows, left, adv
    star = None
    def draw(self, text, spacing=0):
        """returns set of (x,y) pixels and width,height"""
        pts = set(); x = 0
        for ch in text:
            f = Font.star if (ch == '*' and Font.star and Font.star is not self) else self
            rows, left, adv = f.glyph(ch)
            for y, r in enumerate(rows):
                for xx, c in enumerate(r):
                    if c == '#': pts.add((x + left + xx, y))
            x += adv + spacing
        if not pts: return pts, 0, 0
        x0 = min(p[0] for p in pts); x1 = max(p[0] for p in pts)
        y0 = min(p[1] for p in pts); y1 = max(p[1] for p in pts)
        return {(a - x0, b - y0) for a, b in pts}, x1 - x0 + 1, y1 - y0 + 1

class TTFont:
    """thresholded TrueType font, duck-types Font.draw"""
    def __init__(self, path, size, thr=110):
        from PIL import ImageFont, features
        # Лише RAQM: з ним зібрано всі релізи; BASIC дає інші пікселі після порогу (інший ROM).
        if not features.check('raqm'):
            sys.exit('Pillow без libraqm: встанови його (macOS: brew install libraqm; Debian: apt install libraqm0)')
        self.f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM); self.thr = thr
    def draw(self, text, spacing=0):
        from PIL import ImageDraw
        W = int(self.f.getlength(text)) + 8 + abs(spacing) * len(text); H = self.f.size * 2
        im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); x = 2
        for ch in text:
            d.text((x, 2), ch, font=self.f, fill=255); x += self.f.getlength(ch) + spacing
        px = im.load(); pts = {(a, b) for a in range(W) for b in range(H) if px[a, b] >= self.thr}
        if not pts: return pts, 0, 0
        x0 = min(p[0] for p in pts); x1 = max(p[0] for p in pts); y0 = min(p[1] for p in pts); y1 = max(p[1] for p in pts)
        return {(a - x0, b - y0) for a, b in pts}, x1 - x0 + 1, y1 - y0 + 1

class Canvas:
    """maps canvas pixel -> list of (tile, k) for an OBJ cell"""
    def __init__(self, oams, shift, only=None, tiles=None):
        self.m = {}
        blocked = set()
        for o in oams:
            mine = []
            for t, dx, dy in oam_tiles(o, shift):
                for k in range(64):
                    xx, yy = dx + k % 8, dy + k // 8
                    if o['hf']: xx = o['w'] - 1 - xx
                    if o['vf']: yy = o['h'] - 1 - yy
                    mine.append(((o['x'] + xx, o['y'] + yy), t, k))
            for p, t, k in mine:
                if (only is None or t in only) and p not in blocked:
                    self.m.setdefault(p, []).append((t, k))
            if tiles is not None:
                for p, t, k in mine:
                    if t < len(tiles) and tiles[t][k] and not (only is not None and t in only): blocked.add(p)
    @staticmethod
    def from_screen(scr, w=32):
        c = Canvas([], 0); 
        for i in range(len(scr) // 2):
            v, = struct.unpack_from('<H', scr, i * 2)
            t, hf, vf = v & 0x3ff, (v >> 10) & 1, (v >> 11) & 1
            tx, ty = i % w, i // w
            for k in range(64):
                xx, yy = k % 8, k // 8
                if hf: xx = 7 - xx
                if vf: yy = 7 - yy
                c.m.setdefault((tx * 8 + xx, ty * 8 + yy), []).append((t, k))
        return c
    def get(self, tiles, p):
        l = self.m.get(p)
        if not l: return None
        t, k = l[0]
        return tiles[t][k] if t < len(tiles) else None
    def put(self, tiles, p, v):
        for t, k in self.m.get(p, []):
            if t < len(tiles): tiles[t][k] = v

def relabel(cv, tiles_en, tiles_jp, text, font, region=None, color=None, outline=None, bg=None, dy=0, dx=0, spacing=0, align='c', center='oam', maxw=None, two=False, erase=None, ow=1, ring2=None, jpfill=False, clear=None, margin=0):
    # diff region
    if region is None:
        diff = [p for p in cv.m if cv.get(tiles_en, p) != cv.get(tiles_jp, p)]
        if not diff: raise Exception('no diff for ' + text)
        x0 = min(p[0] for p in diff); x1 = max(p[0] for p in diff)
        y0 = min(p[1] for p in diff); y1 = max(p[1] for p in diff)
    else:
        x0, y0, x1, y1 = region
    inside = [(x, y) for (x, y) in cv.m if x0 <= x <= x1 and y0 <= y <= y1]
    cnt = Counter(cv.get(tiles_en, p) for p in inside)
    border = Counter(cv.get(tiles_en, (x, y)) for (x, y) in inside if x in (x0, x1) or y in (y0, y1))
    if bg is None: bg = border.most_common(1)[0][0]
    others = [(v, n) for v, n in cnt.most_common() if v != bg]
    if color is None: color = others[0][0]
    if outline is None and len(others) > 1 and others[1][1] > (0.2 if two else 0.6) * others[0][1]: outline = others[1][0]
    if outline == -1: outline = None
    if outline is not None:
        def touch(v):
            n = 0
            for (x, y) in inside:
                if cv.get(tiles_en, (x, y)) == v:
                    n += sum(cv.get(tiles_en, (x + a, y + b)) in (bg, None) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            return n / max(1, cnt[v])
        if touch(color) > touch(outline): color, outline = outline, color
    if erase:
        orig = {p: cv.get(tiles_en, p) for p in inside}
        for (x, y) in inside:
            if orig[(x, y)] in erase:
                for d in [k for j in range(1, 10) for k in (-j, j)]:
                    v = cv.get(tiles_en, (x, y + d))
                    if v is not None and v not in erase: cv.put(tiles_en, (x, y), v); break
    elif jpfill:
        for p in inside: cv.put(tiles_en, p, cv.get(tiles_jp, p))
    else:
        for p in ([(x, y) for (x, y) in cv.m if clear[0] <= x <= clear[2] and clear[1] <= y <= clear[3]] if clear else inside): cv.put(tiles_en, p, bg)
    pts, w, h = font.draw(text, spacing)
    cy = (y0 + y1 + 1) // 2
    row = [x for (x, y) in cv.m if y == cy]
    cx = (min(row) + max(row) + 1) // 2 if center == 'oam' and row else (x0 + x1 + 1) // 2
    ox = (cx - w // 2 if align == 'c' else x0 if align == 'l' else x1 + 1 - w) + dx
    oy = cy - h // 2 + dy
    pts = {(x + ox, y + oy) for x, y in pts}
    lost = [p for p in pts if p not in cv.m]
    if maxw is None: maxw = x1 - x0 + 2
    if w > maxw: lost += [None] * (w - maxw)
    ring = set(); r2 = set()
    if outline is not None:
        R = range(-ow, ow + 1)
        ring = {(x + a, y + b) for x, y in pts for a in R for b in R if abs(a) + abs(b) <= ow + (ow > 1)} - pts
        if ring2 is not None:
            r2 = {(x + a, y + b) for x, y in ring for a in (-1, 0, 1) for b in (-1, 0, 1)} - ring - pts
            for p in r2:
                if p in cv.m: cv.put(tiles_en, p, ring2)
        for p in ring:
            if p in cv.m: cv.put(tiles_en, p, outline)
    for p in pts: cv.put(tiles_en, p, color)
    edge = [p for p in (ring | r2) if p not in cv.m]
    lost += edge
    if margin:
        M = range(-margin, margin + 1)
        lost += [p for p in (pts | ring | r2) if p in cv.m and any((p[0] + a, p[1] + b) not in cv.m for a in M for b in M)]
    return dict(lost=len(lost), w=w, region=(x0, y0, x1, y1), color=color, outline=outline, bg=bg)

def pack(g, tiles):
    out = bytearray()
    for t in tiles:
        for k in range(0, 64, 2): out.append(t[k] | (t[k + 1] << 4))
    return bytes(out)

def write_ncgr(d, g, tiles):
    d = bytearray(d); b = pack(g, tiles); assert len(b) == g['dsize']
    d[g['data_off']:g['data_off'] + len(b)] = b; return bytes(d)
