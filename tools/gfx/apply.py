"""apply.py in.nds out.nds [preview_dir]  -- applies spec.JOBS"""
import sys, os, struct, importlib, ndspy.rom, ndspy.lz10 as lz, ndspy.narc
from label import *
from PIL import ImageDraw
spec = importlib.import_module(os.environ.get("SPEC", "spec"))
rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1])
jp = ndspy.rom.NintendoDSRom.fromFile(os.environ.get('TC_JP', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work', 'jp.nds')))
prev = sys.argv[3] if len(sys.argv) > 3 else None
fonts = {k: Font(ndspy.narc.NARC(lz.decompress(rom.getFileByName(f'Cmn/Font/FontLD{k}x_LZ.bin'))).files[0]) for k in ('08', '10', '12')}
Font.star = fonts['08']
class _F(dict):
    def __missing__(self, k):
        # 'T18' -> Inter Black 18px
        self[k] = TTFont(os.environ.get('TC_INTER', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fonts', 'Inter-Black.otf')), int(k[1:])); return self[k]
fonts = _F(fonts)
report = []
import copy
def pick(cv, te, tj, text, fpref, o):
    texts = text if isinstance(text, list) else [text]
    order = (fpref if isinstance(fpref, list) else [fpref]) if fpref else ['10', '08']
    tries = [(t, k) for t in texts for k in order]
    best = None
    for i, (t, k) in enumerate(tries):
        for dd in (0, -1, 1, -2, 2, -3, 3, -4, 4, -5, 5, -6, 6):
            snap = copy.deepcopy(te)
            oo = dict(o); oo['dx'] = o.get('dx', 0) + dd
            r = relabel(cv, te, tj, t, fonts[k], **oo)
            r['font'] = k; r['text'] = t; r['dd'] = dd
            if r['lost'] == 0: return r
            if best is None or r['lost'] < best[0]['lost']: best = (r, copy.deepcopy(te))
            te[:] = snap
    te[:] = best[1]; return best[0]

for arc, jobs in spec.JOBS.items():
    A = ndspy.narc.NARC(lz.decompress(rom.getFileByName(arc)))
    B = ndspy.narc.NARC(lz.decompress(jp.getFileByName(arc)))
    fn = A.filenames.files
    cache = {}
    def T(name):
        if name not in cache:
            g = ncgr(A.files[fn.index(name)]); gj = ncgr(B.files[fn.index(name)])
            cache[name] = (g, g['tiles'], gj['tiles'])
        return cache[name]
    shots = []
    for j in jobs:
        kind, cg, src, where, text = j[:5]; o = dict(j[5]) if len(j) > 5 else {}
        fpref = o.pop('font', None)
        g, te, tj = T(cg)
        if kind == 'cell':
            cells, _ = ncer(A.files[fn.index(src)]); sh = shift_of(g['mapping'])
            o.pop('maxuse', None)
            chg = {t for t in range(min(len(te), len(tj))) if te[t] != tj[t]}
            only = set()
            for oo in cells[where]:
                ts = [t for t, _, _ in oam_tiles(oo, sh)]
                if chg & set(ts) or o.get('alloams'): only |= set(ts)
            o.pop('alloams', None)
            for oo in cells[where]:
                if oo['tile'] in o.get('skip', ()): only -= {t for t, _, _ in oam_tiles(oo, sh)}
            o.pop('skip', None)
            group = o.pop('group', None)
            oi = o.pop('oams', None)
            cv = Canvas([cells[where][k] for k in oi] if oi else cells[where], sh, None if oi else only, te)
            r = pick(cv, te, tj, text, fpref, o)
            if group:
                # move letter OAMs of other frames together (same delta as first letter OAM) -> no split glyphs
                nb = bytearray(A.files[fn.index(src)])
                base = {oo['tile']: oo for oo in cells[where] if oo['tile'] << sh in only}
                for f in group:
                    lets = [oo for oo in cells[f] if oo['tile'] in base]
                    if not lets: continue
                    ref = lets[0]; dx_ = ref['x'] - base[ref['tile']]['x']; dy_ = ref['y'] - base[ref['tile']]['y']
                    for oo in lets:
                        b0 = base[oo['tile']]; x = (b0['x'] + dx_) & 0x1ff; y = (b0['y'] + dy_) & 0xff
                        a0, a1 = struct.unpack_from('<HH', nb, oo['off'])
                        struct.pack_into('<HH', nb, oo['off'], (a0 & 0xff00) | y, (a1 & 0xfe00) | x)
                A.files[fn.index(src)] = bytes(nb)
        else:
            cv = Canvas.from_screen(A.files[fn.index(src)][0x24:], 32)
            r = pick(cv, te, tj, text, fpref, dict(o, region=where))
        report.append((arc.split('/')[-1], r['text'], r))
        if prev: shots.append((j, cv, r))
    for name, (g, te, tj) in cache.items():
        A.files[fn.index(name)] = write_ncgr(A.files[fn.index(name)], g, te)
    rom.setFileByName(arc, lz.compress(A.save()))
    if prev and shots:
        pal = nclr(A.files[fn.index(spec.PAL.get(arc, [f for f in fn if f.endswith('.NCLR')][0]))])
        ims = []
        for j, cv, r in shots:
            g, te, tj = T(j[1])
            x0, y0, x1, y1 = r['region']
            xs = [p[0] for p in cv.m if y0 - 6 <= p[1] <= y1 + 6]; X0, X1 = min(xs), max(xs)
            im = Image.new('RGB', (X1 - X0 + 1, y1 - y0 + 13), (60, 60, 60)); px = im.load()
            pb = spec.PB.get((arc, j[1]), 0)
            for (x, y), l in cv.m.items():
                if X0 <= x <= X1 and y0 - 6 <= y <= y1 + 6:
                    v = cv.get(te, (x, y))
                    if v: px[x - X0, y - y0 + 6] = pal[(pb * 16 + v) % len(pal)]
            ims.append((r['text'], r, im))
        W = max(i.width for _, _, i in ims) + 4; H = sum(i.height + 3 for _, _, i in ims)
        sh = Image.new('RGB', (W, H), 'white'); yy = 0
        for t, r, i in ims: sh.paste(i, (0, yy)); yy += i.height + 3
        sh = sh.resize((W * 3, H * 3), Image.NEAREST)
        sh.save(os.path.join(prev, arc.split('/')[-1].replace('_LZ.bin', '.png')))
rom.saveToFile(sys.argv[2])
for a, t, r in report:
    flag = ' LOST %d px' % r['lost'] if r['lost'] else ''
    print(a, repr(t), 'w', r['w'], 'reg', r['region'], 'f', r['font'], 'c', r['color'], r['outline'], 'bg', r['bg'], flag)
