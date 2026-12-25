"""mknews.py jp_dump/ [картка.png] -- логотип «Mii Новини» (клітинки 10–15 і 9 у SceneMiiNews) -> assets/redraw_obj/news*.png; друга назва — картка на мапі (цілий екран -> redraws.py --diff).
Увесь напис одним шрифтом (Tektur Oblique, як у Tomodachi Life). Об'єм як в оригіналі: літера з білою обвідкою, блакитна грань угору-праворуч, темна праворуч, сіра тінь унизу."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from mkban import OUT, GF
TEKTUR = os.path.join(GF, '..', 'fonts_alt', 'Tektur_Oblique-900.ttf')
P = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def line(size, x0, base, W, H, track=0, shear=.12, space=.2, thr=128):
    """«Mii Новини» -> множина пікселів; base — рядок під літерами"""
    f = ImageFont.truetype(TEKTUR, round(size * 4)); g = Image.new('L', (W * 4, H * 4), 0); d = ImageDraw.Draw(g); x = x0 * 4
    for ch in 'Mii Новини':
        if ch == ' ': x += size * space * 4; continue
        d.text((x, base * 4), ch, font=f, fill=255, anchor='ls'); x += f.getlength(ch) + track * 4
    g = g.transform(g.size, Image.AFFINE, (1, shear, -shear * base * 4, 0, 1, 0), Image.BICUBIC); q = np.array(g.resize((W, H), Image.BOX)); return {(x, y) for y, x in zip(*np.where(q >= thr))}
grow = lambda F: {(x + a, y + b) for x, y in F for a in (-1, 0, 1) for b in (-1, 0, 1)}
def big():
    im = Image.new('RGBA', (256, 64), (0,) * 4); p = im.load(); F = line(43.5, 3, 40, 256, 64, track=-.6); W = grow(F); print('big', min(W), max(W), min(y for _, y in W), max(y for _, y in W))
    pl = lambda y: 'a4d5ee' if y < 17 else 'bddeee' if y < 27 else 'deeef6' if y < 34 else 'eef6ff'
    EX = [(1, 0), (2, -1), (3, -1), (4, -2), (5, -2), (6, -3)]; put = lambda x, y, c: p.__setitem__((x, y), P(c)) if 0 <= x < 256 and 0 <= y < 64 else None
    W |= {(x, y) for x in range(256) for y in range(64) if (x, y) not in W and sum((x + a, y + b) in W for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 3}  # поодинокі цятки у вузьких просвітах
    solid = set(W)  # плита суцільна: проміжки між літерами й між ніжками закриті до самого низу
    for y in range(64):
        row = sorted(x for x, yy in W if yy == y)
        for a, b in zip(row, row[1:]):
            if 1 < b - a <= (16 if y > 12 else 6): solid |= {(x, y) for x in range(a, b)}
    for k in (4, 3, 2):
        for x, y in solid: put(x + k, y + k, '838383')
    for x, y in solid: put(x + 1, y + 1, 'c5c5c5')
    E = {}
    for k in range(5, -1, -1):
        for x, y in solid: E[x + EX[k][0], y + EX[k][1]] = k
    for (x, y), k in E.items():
        if (x, y) in W: continue
        ahead = any((x + i, y) in W for i in range(1, 12)); sx, sy = x - EX[k][0], y - EX[k][1]; right = (sx + 1, sy) not in solid and (sx, sy - 1) in solid  # грань дивиться праворуч
        put(x, y, pl(y) if ahead or not right else ('83b4d5' if y < 10 else '4a6a83' if y < 24 else '737b7b' if y < 32 else '838383') if k > 0 else '83b4d5')
    for x, y in solid - W: put(x, y, pl(y))
    for x, y in W: p[x, y] = P('ffffff')
    for x, y in F: p[x, y] = P('007bc5' if y < 21 else '00629c' if y < 29 else '00528b')
    return im
def card():
    im = Image.open(os.path.join(sys.argv[1], 'Scn/Map/SceneMap2WndNews/Fw_news_screen.png')).convert('RGBA'); p = im.load(); blue = lambda c: c[3] and c[2] - c[0] > 70; col = {}
    for y in range(44, 68):
        c = [p[x, y][:3] for x in range(56, 108) if blue(p[x, y])]
        if c: col[y] = max(set(c), key=c.count) + (255,)
    tower = lambda x, y: (124 <= x <= 131) if y < 51 else (123 <= x <= 132) if y < 56 else (122 <= x <= 133)
    for y in range(42, 70):
        for x in range(46, 200): p[x, y] = ((213, 213, 213) if y % 2 == 0 else (172, 197, 213)) + (255,) if tower(x, y) else p[210, y]
    a, b = min(col), max(col); F = line(26.5, 52, b + 1, 256, 192, track=-.4); x0, x1 = min(F)[0], max(F)[0]; s = 128 - (x0 + x1 + 1) // 2; F = {(x + s, y) for x, y in F}
    for x, y in grow(F) - F: p[x, y] = (255, 255, 255, 255)
    for x, y in F: p[x, y] = col[min(max(y, a), b)]
    print('card', min(F)[0], max(F)[0], min(y for _, y in F), max(y for _, y in F)); return im
V = lambda *r: [x for q, n in r for x in [q] * n]
G = {'M': V(('11100000111', 1), ('11110001111', 1), ('11111011111', 1), ('11111111111', 2), ('11101110111', 2), ('11100100111', 1), ('11100000111', 4)), 'i': V(('111', 2), ('000', 1), ('111', 9)), 'Н': V(('111000111', 5), ('111111111', 2), ('111000111', 5)),
     'о': V(('01111110', 1), ('11111111', 1), ('11100111', 5), ('11111111', 1), ('01111110', 1)), 'в': V(('11111110', 1), ('11111111', 1), ('11100111', 1), ('11111110', 2), ('11100111', 2), ('11111111', 1), ('11111110', 1)),
     'и': V(('111000111', 2), ('111001111', 1), ('111011111', 1), ('111111111', 1), ('111110111', 1), ('111100111', 1), ('111000111', 2)), 'н': V(('11100111', 4), ('11111111', 2), ('11100111', 3))}
def small():
    """кут екрана: ті самі літери в натуральних пропорціях; 3 спрайти 32×16 з тайлів одного старого 64×32 (його низ був порожній)"""
    s = Image.open(os.path.join(sys.argv[1], 'Scn/Scene/SceneMiiNews/Obj_up_cell009.png')).convert('RGBA'); bot = s.getbbox()[3] - 2; F = set(); x = 0
    for ch in 'Mii Новини':  # попіксельно: у шрифту такого розміру літери злипаються
        if ch == ' ': x += 3; continue
        for r, row in enumerate(G[ch]): y = 13 - len(G[ch]) + 1 + r; F |= {(x + k + (13 - y) // 4, y) for k, c in enumerate(row) if c == '1'}
        x += len(G[ch][0]) + 2
    x1 = max(F)[0]; F = {(x + 94 - x1, y) for x, y in F}; im = Image.new('RGBA', (96, 16), (0,) * 4); p = im.load(); top = min(y for _, y in F)
    for a, b in grow(F): p[a, b] = P('f6ffff')
    for a, b in F: p[a, b] = P(('4acdff', '31a4e6', '1883d5', '0062bd')[min(3, (b - top) * 4 // (14 - top))])
    print('small', min(F)[0], max(F)[0], top, max(y for _, y in F), 'низ оригіналу', bot); return im, bot - 13
if __name__ == '__main__':
    big().save(os.path.join(OUT, 'news_big.png')); sm, sy = small()
    for i in range(3): sm.crop((32 * i, 0, 32 * i + 32, 16)).save(os.path.join(OUT, f'news_small{i}.png'))
    if len(sys.argv) > 2: card().save(sys.argv[2])
    f = os.path.join(OUT, 'jobs.json'); js = [j for j in json.load(open(f)) if 'MiiNews' not in j['arc']]; A = dict(arc='Scn/Scene/SceneMiiNews_LZ.bin', ncgr='Obj_up.NCGR', ncer='Obj_up.NCER')
    js += [dict(A, cell=15, png='news_big.png', x=-128, y=-31, place={str(i): [-128 + 64 * i, -31] for i in range(4)}, frames=[15]), dict(A, cell=9, frames=[9], drop=[0], parts=[dict(png=f'news_small{i}.png', w=32, h=16, unit=34 + 2 * i, x=26 + 32 * i, y=-99 + sy, ref=0) for i in range(3)])]
    json.dump(js, open(f, 'w'), ensure_ascii=False, indent=1)
