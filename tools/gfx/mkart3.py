"""mkart3.py jp_dump/ out/ -- третя пачка: заставка новин, пресконференція, предмети -> out/{tex,screen}; газети -> assets/redraw_obj + jobs.json."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from mkart2 import J, FT, load, save, fill, boxmask, text, lum
from mkban import GF
import patchfill
from mknews import TEKTUR
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'redraw_obj')
F9 = 'Fira_Sans_Condensed-900.ttf'
def quad(im, t, font, size, tl, w, h, shear, col, rot=False, outline=None, dx=0):
    """текст у паралелограмі: tl — верхній лівий кут, рядки зсунуті на shear*x (нахил сторінки)"""
    k = 4; W, H = (h, w) if rot else (w, h); g = Image.new('L', (W * k, H * k), 0)
    ImageDraw.Draw(g).text((W * k / 2 + dx * k, H * k / 2), t, font=FT(font, round(size * k)), fill=255, anchor='mm')
    if rot: g = g.rotate(-90, expand=True)
    q = Image.new('L', (im.width * k, im.height * k), 0); q.paste(g, (round(tl[0] * k), round(tl[1] * k)))
    q = q.transform(q.size, Image.AFFINE, (1, 0, 0, -shear, 1, shear * tl[0] * k), Image.BICUBIC).resize(im.size, Image.BOX)
    if outline:
        a = np.array(q) >= 110; b = a.copy()
        for sy in (-1, 0, 1):
            for sx in (-1, 0, 1): b |= np.roll(np.roll(a, sy, 0), sx, 1)
        im.paste(Image.new('RGBA', im.size, outline + (255,)), (0, 0), Image.fromarray((b * 255).astype('uint8')))
    im.paste(Image.new('RGBA', im.size, col + (255,)), (0, 0), q); return im
def qfill(im, tl, w, h, shear, col=None):
    """залити паралелограм: col або медіана його світлих/темних країв"""
    p = im.load()
    for x in range(int(tl[0]), int(tl[0] + w)):
        for y in range(round(tl[1] + shear * (x - tl[0])), round(tl[1] + shear * (x - tl[0]) + h)):
            if p[x, y][3]: p[x, y] = col + (255,)
def jingle():
    """картка нахилена на 13.4°. Старий логотип прибрано вздовж «вертикалі» картки (так само йдуть її краї), новий — з тією ж плитою й тінню, що у великого"""
    from PIL import ImageChops, ImageFilter
    sl, ux, uy = -0.239, .232, .973
    for p, dy, kind in (('News/news077/bg_screen', 0, 'screen'), ('News/news077/body__news_news2_b', 32, 'tex')):
        ref = load(p); a = np.array(ref).astype(float); base = lambda x: 97 + dy + (x - 67) * sl; o = a.copy(); H, W = a.shape[:2]
        def at(x, y): x, y = min(max(round(x), 0), W - 1), min(max(round(y), 0), H - 1); return a[y, x, :3]
        for x in range(63, 190):
            for y in range(int(base(x)) - 24, int(base(x)) + 8):
                v = (y - base(x)) * uy  # відстань від рядка
                if not -21 < v < 6: continue
                t = (v + 21) / 27; o[y, x, :3] = at(x - (v + 21.5) * ux, y - (v + 21.5) * uy) * (1 - t) + at(x + (6.5 - v) * ux, y + (6.5 - v) * uy) * t
        k = 4; S = (W * k, H * k); c = (69.5 * k, base(69.5) * k - k); T = Image.new('L', S, 0); d = ImageDraw.Draw(T); f = ImageFont.truetype(TEKTUR, round(21.5 * k)); x = c[0]
        for ch in 'Mii Новини':
            if ch == ' ': x += 3.5 * k; continue
            d.text((x, c[1]), ch, font=f, fill=255, anchor='ls'); x += f.getlength(ch) - 2.5
        T = T.transform(S, Image.AFFINE, (1, .14, -.14 * c[1], 0, 1, 0), Image.BICUBIC); O = T.filter(ImageFilter.MaxFilter(9))
        def sweep(m, dx, dy_, n):
            r = m
            for i in range(1, n + 1): r = ImageChops.lighter(r, ImageChops.offset(m, round(dx * k * i / n), round(dy_ * k * i / n)))
            return r
        plate = sweep(O, 4, -2, 8); shade = sweep(plate, 1.2, 1.8, 4); im = Image.fromarray(o.round().astype('uint8')); print('jingle ширина', round((x - c[0]) / k))
        grad = Image.new('RGBA', S); g = ImageDraw.Draw(grad)
        for y in range(S[1]): r = (c[1] - y) / k; g.line([(0, y), (S[0], y)], fill=((0, 120, 200) if r > 9 else (0, 98, 164) if r > 4.5 else (0, 80, 142)) + (255,))
        for m, col in ((shade, (118, 128, 134)), (plate, (188, 214, 238)), (O, (255, 255, 255)), (T, None)):
            r = lambda q: q.rotate(13.4, Image.BICUBIC, center=c).resize((W, H), Image.BOX); im.paste(r(grad) if col is None else Image.new('RGBA', (W, H), col + (255,)), (0, 0), r(m))
        save(im, p if kind == 'screen' else p.replace('/', '__'), ref, kind)
def press():
    """полотно йде в глибину: напис лежить у чотирикутнику оригінального (верх і низ сходяться праворуч), мікрофон лишається спереду"""
    p = 'News/news095/bg_screen'; ref = load(p); A = np.array(ref).astype(int); m = np.zeros(A.shape[:2], bool); src = lum(A) > 175; src[:24] = src[74:] = src[:, 160:] = False
    for y, x in boxmask(ref, (0, 18, 62, 58), lambda a: lum(a) < 150, 2): m[y, x] = True
    m[40:58, 122:159] = m[58:63, 143:159] = True; m[56:58, 128:139] = False; m[54:60, 124:140] |= lum(A)[54:60, 124:140] < 60; im = patchfill.fill(ref, m, src, 2)
    k = 4; f = FT('Fira_Sans_Extra_Condensed-900.ttf', 200); t = 'ПРЕСКОНФЕРЕНЦІЯ'; bb = f.getbbox(t, anchor='ls'); capt = f.getbbox('П', anchor='ls')[1]; w, h = bb[2], -capt; pad = 60
    L = Image.new('L', (w + 2 * pad, h + 2 * pad), 0); ImageDraw.Draw(L).text((pad, pad + h), t, font=f, fill=255, anchor='ls')
    x0, x1 = 3, 152; q = [(x0, 28.5), (x1, 43.5), (x1, 56), (x0, 46.5)]; s_ = [(pad, pad), (pad + w, pad), (pad + w, pad + h), (pad, pad + h)]; M, v = [], []
    for (X, Y), (u, z) in zip([(a * k, b * k) for a, b in q], s_): M += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -z * X, -z * Y]]; v += [u, z]
    print('пресконференція: пропорція літер', round((x1 - x0) / w / (15.2 / h), 2)); g = np.array(L.transform((im.width * k, im.height * k), Image.PERSPECTIVE, np.linalg.solve(np.array(M, float), v), Image.BICUBIC).resize(im.size, Image.BOX)) / 255 * .95
    B = np.array(im).astype(float); g[lum(B) < 150] = 0; B[..., :3] = B[..., :3] * (1 - g[..., None]) + np.array((14, 8, 8)) * g[..., None]; save(Image.fromarray(B.round().astype('uint8')), p, ref, 'screen')
def items():
    n = 'Mdl/Item/item{}_3D/item__item'; o = lambda i: n.format(i).replace('/', '__')
    ref = load(n.format('064')); im = fill(ref, boxmask(ref, (9, 29, 54, 37), lambda a: lum(a) < 215, 1))
    text(im, 'ДО СЛІЗ', F9, 9.5, (32, 33), (40, 70, 66)); save(im, o('064'), ref, 'tex')
    ref = load(n.format('162')); im = fill(ref, boxmask(ref, (24, 15, 42, 44), lambda a: lum(a) < 235, 1)); text(im, 'УСПІХ', 'Shantell_Sans-800.ttf', 11, (33, 29.5), (20, 20, 30), rot=-90); save(im, o('162'), ref, 'tex')
    ref = load(n.format('174')); im = fill(ref, boxmask(ref, (10, 18, 43, 53), lambda a: (lum(a) < 135) & (a[..., 0] - a[..., 2] < 75), 1)); text(im, 'САЛЮТ', 'Shantell_Sans-800.ttf', 13, (26, 35), (48, 28, 16), rot=52); save(im, o('174'), ref, 'tex')
    ref = load(n.format('191')); im = fill(ref, boxmask(ref, (14, 21, 34, 56), lambda a: (a[..., 1] > 78) & (a[..., 0] < 200), 1)); text(im, 'УДАЧІ', F9, 13, (24, 38.5), (134, 76, 8), rot=-90); save(im, o('191'), ref, 'tex')
JOBS = []
def cells(arc, nc, idx):
    import ndspy.rom, ndspy.narc, ndspy.lz10 as lz; from nitro import ncer, nclr
    r = ndspy.rom.NintendoDSRom.fromFile(os.path.join(D, '../../../../work/jp.nds')); A = ndspy.narc.NARC(lz.decompress(r.getFileByName(arc))); fn = A.filenames.files
    return ncer(A.files[fn.index(nc + '.NCER')])[0], nclr(A.files[fn.index(nc + '.NCLR')])
def job(arc, nc, cell, oams, im, x, y, png, C, P):
    """im — малюнок у координатах клітинки з лівим верхом (x, y); кольори -> найближчі з банку свого OAM"""
    im = im.convert('RGBA'); p = im.load(); done = set()
    for i in oams:
        o = C[cell][i]; bank = [tuple(v & 0xf8 for v in c[:3]) for c in P[o['pal'] * 16 + 1:o['pal'] * 16 + 16]]
        for Y in range(max(o['y'] - y, 0), min(o['y'] - y + o['h'], im.height)):
            for X in range(max(o['x'] - x, 0), min(o['x'] - x + o['w'], im.width)):
                if (X, Y) in done or p[X, Y][3] < 128: continue
                done.add((X, Y)); c = p[X, Y]; p[X, Y] = min(bank, key=lambda b: 3 * (b[0] - c[0]) ** 2 + 4 * (b[1] - c[1]) ** 2 + 2 * (b[2] - c[2]) ** 2) + (255,)
    im.save(os.path.join(D, png)); JOBS.append(dict(arc=arc, ncgr=nc + '.NCGR', ncer=nc + '.NCER', cell=cell, png=png, x=x, y=y, place={str(i): [C[cell][i]['x'], C[cell][i]['y']] for i in oams}))
def papers():
    arc = 'Scn/Scene/SceneTestNg44_LZ.bin'; C, P = cells(arc, 'OBJ', 0); S = -0.245
    for c, t in ((0, 'КОНСОЛЬ!'), (1, None), (2, 'УРЯТОВАНО')):
        im = load(f'Scn/Scene/SceneTestNg44/OBJ_cell00{c}'); im = im.copy()
        if t:
            a = np.array(im); dk = tuple(int(v) for v in np.median(a[19:27, 51:54, :3].reshape(-1, 3), 0)); lt = (225, 225, 225)
            qfill(im, (51, 17.5), 47, 12, S, (56, 56, 56)); quad(im, t, F9, 10 if c == 0 else 8.8, (50.5, 17.5), 48, 12, S, lt)
            qfill(im, (101, 5), 10, 36, S, (120, 118, 118)); quad(im, 'НОВИНИ', F9, 9.5, (101, 6), 10, 36, S, (226, 224, 224), rot=True)
        else:
            qfill(im, (51, 16), 45, 5, S, (72, 112, 224)); quad(im, 'Mii СПОРТ', F9, 8, (50, 15.5), 47, 6, S, (255, 255, 255))
            paper = tuple(int(v) for v in np.median(np.array(im)[66:72, 60:100, :3].reshape(-1, 3), 0)); qfill(im, (96, 6), 13, 55, S, paper)
            for i, ch in enumerate('ШЛЮБ'): quad(im, ch, 'Rubik-900.ttf', 14 if ch not in 'ШЮ' else 12, (95, 6 + i * 13.3), 14, 14, S, (240, 120, 16) if i == 0 else (208, 16, 88), outline=(72, 72, 200))
        job(arc, 'OBJ', c, range(len(C[c])), im, min(o['x'] for o in C[c]), min(o['y'] for o in C[c]), f'paper{c}.png', C, P)
if __name__ == '__main__':
    jingle(); press(); items(); papers()
    f = os.path.join(D, 'jobs.json'); L = json.load(open(f)); n = {j['png'] for j in JOBS}; L = [j for j in L if j.get('png') not in n] + JOBS; json.dump(L, open(f, 'w'), ensure_ascii=False, indent=1); print('спрайтів у списку', len(L))
