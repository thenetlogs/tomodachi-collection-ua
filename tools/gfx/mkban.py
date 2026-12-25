"""mkban.py -- вигуки мініігор «УСПІХ!!», «ПРОВАЛ…», «УСЕ ТАК!!», «ШКОДА…», «УРА!», «ЕХ…» -> assets/redraw_obj/bk_*.png + jobs.json.
Літери намальовано лініями сталої товщини (як маркер у японському оригіналі), кожна — окремий спрайт і рухається по кадрах сама."""
import json, os, math
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'assets', 'redraw_obj')
GF = os.environ.get('TC_FONTS', os.path.join(H, '..', '..', '..', 'tomodachi-life', 'work', 'fonts_gf'))
Y, T, K, B0 = (0xff, 0xe6, 0), (0x83, 0xa4, 0xa4), (0x18, 0x18, 0x18), (0, 0, 0)
def arc(cx, cy, rx, ry, a, b, n=24): return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
# осьові лінії в рамці 0..1 × 0..1
G = {
 'У': [[(0, 0), (.08, .3), (.3, .5), (.55, .55)], [(1, 0), (.8, .5), (.55, .88), (.3, 1), (.08, .97)]],
 'С': [arc(.55, .5, .55, .5, -48, -312)],
 'П': [[(.04, 1), (0, .05), (.06, 0), (.94, 0), (1, .05), (.98, 1)]],
 'І': [[(.45, 0), (.55, 0)], [(.5, .43), (.5, 1)]],
 'Х': [[(.03, 0), (1, 1)], [(.97, 0), (0, 1)]],
 'Р': [[(.03, 1), (0, 0), (.5, 0)] + arc(.5, .3, .5, .3, -90, 90) + [(.03, .6)]],
 'О': [arc(.5, .5, .5, .5, 0, 360, 40)],
 'В': [[(0, 0), (0, 1)], [(0, 0), (.5, 0)] + arc(.5, .23, .38, .23, -90, 90) + [(0, .46)], [(.5, .46)] + arc(.52, .73, .48, .27, -90, 90) + [(0, 1)]],
 'А': [[(0, 1), (.1, .4), (.3, .03), (.5, 0), (.7, .03), (.9, .4), (1, 1)], [(.08, .66), (.92, .66)]],
 'Л': [[(0, .98), (.14, .9), (.24, .5), (.3, 0), (1, 0), (1, 1)]],
 'Е': [[(1, 0), (0, 0), (.03, 1), (1, 1)], [(.02, .5), (.85, .5)]],
 'Т': [[(0, 0), (1, 0)], [(.5, 0), (.5, 1)]],
 'К': [[(0, 0), (.03, 1)], [(.95, 0), (.12, .5), (1, 1)]],
 'Ш': [[(0, 0), (.02, 1), (1, 1), (1, 0)], [(.5, .05), (.5, 1)]],
 'Д': [[(.14, .74), (.26, .4), (.3, 0), (.82, 0), (.84, .74)], [(0, 1), (0, .74), (1, .74), (1, 1)]],
}
def glyph(ch, w, h, t, rot, col, line=K, drop=1):
    """w × h — розмір самої літери разом із товщиною t; навколо обвідка 1 px і drop px тіні знизу"""
    S = 8; P = 6; im = Image.new('L', ((w + 2 * P) * S, (h + 2 * P) * S), 0); d = ImageDraw.Draw(im); r = t * S / 2
    for ln in G[ch]:
        q = [((P + t / 2 + x * (w - t)) * S, (P + t / 2 + y * (h - t)) * S) for x, y in ln]
        for a, b in zip(q, q[1:]): d.line([a, b], fill=255, width=round(2 * r))
        for x, y in q: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    if rot: im = im.rotate(rot, Image.BICUBIC)
    m = im.resize((w + 2 * P, h + 2 * P), Image.BOX).load(); F = {(x, y) for x in range(w + 2 * P) for y in range(h + 2 * P) if m[x, y] >= 128}
    out = {(x + a, y + b) for x, y in F for a, b in ((1, 0), (-1, 0), (0, -1))} | {(x, y + 1 + k) for x, y in F for k in range(drop + 1)}; al = F | out
    x0, y0 = min(x for x, _ in al), min(y for _, y in al); g = Image.new('RGBA', (max(x for x, _ in al) - x0 + 1, max(y for _, y in al) - y0 + 1), (0,) * 4)
    for x, y in out - F: g.putpixel((x - x0, y - y0), line + (255,))
    for x, y in F: g.putpixel((x - x0, y - y0), col + (255,))
    return g
ROT = (4, -3, 3, -4, 4, -3); DY = (0, 1, -1, 1, 0, 1)
# назва: слово, розмір літери, товщина, колір, обвідка, ширини окремих літер
STY = {'uspikh': ('УСПІХ', 13, 20, 4.4, Y, K, {'І': 6}), 'proval': ('ПРОВАЛ', 11, 19, 3.2, T, K, {}), 'proval9': ('ПРОВАЛ', 10, 17, 3, T, K, {}), 'usetak': ('УСЕТАК', 14, 23, 4.6, Y, B0, {'Е': 13}),
       'shkoda': ('ШКОДА', 19, 25, 4.6, T, B0, {'К': 13, 'О': 17, 'А': 14}), 'ura': ('УРА', 21, 28, 5.4, Y, K, {}), 'eh': ('ЕХ', 26, 27, 6, T, K, {})}
N = lambda n: f'Scn/Scene/SceneTestNg{n}_LZ.bin'
U = lambda a, s, k: [a + s * i for i in range(k)]
# арх, файл, клітинка, кадри, слово, x0..x1, y низу літер, старі OAM, рух за OAM, [(w, h, тайл)] на літеру
JOBS = [
 (107, 'Obj_down', 4, range(4, 10), 'uspikh', (27, 102), 83, (2, 3, 4, 5, 6, 7), (6, 4, 3, 2, 6), [(16, 32, 26), (16, 32, 28), (16, 32, 30), (8, 32, 35), (16, 32, 33)]),
 (107, 'Obj_down', 10, range(10, 17), 'proval', (17, 96), 84, (0, 1, 2, 3, 4, 5, 6, 7), (7, 0, 6, 4, 7, 0), [(16, 32, u) for u in (36, 39, 41, 43, 45, 47)]),
 (110, 'Obj_down', 9, range(9, 15), 'usetak', (-60, 50), 84, (10, 11, 12, 13), (13, 12, 11, 13, 11, 10), [(16, 32, u) for u in U(81, 2, 6)]),
 (110, 'Obj_down', 15, range(15, 22), 'shkoda', (-57, 43), 86, (7, 8, 9, 10), (10, 9, 8, 7, 10), [(32, 32, 107), (16, 32, 111), (32, 32, 113), (32, 32, 117), (16, 32, 121)]),
 (117, 'Obj_down', 6, range(6, 11), 'ura', (35, 104), 83, (9, 10, 11, 12, 13, 14), (11, 9, 11), [(32, 32, u) for u in (318, 322, 326)]),
 (117, 'Obj_down', 11, range(11, 16), 'eh', (33, 94), 82, (5, 6, 7), (6, 5), [(32, 32, 336), (32, 32, 340)]),
 (119, 'Obj_down', 11, range(11, 16), 'uspikh', (-63, 12), 78, (2, 3, 4, 5, 6, 7), (6, 4, 3, 2, 6), [(16, 32, 215), (16, 32, 217), (16, 32, 219), (8, 32, 224), (16, 32, 222)]),
 (119, 'Obj_down', 16, range(16, 21), 'proval9', (-64, 6), 74, (0, 1, 2, 3, 4, 5, 6, 7), (7, 6, 5, 3, 7, 6), [(16, 32, u) for u in U(281, 2, 6)]),
 (125, 'Obj_down', 18, range(18, 23), 'ura', (40, 109), 3, (2, 3, 4, 5, 6, 7), (4, 2, 4), [(32, 32, u) for u in (313, 317, 321)]),
 (125, 'Obj_down', 23, range(23, 28), 'eh', (37, 98), 2, (3, 4, 5), (4, 3), [(32, 32, 328), (32, 32, 332)]),
 (133, 'Obj_up', 2, range(2, 7), 'ura', (21, 91), 90, (9, 10, 11, 12, 13, 14), (11, 9, 11), [(32, 32, u) for u in (80, 84, 88)]),
 (133, 'Obj_up', 7, range(7, 12), 'eh', (-34, 28), -39, (5, 6, 7), (6, 5), [(32, 32, 98), (32, 32, 102)]),
]
# три крапки: спільний тайл і їхні місця з японської (119 бере тайл, який звільнив «УСПІХ»)
DOTS = {'proval': (38, {1: (112, 74), 2: (105, 73), 3: (98, 72)}), 'proval9': (221, {0: (22, 65), 1: (15, 65), 2: (8, 65)})}
def build(jobs):
    os.makedirs(OUT, exist_ok=True); js = []
    for n, nc, cell, fr, w, (x0, x1), yb, old, ref, slots in jobs:
        t, gw, gh, th, col, line, ow = STY[w]; L = [glyph(c, ow.get(c, gw), gh, th, ROT[i % 6] if c != 'І' else 0, col, line) for i, c in enumerate(t)]
        tot = sum(g.width for g in L); gaps = len(L) - 1; sp = 7 if w == 'usetak' else 0; gap = min(1, (x1 - x0 + 1 - tot - sp) / gaps) if w != 'usetak' else (x1 - x0 + 1 - tot - sp) / gaps
        x = (x0 + x1 + 1 - tot - gap * gaps - sp) / 2; parts = []
        for i, (g, c, s, r) in enumerate(zip(L, t, slots, ref)):
            f = f'bk_{w}_{i}.png'; g.save(os.path.join(OUT, f)); parts.append(dict(png=f, w=s[0], h=s[1], unit=s[2], x=round(x), y=yb - g.height + 1 + DY[i % 6], ref=r)); x += g.width + gap + (sp if sp and i == 2 else 0)
        e = {}
        if w in DOTS: u, D = DOTS[w]; e = {'extra': [u]}; parts += [dict(copy=i, w=8, h=8, unit=u, x=dx, y=dy, ref=i) for i, (dx, dy) in D.items()]
        print(n, w, 'x', parts[0]['x'], '…', parts[len(L) - 1]['x'] + L[-1].width - 1, 'просвіт', round(gap, 1), [g.size for g in L])
        js.append(dict(arc=N(n), ncgr=nc + '.NCGR', ncer=nc + '.NCER', cell=cell, frames=list(fr), drop=list(old), parts=parts, **e))
    return js
if __name__ == '__main__':
    J = build(JOBS); f = os.path.join(OUT, 'jobs.json'); own = {(j['arc'], j['cell']) for j in J}
    old = [j for j in json.load(open(f)) if (j['arc'], j['cell']) not in own]; json.dump(J + old, open(f, 'w'), ensure_ascii=False, indent=1)
    use = {p['png'] for j in J + old for p in j.get('parts', [j]) if 'png' in p}; print('зайві png:', sorted(x for x in os.listdir(OUT) if x.endswith('.png') and x not in use))
