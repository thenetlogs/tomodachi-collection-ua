"""mapsigns.py in.nds out.nds [preview.png]"""
import sys, os, ndspy.rom, ndspy.lz10 as lz, ndspy.narc
from bgtool import *
from label import Font
from collections import Counter
from PIL import Image
SIGNS = {'Cityhall': 'Ратуша', 'Diagnosis': 'Профорієнтація', 'Question': 'Фонтан бажань', 'Entrance': 'Житловий дім',
         'Fountain': 'Фонтан бажань', 'Machine': 'Тестер сумісності', 'News': 'Новини Mii', 'Dome': 'Зала питань',
         'Ranking': 'Рейтинги', 'Shop_costume': 'Крамниця одягу', 'Shop_food': 'Продуктова', 'Shop_item': 'Ломбард',
         'Shop_reform': "Крамниця інтер'єрів", 'Vote': 'Зала голосування'}
rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1]); jp = ndspy.rom.NintendoDSRom.fromFile(os.environ.get('TC_JP', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work', 'jp.nds')))
font = Font(ndspy.narc.NARC(lz.decompress(rom.getFileByName('Cmn/Font/FontLD08x_LZ.bin'))).files[0])
prev = []
R0 = {}
SHOP = {'Dome': (26, 33), 'News': (35, 42), 'Shop_costume': (31, 39), 'Shop_food': (32, 39), 'Shop_item': (32, 39), 'Shop_reform': (35, 42)}
def D(a, b): return (a if a[0] else (0, 0)) != (b if b[0] else (0, 0))
for n, text in SIGNS.items():
    arc = f'Scn/Map/SceneMap2Wnd{n}_LZ.bin'
    A = ndspy.narc.NARC(lz.decompress(rom.getFileByName(arc))); B = ndspy.narc.NARC(lz.decompress(jp.getFileByName(arc))); fn = A.filenames.files
    cg = [f for f in fn if f.endswith('NCGR')][0]; sc = [f for f in fn if f.endswith('NSCR')][0]
    P = nclr(A.files[fn.index([f for f in fn if f.endswith('NCLR')][0])])
    ie = render_idx(A.files[fn.index(sc)][0x24:], ncgr(A.files[fn.index(cg)])['tiles'])
    ij = render_idx(B.files[fn.index(sc)][0x24:], ncgr(B.files[fn.index(cg)])['tiles'])
    rows = [y for y in range(14, 70) if any(D(ie[y][x], ij[y][x]) for x in range(30, 226))]
    r0 = R0.get(n, rows[0])
    if n in SHOP:
        y0, y1 = SHOP[n]
        tp = [(x, y) for y in range(y0, y1 + 1) for x in range(50, 206) if ie[y][x][0] == 1]
        col = Counter(ie[y][x] for x, y in tp).most_common(1)[0][0]
        x0 = min(p[0] for p in tp); x1 = max(p[0] for p in tp)
        for x, y in sorted(tp):
            k = x - 1
            while ie[y][k][0] == 1: k -= 1
            ie[y][x] = ie[y][k]
        r0 = y0
    else:
        diff = [(x, y) for y in range(r0, r0 + 9) for x in range(30, 226) if D(ie[y][x], ij[y][x])]
        x0 = min(p[0] for p in diff); x1 = max(p[0] for p in diff); y1 = max(p[1] for p in diff)
        col = Counter(ie[y][x] for x, y in diff if ie[y][x][0]).most_common(1)[0][0]
        for y in range(r0 - 1, y1 + 2):
            for x in range(x0 - 1, x1 + 2): ie[y][x] = ij[y][x]
    pts, w, h = font.draw(text)
    ox = 128 - w // 2; oy = (r0 + y1 + 1) // 2 - h // 2
    for x, y in pts: ie[oy + y][ox + x] = col
    tiles, ents = encode(ie)
    A.files[fn.index(cg)], A.files[fn.index(sc)] = write_bg(A.files[fn.index(cg)], A.files[fn.index(sc)], tiles, ents)
    rom.setFileByName(arc, lz.compress(A.save()))
    print(n, text, 'rows', r0, y1, 'x', x0, x1, 'w', w, 'col', col, 'tiles', len(tiles))
    im = Image.new('RGB', (256, 50)); px = im.load()
    for y in range(50):
        for x in range(256):
            c, pb = ie[y + 12][x]; px[x, y] = P[pb * 16 + c] if c else (40, 40, 40)
    prev.append(im)
rom.saveToFile(sys.argv[2])
if len(sys.argv) > 3:
    o = Image.new('RGB', (512, 100 * ((len(prev) + 1) // 2)))
    for i, im in enumerate(prev): o.paste(im, ((i % 2) * 256, (i // 2) * 50))
    o.resize((1024, o.height * 2), Image.NEAREST).save(sys.argv[3])
