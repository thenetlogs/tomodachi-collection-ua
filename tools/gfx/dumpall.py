"""dumpall.py ROM OUT  -> every 2D cell/screen and every 3D texture as RGBA PNG, plus index.json"""
import sys, os, json, struct, ndspy.rom, ndspy.lz10 as lz, ndspy.narc, ndspy.model as M, ndspy.texture as T
from PIL import Image
import ndspy.color; ndspy.color.prepareLUTs()
from texdec import decode
from nitro import nclr, ncgr, ncer, shift_of, oam_tiles
ROM, OUT = sys.argv[1], sys.argv[2]
r = ndspy.rom.NintendoDSRom.fromFile(ROM)
names = []
def walk(f, p=''):
    for x in f.files: names.append(p + x)
    for k, s in f.folders: walk(s, p + k + '/')
walk(r.filenames)
index = []
def save(im, rel, meta):
    path = os.path.join(OUT, rel); os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)
    meta['png'] = rel; meta['w'], meta['h'] = im.size; index.append(meta)

def cell_rgba(oams, tiles, pal, sh):
    x0 = min(o['x'] for o in oams); y0 = min(o['y'] for o in oams)
    x1 = max(o['x'] + o['w'] for o in oams); y1 = max(o['y'] + o['h'] for o in oams)
    im = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0)); px = im.load()
    for o in reversed(oams):
        for t, dx, dy in oam_tiles(o, sh):
            if t >= len(tiles): continue
            for k, v in enumerate(tiles[t]):
                if not v: continue
                xx = dx + k % 8; yy = dy + k // 8
                if o['hf']: xx = o['w'] - 1 - xx
                if o['vf']: yy = o['h'] - 1 - yy
                px[o['x'] - x0 + xx, o['y'] - y0 + yy] = pal[(o['pal'] * 16 + v) % len(pal)] + (255,)
    return im

def screen_rgba(scr, tiles, pal, b4):
    w = 32; n = len(scr) // 2; h = n // w
    im = Image.new('RGBA', (w * 8, h * 8), (0, 0, 0, 0)); px = im.load()
    for i in range(n):
        v, = struct.unpack_from('<H', scr, i * 2); t, hf, vf, pb = v & 0x3ff, (v >> 10) & 1, (v >> 11) & 1, v >> 12
        if t >= len(tiles): continue
        for k, c in enumerate(tiles[t]):
            if not c: continue
            xx, yy = k % 8, k // 8
            if hf: xx = 7 - xx
            if vf: yy = 7 - yy
            px[(i % w) * 8 + xx, (i // w) * 8 + yy] = pal[((pb * 16 if b4 else 0) + c) % len(pal)] + (255,)
    return im

def pick(fn, base, ext, alt=None):
    c = [f for f in fn if f.endswith(ext)]
    if not c: return None
    for f in c:
        if f[:-5] == base: return f
    parts = base.split('_')
    for f in c:
        if parts[0] in f and parts[-1] in f: return f
    return c[0]

def do_2d(arc, fn, files):
    tag = arc.replace('_LZ.bin', '')
    for f in fn:
        try:
            if f.endswith('NCER'):
                base = f[:-5]; cg = pick(fn, base, 'NCGR'); pl = pick(fn, base, 'NCLR')
                if not cg or not pl: continue
                g = ncgr(files[fn.index(cg)]); P = nclr(files[fn.index(pl)]); cells, _ = ncer(files[fn.index(f)]); sh = shift_of(g['mapping'])
                for ci, c in enumerate(cells):
                    if not c: continue
                    save(cell_rgba(c, g['tiles'], P, sh), f'{tag}/{base}_cell{ci:03d}.png',
                         dict(arc=arc, kind='OBJ', file=f, cell=ci, ncgr=cg, oams=[(o['x'], o['y'], o['w'], o['h']) for o in c]))
            elif f.endswith('NSCR'):
                base = f[:-5]; cg = pick(fn, base, 'NCGR'); pl = pick(fn, base, 'NCLR')
                if not cg or not pl: continue
                g = ncgr(files[fn.index(cg)]); P = nclr(files[fn.index(pl)])
                save(screen_rgba(files[fn.index(f)][0x24:], g['tiles'], P, g['b4']), f'{tag}/{base}_screen.png', dict(arc=arc, kind='BG', file=f, ncgr=cg))
        except Exception as e:
            print('ERR', arc, f, e)

def do_tex(arc, fname, data):
    tag = arc.replace('_LZ.bin', '')
    try:
        tx = M.NSBMD(data).exportNSBTX() if data[:4] == b'BMD0' else T.NSBTX(data)
    except Exception as e:
        print('ERR3D', arc, fname, e); return
    if tx is None: return
    pals = dict(tx.palettes) if tx.palettes else {}
    for tn, t in tx.textures:
        cand = [p for n, p in pals.items() if n.rstrip('_pl').startswith(tn[:6])] or list(pals.values())[:1]
        pal = next((pals[n] for n in pals if n.replace('_pl', '') == tn), cand[0] if cand else None)
        try:
            im = decode(t, pal)
        except Exception as e:
            print('ERRTX', arc, tn, e); continue
        save(im, f'{tag}/{fname.split(".")[0]}__{tn}.png', dict(arc=arc, kind='TEX', file=fname, tex=tn, fmt=str(t.format)))

SKIP = ('Msg/', 'Cmn/Font/', 'sound_data', 'Mdl/Body/')
for n in names:
    if n.startswith(SKIP): continue
    d = r.getFileByName(n)
    try:
        if n.endswith('_LZ.bin'): d = lz.decompress(d)
    except Exception: pass
    if d[:4] == b'NARC':
        a = ndspy.narc.NARC(d); fn = a.filenames.files; files = a.files
        if any(f.endswith(('NCER', 'NSCR')) for f in fn): do_2d(n, fn, files)
        for f, x in zip(fn, files):
            if x[:4] in (b'BMD0', b'BTX0'): do_tex(n, f, x)
    elif d[:4] in (b'BMD0', b'BTX0'):
        do_tex(n, n.split('/')[-1], d)
json.dump(index, open(os.path.join(OUT, 'index.json'), 'w'), ensure_ascii=False, indent=0)
print('total', len(index))
