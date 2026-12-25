"""objins.py in.nds out.nds -- вставити перемальовані спрайти (OBJ) з assets/redraw_obj/jobs.json + <png>.
Запис: {arc, ncgr, ncer, cell, png, x, y, place: {номер OAM: [x, y]}, frames: [клітинки анімації], ref: номер OAM}.
png — шар напису в координатах клітинки (лівий верх = x, y); прозоре = індекс 0, #FF00FF = лишити піксель ROM (оригінал не зберігаємо). OAM з place переставляються
й повністю перемальовуються з png; решта клітинки не змінюється. В інших кадрах слово рухається цілим разом з OAM ref.
Літери окремо: {arc, ncgr, ncer, cell, frames, drop: [старі OAM], parts: [{png, w, h, unit, x, y, ref}]} — старі OAM слова замінюються новими
(copy: старий OAM — взяти його тайли; кількість може бути інша: таблиця OAM дописується в кінець KBEC); кожна літера рухається по кадрах, як старий OAM ref.
Кольори png мусять бути в банку палітри OAM (15 біт), напис мусить уміститися в OAM — інакше помилка."""
import sys, os, json, struct, ndspy.rom, ndspy.lz10 as lz, ndspy.narc
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nitro import ncgr, ncer, nclr, shift_of, oam_tiles, SHAPES
from label import write_ncgr
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'redraw_obj')
q = lambda c: tuple(v >> 3 for v in c[:3])
KEY = (255, 0, 255)

ATTR = {v: k for k, v in SHAPES.items()}
def regroup(b, cells, rep):
    """rep: {клітинка: [(старий OAM | None, a0, a1, a2)]} -> NCER з новими списками OAM у кінці KBEC"""
    i = b.find(b'KBEC'); size, n, ext, coff = struct.unpack_from('<IHHI', b, i + 4); assert not ext & 1
    base = i + 8 + coff; oam = base + n * 8; end = i + size; add = bytearray(); b = bytearray(b); pad = (-(end - oam)) % 4
    for c, L in rep.items():
        struct.pack_into('<H', b, base + c * 8, len(L)); struct.pack_into('<I', b, base + c * 8 + 4, end - oam + pad + len(add))
        for a in L: add += struct.pack('<3H', *a)
        add += bytes(-len(add) % 4)
    add = bytes(pad) + add; struct.pack_into('<I', b, i + 4, size + len(add)); struct.pack_into('<I', b, 8, len(b) + len(add))
    return bytes(b[:end] + add + b[end:])
def letters(A, j, d):
    fn = A.filenames.files; gi, ci = fn.index(j['ncgr']), fn.index(j['ncer']); g = ncgr(A.files[gi]); raw = A.files[ci]; cells, _ = ncer(raw); sh = shift_of(g['mapping'])
    pal = nclr(A.files[fn.index(j['ncer'].replace('NCER', 'NCLR'))]); T = g['tiles']; base = cells[j['cell']]; drop = j['drop']; pool = set()
    for i in drop: pool |= {t for t, _, _ in oam_tiles(base[i], sh)} | set(range(base[i]['tile'] << sh, (base[i]['tile'] + 1) << sh))
    pool |= {(u << sh) + k for u in j.get('extra', []) for k in range(1 << sh)}; old = [list(t) for t in T]  # extra — тайли, звільнені попереднім завданням
    for t in pool: T[t] = [0] * 64
    used = {}
    for p in j['parts']:
        if 'copy' in p:  # крапки «…» — той самий малюнок із японської, один на всіх
            for (t, _, _), (z, _, _) in zip(oam_tiles(dict(tile=p['unit'], w=p['w'], h=p['h']), sh), oam_tiles(base[p['copy']], sh)): assert t in pool and used.setdefault(t, 'dot') == 'dot'; T[t] = old[z]
            continue
        im = Image.open(os.path.join(d, p['png'])).convert('RGBA'); px = im.load(); assert im.width <= p['w'] and im.height <= p['h'], p; bank = [q(c) for c in pal[base[p['ref']]['pal'] * 16:][:16]]
        for t, dx, dy in oam_tiles(dict(tile=p['unit'], w=p['w'], h=p['h']), sh):
            assert t in pool, (p, 'тайл поза словом'); assert used.setdefault(t, p['png']) == p['png'], (p, 'тайл зайнятий', used[t])
            T[t] = [(bank.index(q(px[X, Y]), 1) if X < im.width and Y < im.height and px[X, Y][3] >= 128 else 0) for k in range(64) for X, Y in [(dx + k % 8, dy + k // 8)]]
    rep = {}
    for f in j['frames']:
        by = {o['tile']: o for o in cells[f]}; dropped = {base[i]['tile'] for i in drop}; L = []; done = False
        for o in cells[f]:
            if o['tile'] not in dropped: L.append(struct.unpack_from('<3H', raw, o['off'])); continue
            if done: continue
            done = True
            for p in j['parts']:
                r0 = base[p['ref']]; r = by[r0['tile']]; a0, a1, a2 = struct.unpack_from('<3H', raw, r['off']); s_, z_ = ATTR[(p['w'], p['h'])]
                L.append((a0 & 0x3f00 | s_ << 14 | (p['y'] + r['y'] - r0['y']) & 0xff, a1 & 0xe00 | z_ << 14 | (p['x'] + r['x'] - r0['x']) & 0x1ff, a2 & 0xfc00 | p['unit']))
        rep[f] = L
    A.files[gi] = write_ncgr(A.files[gi], g, T); A.files[ci] = regroup(raw, cells, rep)
    chk = ncer(A.files[ci])[0]
    strip = lambda c: [{**o, 'off': 0} for o in c]
    assert len(chk) == len(cells) and all(len(chk[f]) == len(rep[f]) if f in rep else strip(chk[f]) == strip(cells[f]) for f in range(len(cells)))
    assert not any(t in pool for f in range(len(cells)) if f not in rep for o in cells[f] for t, _, _ in oam_tiles(o, sh)), (j['arc'], j['cell'], 'тайли слова потрібні іншій клітинці')

def apply(rom, jobs, d=D):
    arcs = {}
    for j in jobs:
        if j['arc'] not in arcs: arcs[j['arc']] = ndspy.narc.NARC(lz.decompress(rom.getFileByName(j['arc'])))
        A = arcs[j['arc']]
        if 'parts' in j: letters(A, j, d); continue
        fn = A.filenames.files; gi, ci = fn.index(j['ncgr']), fn.index(j['ncer'])
        g = ncgr(A.files[gi]); cells, _ = ncer(A.files[ci]); sh = shift_of(g['mapping'])
        pal = nclr(A.files[fn.index(j.get('nclr', j['ncer'].replace('NCER', 'NCLR')))]); T = g['tiles']
        im = Image.open(os.path.join(d, j['png'])).convert('RGBA'); px = im.load(); base = cells[j['cell']]
        place = {int(k): v for k, v in j['place'].items()}; hit = set()
        for i, (ox, oy) in place.items():
            o = base[i]; bank = [q(c) for c in pal[o['pal'] * 16:o['pal'] * 16 + 16]]
            for t, dx, dy in oam_tiles(o, sh):
                for k in range(64):
                    X, Y = ox + dx + k % 8 - j['x'], oy + dy + k // 8 - j['y']; v = 0
                    if 0 <= X < im.width and 0 <= Y < im.height and px[X, Y][3] >= 128 and (X, Y) not in hit:
                        if px[X, Y][:3] == KEY: hit.add((X, Y)); continue  # піксель лишається як у ROM
                        c = q(px[X, Y]); assert c in bank[1:], (j['png'], 'кольору нема в палітрі', px[X, Y])
                        v = bank.index(c, 1); hit.add((X, Y))
                    T[t][k] = v
        lost = sum(px[x, y][3] >= 128 and (x, y) not in hit for x in range(im.width) for y in range(im.height))
        assert not lost, (j['png'], 'поза спрайтами пікселів', lost)
        A.files[gi] = write_ncgr(A.files[gi], g, T)
        nb = bytearray(A.files[ci]); ref = j.get('ref', next(iter(place))); r0 = base[ref]
        for f in j.get('frames', [j['cell']]):
            by = {o['tile']: o for o in cells[f]}; r = by[r0['tile']]; mx, my = r['x'] - r0['x'], r['y'] - r0['y']
            for i, (ox, oy) in place.items():
                o = by[base[i]['tile']]; a0, a1 = struct.unpack_from('<HH', nb, o['off'])
                struct.pack_into('<HH', nb, o['off'], (a0 & 0xff00) | (oy + my) & 0xff, (a1 & 0xfe00) | (ox + mx) & 0x1ff)
        A.files[ci] = bytes(nb)
    for a, A in arcs.items(): rom.setFileByName(a, lz.compress(A.save()))

if __name__ == '__main__':
    rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1]); J = json.load(open(os.path.join(D, 'jobs.json')))
    apply(rom, J); rom.saveToFile(sys.argv[2]); print('спрайтів вставлено:', len(J))
