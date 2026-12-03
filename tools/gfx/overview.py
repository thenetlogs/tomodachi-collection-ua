"""overview.py -> ov/<arc>__<ncgr>.png for each changed NCGR: OBJ cells or BG screens, EN|JP"""
import ndspy.rom, ndspy.lz10 as lz, ndspy.narc, os, struct
from label import *
from PIL import ImageDraw
import sys
ROM = sys.argv[1] if len(sys.argv) > 1 else '../work/en.nds'; FLT = sys.argv[2] if len(sys.argv) > 2 else ''; OUT = sys.argv[3] if len(sys.argv) > 3 else 'ov'
os.makedirs(OUT, exist_ok=True)
E0 = ndspy.rom.NintendoDSRom.fromFile('../work/en.nds')
a = ndspy.rom.NintendoDSRom.fromFile(ROM); b = ndspy.rom.NintendoDSRom.fromFile('../work/jp.nds')
names = {}
def walk(folder, prefix=''):
    for i, f in enumerate(folder.files): names[folder.firstID + i] = prefix + f
    for n, sub in folder.folders: walk(sub, prefix + n + '/')
walk(a.filenames)
def render_screen(scr, tiles, pal):
    w = 32; n = len(scr) // 2; h = n // w
    im = Image.new('RGB', (w * 8, h * 8), (40, 40, 40)); px = im.load()
    for i in range(n):
        v, = struct.unpack_from('<H', scr, i * 2); t, hf, vf, pb = v & 0x3ff, (v >> 10) & 1, (v >> 11) & 1, v >> 12
        if t >= len(tiles): continue
        for k, c in enumerate(tiles[t]):
            if not c: continue
            xx, yy = k % 8, k // 8
            if hf: xx = 7 - xx
            if vf: yy = 7 - yy
            px[(i % w) * 8 + xx, (i // w) * 8 + yy] = pal[(pb * 16 + c) % len(pal)]
    return im
for i, (x, y) in enumerate(zip(a.files, b.files)):
    n = names.get(i, '')
    if E0.files[i] == y or not n.startswith('Scn/') or FLT not in n: continue
    A = ndspy.narc.NARC(lz.decompress(x)); B = ndspy.narc.NARC(lz.decompress(y)); fn = A.filenames.files
    for j, f in enumerate(fn):
        if not f.endswith('NCGR') or A.files[j] == B.files[j]: continue
        E0A = ndspy.narc.NARC(lz.decompress(E0.files[i])); gE = ncgr(E0A.files[j])
        ga = ncgr(A.files[j]); gb = ncgr(B.files[j])
        mark = {t for t, (p, q) in enumerate(zip(gE['tiles'], gb['tiles'])) if p != q}
        base = f[:-5]
        pals = [p for p in fn if p.endswith('NCLR')]
        pal = next((p for p in pals if p[:-5] == base), None) or next((p for p in pals if base.split('_')[0] in p and base.split('_')[-1] in p), pals[0])
        P = nclr(A.files[fn.index(pal)])
        out = []
        cer = base + '.NCER'
        if cer in fn or ga['mapping'] != 0:
            cands = [cer] if cer in fn else [c for c in fn if c.endswith('NCER')]
            for ce in cands:
                cells, _ = ncer(A.files[fn.index(ce)]); cj, _ = ncer(B.files[fn.index(ce)]); sh = shift_of(ga['mapping'])
                for ci, c in enumerate(cells):
                    used = {t for o in c for t, _, _ in oam_tiles(o, sh)}
                    if used & mark and max(used) < len(ga['tiles']):
                        ia, _ = render_cell(c, ga['tiles'], P, sh); ib, _ = render_cell(cj[ci] if ci < len(cj) else c, gb['tiles'], P, sh)
                        out.append((f'{ce}#{ci}', ia, ib))
        else:
            for s in [s for s in fn if s.endswith('NSCR')]:
                sa = A.files[fn.index(s)][0x24:]; sb = B.files[fn.index(s)][0x24:]
                used = {struct.unpack_from('<H', sa, k * 2)[0] & 0x3ff for k in range(len(sa) // 2)}
                if used & mark:
                    out.append((s, render_screen(sa, ga['tiles'], P), render_screen(sb, gb['tiles'], P)))
        if not out: print('nothing', n, f); continue
        W = max(p.width + q.width for _, p, q in out) + 20; H = sum(max(p.height, q.height) + 14 for _, p, q in out)
        sh_ = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(sh_); yy = 0
        for lab, p, q in out:
            d.text((0, yy), lab, fill='black'); sh_.paste(p, (0, yy + 12)); sh_.paste(q, (p.width + 10, yy + 12)); yy += max(p.height, q.height) + 14
        sh_.save(f"{OUT}/{n.split('/')[-1][:-7]}__{base}.png")
        print(n, f, len(out), sh_.size)
