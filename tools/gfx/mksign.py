"""mksign.py jp_dump/ -- таблички з японським написом, перемальовані українською: дошка «На пальчику» (TestNg105) -> assets/redraw_obj/.
Дерево під літерами — шматки тієї ж дошки (patchfill); різьблення: темна літера, світла крайка знизу-справа."""
import json, os, sys
import numpy as np
import patchfill
from PIL import Image, ImageDraw, ImageFont
from mkban import OUT, GF
def board(dump):
    s = Image.open(os.path.join(dump, 'Scn/Scene/SceneTestNg105/Obj_down_cell002.png')).convert('RGBA'); p = s.load(); w, h = s.size
    q = lambda c: tuple(v >> 3 for v in c[:3]); dark = {(5, 2, 0), (7, 3, 0), (9, 4, 0)}
    ink = {(x, y) for x in range(4, 73) for y in range(3, 57) if p[x, y][3] and (q(p[x, y]) in dark or p[x, y][0] > 0x90)}
    bad = {(x + a, y + b) for x, y in ink for a in (-1, 0, 1) for b in (-1, 0, 1)}
    m = np.zeros((h, w), bool); src = np.zeros((h, w), bool); src[3:57, 4:73] = True
    for x, y in bad: m[y, x] = True
    s = patchfill.fill(s, m, src, 2); p = s.load()
    f = ImageFont.truetype(os.path.join(GF, 'Shantell_Sans-800.ttf'), 17 * 4); g = Image.new('L', (w * 4, h * 4), 0); d = ImageDraw.Draw(g)
    for t, x, y in (('На', 38, 22), ('паль-', 39, 36), ('чику', 38, 49)): d.text((x * 4, y * 4), t, font=f, fill=255, anchor='ms')
    m = g.resize((w, h), Image.BOX).load(); F = {(x, y) for x in range(w) for y in range(h) if m[x, y] >= 120}
    for x, y in F:
        for a, b, c in ((1, 1, (0xac, 0x62, 0x10)), (0, 1, (0xa4, 0x5a, 0x10)), (-1, 0, (0x73, 0x39, 0)), (0, -1, (0x73, 0x39, 0))):
            if (x + a, y + b) not in F and p[x + a, y + b][3]: p[x + a, y + b] = c + (255,)
    for x, y in F: p[x, y] = (0x29, 0x10, 0, 255)
    return s
if __name__ == '__main__':
    im = board(sys.argv[1]); im.save(os.path.join(OUT, 'na_palchyku.png')); f = os.path.join(OUT, 'jobs.json')
    js = [j for j in json.load(open(f)) if j.get('png') != 'na_palchyku.png']
    js.append(dict(arc='Scn/Scene/SceneTestNg105_LZ.bin', ncgr='Obj_down.NCGR', ncer='Obj_down.NCER', cell=2, png='na_palchyku.png', x=48, y=-48, place={'0': [48, -48], '1': [112, -48], '2': [112, -16]}, frames=[2]))
    json.dump(js, open(f, 'w'), ensure_ascii=False, indent=1)
