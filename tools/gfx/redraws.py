"""redraws.py in.nds out.nds -- вставити перемальовані BG-екрани з редактора (assets/redraw/<id>.png).
PNG містить лише змінені пікселі: прозорий (alpha 0) = лишити як у ROM, пурпуровий #FF00FF = прозорий індекс 0.
redraws.py --diff in.nds -- перетворити цілі екрани з редактора на «лише різницю» відносно in.nds (стан перед цим кроком).
id = шлях у ROM через '__': Scn__Map__SceneMap2WndCityhall__Fw_cityhall_screen -> Scn/Map/SceneMap2WndCityhall_LZ.bin, Fw_cityhall.NCGR/NSCR.
Кожен тайл: банк палітри, де всі кольори тайла є точно (порівняння у 15-біт); якщо пікселі тайла не змінилися відносно поточного ROM — тайл лишається як був."""
import sys, os, glob, ndspy.rom, ndspy.lz10 as lz, ndspy.narc
from bgtool import *
from PIL import Image
DIFF = sys.argv[1] == '--diff'
if DIFF: sys.argv.pop(1)
rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1])
KEY = (255, 0, 255)
H = os.path.dirname(os.path.abspath(__file__))
q = lambda c: tuple(v >> 3 for v in c[:3])
bad = 0
for f in sorted(glob.glob(os.path.join(H, 'assets', 'redraw', '*.png'))):
    b = os.path.basename(f)[:-4]; parts = b.split('__')
    arc = '/'.join(parts[:-1]) + '_LZ.bin'; base = parts[-1].rsplit('_screen', 1)[0]
    A = ndspy.narc.NARC(lz.decompress(rom.getFileByName(arc))); fn = A.filenames.files
    cg, sc = base + '.NCGR', base + '.NSCR'
    pl = base + '.NCLR' if base + '.NCLR' in fn else [x for x in fn if x.endswith('NCLR')][0]
    P = nclr(A.files[fn.index(pl)]); nb = len(P) // 16
    img = render_idx(A.files[fn.index(sc)][0x24:], ncgr(A.files[fn.index(cg)])['tiles'])
    im = Image.open(f).convert('RGBA'); W, Hh = im.size; assert (W, Hh) == (256, len(img)), (b, im.size, len(img))
    px = im.load(); changed = 0; miss = 0
    curc = lambda x, y: None if img[y][x][0] == 0 else q(P[img[y][x][1] * 16 + img[y][x][0]])
    if DIFF:
        out = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); o = out.load(); n = 0
        for y in range(Hh):
            for x in range(W):
                p = px[x, y]; w = None if p[3] < 128 else q(p)
                if w != curc(x, y): o[x, y] = (KEY + (255,)) if w is None else p[:3] + (255,); n += 1
        out.save(f); print(b, 'змінених пікселів', n); continue
    for y in range(Hh):
        for x in range(W):
            p = px[x, y]
            if p[3] == 0:
                c = curc(x, y); px[x, y] = (0, 0, 0, 0) if c is None else tuple(v << 3 for v in c) + (255,)
            elif p[:3] == KEY: px[x, y] = (0, 0, 0, 0)
    for ty in range(Hh // 8):
        for tx in range(32):
            cell = [(tx * 8 + k % 8, ty * 8 + k // 8) for k in range(64)]
            want = [px[x, y] for x, y in cell]
            cur = [(None if img[y][x][0] == 0 else q(P[img[y][x][1] * 16 + img[y][x][0]])) for x, y in cell]
            wq = [(None if p[3] < 128 else q(p)) for p in want]
            if wq == cur: continue
            changed += 1
            # банк — з найменшою сумарною похибкою кольору (а не кількістю промахів): інакше тайл,
            # де мало пікселів літери й багато фону, брав банк фону, і літера ставала сірою (квадратики на DSi)
            best = None
            for pb in sorted(range(nb), key=lambda k: k != img[cell[0][1]][cell[0][0]][1]):
                lut = {q(P[pb * 16 + i]): i for i in range(15, 0, -1)}
                full = [(i, q(P[pb * 16 + i])) for i in range(1, 16)]
                cost = sum(min(sum((a - d) ** 2 for a, d in zip(t[1], c)) for t in full) for c in wq if c is not None and c not in lut)
                if best is None or cost < best[0]: best = (cost, pb, lut, full)
                if cost == 0: break
            _, pb, lut, full = best
            err = sum(1 for c in wq if c is not None and c not in lut)
            if err:
                miss += err
            for (x, y), c in zip(cell, wq):
                if c is None: img[y][x] = (0, pb)
                elif c in lut: img[y][x] = (lut[c], pb)
                else: img[y][x] = (min(full, key=lambda t: sum((a - d) ** 2 for a, d in zip(t[1], c)))[0], pb)
    tiles, ents = encode(img)
    A.files[fn.index(cg)], A.files[fn.index(sc)] = write_bg(A.files[fn.index(cg)], A.files[fn.index(sc)], tiles, ents)
    rom.setFileByName(arc, lz.compress(A.save()))
    bad += miss
    print(b, 'тайлів змінено', changed, 'пікселів не з палітри', miss, 'тайлів', len(tiles), 'ємність', ncgr(A.files[fn.index(cg)])['dsize'] // 32)
if not DIFF: rom.saveToFile(sys.argv[2])
print('ВСЬОГО пікселів не з палітри:', bad)
