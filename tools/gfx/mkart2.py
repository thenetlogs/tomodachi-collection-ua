"""mkart2.py jp_dump/ out/ -- 3D-текстури й фото новин із японськими написами -> out/{tex,screen}/<id>.png (цілі малюнки; у збірку через REDRAW_FULL).
Тло під написом: гармонійне заповнення (фото), пряма вздовж променя (банджі), інтерполяція чистих рядків (стрічка).
Кольори — лише з палітри самої картинки (найближчий), тож тайли BG і текстура лишаються у своїх палітрах."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from mkban import GF
J, O = sys.argv[1], sys.argv[2]
FT = lambda n, s: ImageFont.truetype(os.path.join(GF, n), s)
load = lambda p: Image.open(os.path.join(J, p + '.png')).convert('RGBA')
def save(im, src, ref, kind):
    """прозорі пікселі — як у ref; нові кольори -> найближчі з ref"""
    a, r = np.array(im).astype(int), np.array(ref).astype(int); pal = np.unique(r[r[..., 3] > 0][:, :3], axis=0)
    ch = (a[..., :3] != r[..., :3]).any(-1) & (r[..., 3] > 0); px = a[ch][:, :3]
    if len(px): a[ch, :3] = pal[((px[:, None] - pal[None]) ** 2 * [3, 4, 2]).sum(-1).argmin(1)]
    a[..., 3] = r[..., 3]; a[r[..., 3] == 0] = r[r[..., 3] == 0]
    os.makedirs(f'{O}/{kind}', exist_ok=True)
    f = src.replace('/', '__') if kind == 'screen' else src
    Image.fromarray(a.astype('uint8')).save(f'{O}/{kind}/{f}.png'); print(kind, f, int(ch.sum()))
def fill(im, mask):
    a = np.array(im).astype(float); m = np.zeros(a.shape[:2], bool)
    for y, x in mask: m[y, x] = True
    ys, xs = np.where(m); y0, y1, x0, x1 = max(ys.min() - 2, 0), min(ys.max() + 3, a.shape[0]), max(xs.min() - 2, 0), min(xs.max() + 3, a.shape[1])
    b, k = a[y0:y1, x0:x1, :3], m[y0:y1, x0:x1]; b[k] = b[~k].mean(0)
    for _ in range(600):
        p = np.pad(b, ((1, 1), (1, 1), (0, 0)), 'edge'); b[k] = ((p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)[k]
    return Image.fromarray(a.round().astype('uint8'))
def dil(m, n=1):
    for _ in range(n): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
def boxmask(im, box, test, n=1):
    a = np.array(im).astype(int); m = np.zeros(a.shape[:2], bool); x0, y0, x1, y1 = box; m[y0:y1, x0:x1] = test(a[y0:y1, x0:x1]); m = dil(m, n); k = np.zeros_like(m); k[y0:y1, x0:x1] = m[y0:y1, x0:x1]; return list(zip(*np.where(k)))
def text(im, t, font, size, xy, col, anchor='mm', rot=0, outline=None, ow=1, hard=False, skew=0):
    """текст із фільтром BOX із 4×; rot — поворот довкола xy; hard — поріг без згладжування"""
    g = Image.new('L', (im.width * 4, im.height * 4), 0); f = FT(font, round(size * 4)); c = (xy[0] * 4, xy[1] * 4)
    def one(sw):
        g = Image.new('L', (im.width * 4, im.height * 4), 0); ImageDraw.Draw(g).text(c, t, font=f, fill=255, anchor=anchor, stroke_width=sw)
        if rot: g = g.rotate(rot, Image.BICUBIC, center=c)
        g = g.resize(im.size, Image.BOX); return g.point(lambda v: 255 * (v >= 118)) if hard else g
    if outline: im.paste(Image.new('RGBA', im.size, outline + (255,)), (0, 0), one(ow * 4))
    im.paste(Image.new('RGBA', im.size, col + (255,)), (0, 0), one(0)); return im
lum = lambda a: a[..., :3].sum(-1) / 3

def bungee():
    ref = load('Mdl/Misc/bungee_3D/bungee__logo'); a = np.array(ref).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = dil((b > r + 30) | ((r > 200) & (g < 110)) | ((b > 205) & (r > 180)), 2); m[:16] = False; m &= a[..., 3] > 0
    m[:, :22] = False; m[:, 236:] = False; o = a.copy(); cx, cy = 128, 84
    for y, x in zip(*np.where(m)):
        for k in range(1, 200):
            t = 1 + k / 60; X, Y = round(cx + (x - cx) * t), round(cy + (y - cy) * t)
            if not (0 <= X < 256 and 0 <= Y < 64) or a[Y, X, 3] == 0: o[y, x, :3] = (255, 200, 0); break
            if not m[Y, X]: o[y, x] = a[Y, X]; break
    im = Image.fromarray(o.astype('uint8')); L = 'БАНДЖІ!'; f = FT('Rubik-900.ttf', 160); w = [f.getlength(c) / 4 + 2 for c in L]; x = 128 - sum(w) / 2
    P = []
    for c, cw in zip(L, w): u = (x + cw / 2 - 128) / 100; P.append((c, x + cw / 2, 38 + 7 * u * u, -9 * u)); x += cw
    W, R, B = (255, 255, 255), (255, 40, 0), (0, 32, 255)
    for dx, dy, col, sw in ((-2, 2, W, 6), (0, 0, W, 6), (-2, 2, R, 0), (-1, 1, R, 0), (0, 0, B, 0)):
        for c, X, Y, ang in P:
            g = Image.new('L', (1024, 256), 0); q = ((X + dx) * 4, (Y + dy) * 4); ImageDraw.Draw(g).text(q, c, font=f, fill=255, anchor='mm', stroke_width=sw); g = g.rotate(ang, Image.BICUBIC, center=q).resize((256, 64), Image.BOX).point(lambda v: 255 * (v >= 118))
            im.paste(Image.new('RGBA', im.size, col + (255,)), (0, 0), g)
    save(im, 'Mdl__Misc__bungee_3D__bungee__logo', ref, 'tex')
def flag():
    ref = load('Mdl/Misc/fountain_shop_3D/fountain__flag_small'); im = fill(ref, boxmask(ref, (1, 1, 31, 63), lambda a: a[..., 0] > 32, 1))
    for i, c in enumerate('РИНОК'): text(im, c, 'Shantell_Sans-800.ttf', 15.5, (16 + (1, 1, 0, -1, 1)[i], 8 + 12 * i), (245, 250, 245), rot=(3, -4, 2, -3, 3)[i])
    save(im, 'Mdl__Misc__fountain_shop_3D__fountain__flag_small', ref, 'tex')
def poster():
    ref = load('Mdl/Misc/fountain_shop_3D/fountain__poster'); im = fill(ref, boxmask(ref, (4, 1, 60, 62), lambda a: (lum(a) < 95) & (a[..., 0] - a[..., 2] < 70), 1))
    text(im, '-50%', 'Shantell_Sans-800.ttf', 14.5, (31, 15), (20, 16, 12)); text(im, 'знижка', 'Shantell_Sans-700.ttf', 13.5, (30, 48), (24, 20, 14)); save(im, 'Mdl__Misc__fountain_shop_3D__fountain__poster', ref, 'tex')
def balloon():
    ref = load('Mdl/Misc/Tch/mii_tch_balloon_3D/balloon__balloon.10'); a = np.array(ref); y0 = np.where(a[..., 3].any(1))[0]; cy = (y0[0] + y0[-1]) / 2
    im = fill(ref, boxmask(ref, (7, y0[0] + 2, 26, y0[-1] - 1), lambda a: lum(a) < 150, 1)); text(im, 'мрія', 'Shantell_Sans-700.ttf', 11.5, (16, cy), (24, 24, 24)); save(im, 'Mdl__Misc__Tch__mii_tch_balloon_3D__balloon__balloon.10', ref, 'tex')
def wall(n, L, s):
    ref = load(f'Mdl/Room/rm13_3D/rm13__wall_p{n}'); im = Image.new('RGBA', ref.size, ref.getpixel((0, 0)))
    for i, t in enumerate(L): text(im, t, 'Shantell_Sans-800.ttf', s, (16, 16 + (i - (len(L) - 1) / 2) * 13), (8, 8, 8), rot=2)
    save(im, f'Mdl__Room__rm13_3D__rm13__wall_p{n}', ref, 'tex')
def both(news, body, fn):
    for p, dy, kind in ((f'News/news{news}/bg_screen', 0, 'screen'), (f'News/news{news}/body__{body}', 32, 'tex')):
        ref = load(p); im = fn(ref.copy(), dy); save(im, p if kind == 'screen' else p.replace('/', '__'), ref, kind)
def ribbon(n):
    def f(im, dy):
        a = np.array(im).astype(float); u, v = 63 + dy, 137 + dy
        for y in range(38 + dy, 136 + dy):
            t = min(max((y - u) / (v - u), 0), 1); a[y, 77:101] = a[u, 77:101] * (1 - t) + a[v, 77:101] * t
        im = Image.fromarray(a.round().astype('uint8')); text(im, 'УРА!', 'Fira_Sans_Condensed-900.ttf', 10.5, (88.5, 47 + dy), (225, 20, 20)); text(im, f'{n} жителів', 'Fira_Sans-800.ttf' if os.path.exists(os.path.join(GF, 'Fira_Sans-800.ttf')) else 'Fira_Sans_Condensed-900.ttf', 13, (88.5, 92 + dy), (18, 18, 20), rot=-90); return im
    return f
def jubilee(im, dy):
    im = fill(im, boxmask(im, (174, 49 + dy, 255, 74 + dy), lambda a: (a[..., 0] - a[..., 1] > 6) | (lum(a) < 236), 1)); return text(im, 'ЮВІЛЕЙ', 'Playfair_Display-900.ttf', 17, (214, 61.5 + dy), (230, 30, 25))
def sign(im, t, font, size, xy, col, slope, op=.85, track=0):
    """напис на вивісці: рядок іде за нахилом вивіски, краї м'які, як у решти фото"""
    from PIL import ImageFilter
    g = Image.new('L', (im.width * 4, im.height * 4), 0); d = ImageDraw.Draw(g); f = FT(font, round(size * 4)); w = sum(f.getlength(c) + track * 4 for c in t) - track * 4; x = xy[0] * 4 - w / 2
    for c in t: d.text((x, xy[1] * 4), c, font=f, fill=255, anchor='lm'); x += f.getlength(c) + track * 4
    g = g.transform(g.size, Image.AFFINE, (1, 0, 0, -slope, 1, slope * xy[0] * 4), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.6)).resize(im.size, Image.BOX)
    im.paste(Image.new('RGBA', im.size, col + (255,)), (0, 0), g.point(lambda v: round(min(255, v * 1.1) * op))); return im
def building(im, dy):
    dark = (92, 113 + dy, 155, 127 + dy); a = np.array(im); box = a[115 + dy:126 + dy, 93:154]; box[box[..., :3].sum(-1) > 150] = tuple(a[115 + dy, 100]); im = Image.fromarray(a)
    red = lambda a: a[..., 0] - a[..., 2] > 14
    im = fill(im, boxmask(im, (22, 113 + dy, 90, 130 + dy), lambda a: (a[..., 0] - a[..., 2] > 14) & (a[..., 0] > 170), 1)); im = fill(im, boxmask(im, (170, 114 + dy, 211, 128 + dy), red, 1))
    sign(im, 'Дім Mii', 'Fira_Sans-800.ttf', 11, (123.5, 120.5 + dy), (236, 244, 240), .01, .95, .6)
    sign(im, 'Кафе Маріо', 'Fira_Sans_Condensed-800.ttf', 10.3, (57.5, 121 + dy), (222, 92, 72), -.065, .9, .5)
    return sign(im, 'Нінтен-бар', 'Fira_Sans_Extra_Condensed-800.ttf', 9.8, (189.5, 120.8 + dy), (220, 74, 56), .025, .9, .1)
def lottery():
    p = 'News/news114/bg_screen'; ref = load(p); im = fill(ref, boxmask(ref, (194, 63, 248, 84), lambda a: (lum(a) < 150) | (a[..., 0] - a[..., 1] > 60), 2)); F = 'Fira_Sans_Condensed-900.ttf'
    text(im, 'ЛОТЕРЕЯ', F, 13.5, (222, 75), (20, 16, 16), outline=(20, 16, 16)); text(im, 'ЛОТЕРЕЯ', F, 13.5, (221, 73.5), (230, 25, 25), outline=(255, 255, 255))
    im = fill(im, boxmask(im, (140, 92, 186, 110), lambda a: lum(a) < 110, 2)); text(im, 'на все життя', F, 10.5, (157, 102), (15, 15, 15), outline=(255, 255, 255))
    im = fill(im, boxmask(im, (206, 92, 239, 102), lambda a: lum(a) < 190, 1)); text(im, '22 серія', F, 10, (222, 97), (40, 36, 34)); save(im, p, ref, 'screen')
if __name__ == '__main__':
    bungee(); flag(); poster(); balloon(); wall(1, ('ПЕРЕ-', 'МОГА'), 9); wall(2, ('ЗДАМ', 'УСЕ!'), 9.5)
    for k, b, n in (('113', '10', 10), ('169', '30', 30), ('170', '50', 50), ('171', '00', 100)): both(k, f'news_iwai{b}_b', ribbon(n))
    both('026', 'news_depa3_b', jubilee); both('116', 'news_kanba2_b', building); lottery()
