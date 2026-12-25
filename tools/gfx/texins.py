"""texins.py in.nds out.nds -- вставити перемальовані 3D-текстури з редактора (assets/redraw_tex/<id>.png).
id = <архів через '__'>__<файл моделі без розширення>__<текстура>: Mdl__Misc__silhouette_3D__board__title ->
Mdl/Misc/silhouette_3D_LZ.bin, board.nsbmd, текстура title (палітра title_pl).
PNG як у redraws.py: alpha 0 = лишити як у ROM, #FF00FF = прозорий індекс 0 (лише якщо текстура має прозорий колір 0).
Палітрові формати (4/16/256 кольорів): палітра перебудовується з кольорів малюнка в межах її довжини; якщо кольорів
більше — k-means у 15-біт (зважено за кількістю пікселів), звіт показує, скільки пікселів наближено.
redraws.py --diff-подібне: texins.py --diff in.nds файли... -- цілий малюнок -> лише різниця відносно in.nds."""
import sys, os, glob, struct, ndspy.rom, ndspy.lz10 as lz, ndspy.narc, ndspy.model as M
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texdec import decode
DIFF = sys.argv[1] == '--diff'
if DIFF: sys.argv.pop(1)
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'assets', 'redraw_tex')
KEY = (255, 0, 255)
rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1])
q = lambda c: (c[0] >> 3, c[1] >> 3, c[2] >> 3)
raw = lambda cols: b''.join(struct.pack('<H', r | g << 5 | b << 10) for r, g, b in cols)

def kmeans(hist, k):
    """hist {c15: n} -> k кольорів 15-біт; старт — найчастіші й найвіддаленіші"""
    cs = sorted(hist, key=lambda c: -hist[c]); cent = [cs[0]]
    d2 = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b))
    while len(cent) < k:
        cent.append(max(cs, key=lambda c: min(d2(c, m) for m in cent) * hist[c] ** 0.5))
    for _ in range(30):
        grp = {i: [] for i in range(k)}
        for c in cs: grp[min(range(k), key=lambda i: d2(c, cent[i]))].append(c)
        new = []
        for i in range(k):
            g = grp[i]
            if not g: new.append(cent[i]); continue
            w = sum(hist[c] for c in g)
            new.append(tuple(round(sum(c[j] * hist[c] for c in g) / w) for j in range(3)))
        if new == cent: break
        cent = new
    return cent

def pal_off(d, name):
    """зміщення даних палітри name у BMD0/BTX0 за словником палітр TEX0 (не пошуком байтів: палітри бувають однакові)"""
    t = d.find(b'TEX0'); assert t > 0
    dict_off = t + struct.unpack_from('<I', d, t + 0x34)[0]; data_off = t + struct.unpack_from('<I', d, t + 0x38)[0]
    num = d[dict_off + 1]; p = dict_off + 4 + 8 + 4 * num
    unit = struct.unpack_from('<H', d, p)[0]; ent = p + 4; names = ent + unit * num
    for i in range(num):
        nm = bytes(d[names + 16 * i:names + 16 * i + 16]).rstrip(b'\0').decode('latin1')
        if nm == name: return data_off + (struct.unpack_from('<H', d, ent + unit * i)[0] << 3)
    raise KeyError(name)

files = [os.path.join(D, os.path.basename(x)) for x in sys.argv[2:]] if DIFF and len(sys.argv) > 2 else sorted(glob.glob(os.path.join(D, '*.png')))
arcs = {}
for f in files:
    b = os.path.basename(f)[:-4]; parts = b.split('__')
    arc = '/'.join(parts[:-2]) + '_LZ.bin'; mdl, tn = parts[-2], parts[-1]
    if arc not in arcs: arcs[arc] = ndspy.narc.NARC(lz.decompress(rom.getFileByName(arc)))
    A = arcs[arc]; fn = A.filenames.files
    mf = next(x for x in fn if x.split('.')[0] == mdl and A.files[fn.index(x)][:4] in (b'BMD0', b'BTX0'))
    data = bytearray(A.files[fn.index(mf)])
    tx = M.NSBMD(bytes(data)).exportNSBTX(); T = dict(tx.textures)[tn]; pal = dict(tx.palettes)[tn + '_pl']
    fmt = int(T.format); w, h = T.width, T.height; tr0 = T.isColor0Transparent
    assert fmt in (1, 2, 3, 4), (b, 'формат', fmt, 'поки не підтримується')
    cur = decode(T, pal); cp = cur.load()
    im = Image.open(f).convert('RGBA'); assert im.size == (w, h), (b, im.size, (w, h)); px = im.load()
    if DIFF:
        out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); o = out.load(); n = 0
        for y in range(h):
            for x in range(w):
                p, c = px[x, y], cp[x, y]
                want = None if p[3] < 128 else q(p); was = None if c[3] < 128 else q(c)
                if want != was: o[x, y] = (KEY + (255,)) if want is None else p[:3] + (255,); n += 1
        out.save(f); print(b, 'змінених пікселів', n); continue
    if fmt == 1:  # A3I5: прозорість і палітра лишаються, міняється лише номер кольору
        od = bytes(T.data1); nd = bytearray(od); cs = [(c.r, c.g, c.b) for c in pal.colors[:32]]; n = 0
        for i in range(w * h):
            p = px[i % w, i // w]
            if p[3] and p[:3] != KEY and q(p) != q(cp[i % w, i // w]):
                nd[i] = nd[i] & 0xe0 | min(range(len(cs)), key=lambda k: sum((a - b_) ** 2 for a, b_ in zip(cs[k], q(p)))); n += 1
        assert data.count(od) == 1, (b, 'не знайдено дані текстури в моделі')
        k = data.find(od); data[k:k + len(od)] = nd; A.files[fn.index(mf)] = bytes(data); print(b, f'{w}x{h} A3I5: змінено пікселів {n}'); continue
    # ціль: None = прозорий, інакше колір 15-біт
    tgt = [[None] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if p[3] == 0: c = cp[x, y]; tgt[y][x] = None if c[3] < 128 else q(c)
            elif p[:3] == KEY: tgt[y][x] = None
            else: tgt[y][x] = q(p)
    n = len(pal.colors); first = 1 if tr0 else 0; slots = min(n, 1 << {2: 2, 3: 4, 4: 8}[fmt]) - first
    hist = {}
    for row in tgt:
        for c in row:
            if c is not None: hist[c] = hist.get(c, 0) + 1
    assert tr0 or all(c is not None for row in tgt for c in row), (b, 'прозорість у текстурі без прозорого кольору')
    cols = sorted(hist, key=lambda c: -hist[c]) if len(hist) <= slots else kmeans(hist, slots)
    old = [(c.r, c.g, c.b) for c in pal.colors]
    newpal = old[:first] + cols + old[first + len(cols):]  # решта слотів лишається як була
    d2 = lambda a, b_: sum((x - y) ** 2 for x, y in zip(a, b_))
    lut = {c: first + min(range(len(cols)), key=lambda i: d2(c, cols[i])) for c in hist}
    approx = sum(hist[c] for c in hist if cols[lut[c] - first] != c)
    idx = [0 if c is None else lut[c] for row in tgt for c in row]
    bpp = {2: 2, 3: 4, 4: 8}[fmt]; per = 8 // bpp; nd = bytearray(len(T.data1))
    for i, v in enumerate(idx): nd[i // per] |= v << ((i % per) * bpp)
    od, op = bytes(T.data1), raw(old)
    assert data.count(od) == 1, (b, 'не знайдено дані текстури в моделі', data.count(od))
    po = pal_off(data, tn + '_pl'); assert bytes(data[po:po + len(op)]) == op, (b, 'палітра не на своєму місці')
    data[data.find(od):data.find(od) + len(od)] = nd; data[po:po + len(op)] = raw(newpal)
    A.files[fn.index(mf)] = bytes(data)
    print(b, f'{w}x{h} формат {fmt}: кольорів у малюнку {len(hist)}, слотів {slots}, наближено пікселів {approx}')
if not DIFF:
    for arc, A in arcs.items(): rom.setFileByName(arc, lz.compress(A.save()))
    rom.saveToFile(sys.argv[2])
