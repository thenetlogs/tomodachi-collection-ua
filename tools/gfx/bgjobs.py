"""bgjobs.py in.nds out.nds [prevdir] -- image-level BG text replacement (spec_bg.JOBS)"""
import sys, os, ndspy.rom, ndspy.lz10 as lz, ndspy.narc
from bgtool import *
import struct
from label import Font
from collections import Counter
from PIL import Image
import spec_bg
rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1])
jprom = ndspy.rom.NintendoDSRom.fromFile(os.environ.get('TC_JP', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'work', 'jp.nds')))
prev = sys.argv[3] if len(sys.argv) > 3 else None
fonts = {k: Font(ndspy.narc.NARC(lz.decompress(rom.getFileByName(f'Cmn/Font/FontLD{k}x_LZ.bin'))).files[0]) for k in ('08', '10', '12')}
Font.star = fonts['08']
for arc, items in spec_bg.JOBS.items():
    A = ndspy.narc.NARC(lz.decompress(rom.getFileByName(arc))); fn = A.filenames.files
    B = ndspy.narc.NARC(lz.decompress(jprom.getFileByName(arc)))
    groups = {}
    for (cg, sc), jobs in items.items(): groups.setdefault(cg, []).append((sc, jobs))
    for cg, scs in groups.items():
        te = ncgr(A.files[fn.index(cg)])['tiles']; tj = ncgr(B.files[fn.index(cg)])['tiles']
        imgs = []
        for sc, jobs in scs:
            img = render_idx(A.files[fn.index(sc)][0x24:], te)
            jimg = render_idx(B.files[fn.index(sc)][0x24:], tj)
            for (x0, y0, x1, y1), texts, o in jobs:
                texts = texts if isinstance(texts, list) else [texts]
                border = Counter(img[y][x] for y in (y0, y1) for x in range(x0, x1 + 1)) + Counter(img[y][x] for x in (x0, x1) for y in range(y0, y1 + 1))
                bg = o.get('bg') or border.most_common(1)[0][0]
                inside = Counter(img[y][x] for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if img[y][x] != bg and img[y][x][0])
                col = o.get('color') or (inside.most_common(1)[0][0] if inside else (1, bg[1]))
                if o.get('outline') == 'auto':
                    o = dict(o, outline=inside.most_common(2)[1][0])
                if o.get('jp'):
                    for y in range(y0, y1 + 1):
                        for x in range(x0, x1 + 1): img[y][x] = jimg[y][x]
                elif o.get('album'):
                    P0 = nclr(A.files[fn.index(o['pal'])])
                    cs = [c for c in inside]
                    lum = lambda c: sum(P0[(c[1] * 16 + c[0]) % len(P0)])
                    col = max(cs, key=lambda c: (lum(c) if inside[c] > 30 else -1))
                    o['outline'] = min(cs, key=lambda c: (lum(c) if inside[c] > 30 else 9999))
                    for y in range(y0, y1 + 1):
                        for x in range(x0, x1 + 1): img[y][x] = img[y + (27 if y <= 22 else 13)][x]
                elif not o.get('keep'):
                    for y in range(y0, y1 + 1):
                        for x in range(x0, x1 + 1): img[y][x] = bg
                if o.get('logo'):
                    # титульний екран: стерти японський логотип і вставити готову картинку (assets/), кольори з банку палітри
                    P0 = nclr(A.files[fn.index(o['pal'])]); pbk = o['bank']; src = [r[:] for r in jimg]
                    near = lambda x, y: any(src[j][i][0] == 0 for j in range(max(0, y - 3), y + 4) for i in range(max(0, x - 3), min(256, x + 4)))
                    for y in range(y0, y1 + 1):
                        for x in range(x0, x1 + 1):
                            c, pb = src[y][x]; img[y][x] = src[y][x]
                            if pb == pbk and c not in (0, o['fill']) and not near(x, y): img[y][x] = (o['fill'], pbk)
                            elif pb != pbk and c != o['fill1'] and not near(x, y) and x < x1 - 3 and y < y1 - 11: img[y][x] = (o['fill1'], pb)
                    LI = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), o['logo'])).convert('RGBA'); lx, ly = o['at']
                    for y in range(LI.height):
                        for x in range(LI.width):
                            px = LI.getpixel((x, y))
                            if px[3] > 128: img[ly + y][lx + x] = (min(range(16), key=lambda i: sum((a_ - b_) ** 2 for a_, b_ in zip(P0[pbk * 16 + i][:3], px[:3]))), pbk)
                    print(arc.split('/')[-1], sc, 'logo', o['logo'])
                    continue
                cand = [(t, k) for t in texts for k in ([o['font']] if 'font' in o else ['10', '08'])]
                for t, k in cand:
                    ls = t.split('/'); dr = [fonts[k].draw(l) for l in ls]
                    W = max(d[1] for d in dr); lh = max(d[2] for d in dr) + 1 + o.get('lsp', 0); H = lh * len(ls) - 1
                    if W <= x1 - x0 + 1 + o.get('slack', 0) and H <= y1 - y0 + 2: break
                print(arc.split('/')[-1], sc, repr(t), k, 'W', W, 'box', x1 - x0 + 1, 'bg', bg, 'col', col)
                ty = (y0 + y1 + 1) // 2 - H // 2 + o.get('dy', 0)
                for i, (pts, w, h) in enumerate(dr):
                    tx = (x0 + x1 + 1) // 2 - w // 2 if o.get('align', 'c') == 'c' else (x0 + o.get('dx', 0) if o.get('align') == 'l' else x1 + 1 - w)
                    if o.get('outline'):
                        ring = {(x + a_, y + b_) for x, y in pts for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)} - set(pts)
                        for x, y in ring:
                            X, Y = tx + x, ty + i * lh + y
                            if 0 <= X < 256 and 0 <= Y < len(img): img[Y][X] = o['outline']
                    for x, y in pts:
                        X, Y = tx + x, ty + i * lh + y
                        if 0 <= X < 256 and 0 <= Y < len(img): img[Y][X] = col
            imgs.append((sc, img))
        allimg = [row for sc, img in imgs for row in img]
        tiles, ents = encode(allimg)
        g = ncgr(A.files[fn.index(cg)]); cap = g['dsize'] // 32; assert len(tiles) <= cap, (arc, cg, len(tiles), cap)
        d = bytearray(A.files[fn.index(cg)]); bb = bytearray()
        for t in tiles + [[0] * 64] * (cap - len(tiles)):
            for k in range(0, 64, 2): bb.append(t[k] | (t[k + 1] << 4))
        d[g['data_off']:g['data_off'] + len(bb)] = bb; A.files[fn.index(cg)] = bytes(d)
        off = 0
        for sc, img in imgs:
            n = len(img) // 8 * 32; s_ = bytearray(A.files[fn.index(sc)])
            for i, v in enumerate(ents[off:off + n]): struct.pack_into('<H', s_, 0x24 + i * 2, v)
            A.files[fn.index(sc)] = bytes(s_); off += n
        if prev:
            P = nclr(A.files[fn.index(spec_bg.PAL.get((arc, cg), [f for f in fn if f.endswith('NCLR')][0]))])
            for sc, img in imgs:
                im = Image.new('RGB', (256, len(img))); px = im.load()
                for y in range(len(img)):
                    for x in range(256):
                        c, pb_ = img[y][x]; px[x, y] = P[(pb_ * 16 + c) % len(P)] if c else (40, 40, 40)
                im.save(os.path.join(prev, arc.split('/')[-1][:-7] + '__' + sc[:-5] + '.png'))
    rom.setFileByName(arc, lz.compress(A.save()))
rom.saveToFile(sys.argv[2])
