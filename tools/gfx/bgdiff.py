"""bgdiff.py ARC NCGR -> per NSCR diff clusters (screen px)"""
import sys, ndspy.rom, ndspy.lz10 as lz, ndspy.narc
from bgtool import *
arc, cg = sys.argv[1:3]
a = ndspy.rom.NintendoDSRom.fromFile('../work/en.nds'); b = ndspy.rom.NintendoDSRom.fromFile('../work/jp.nds')
A = ndspy.narc.NARC(lz.decompress(a.getFileByName(arc))); B = ndspy.narc.NARC(lz.decompress(b.getFileByName(arc))); fn = A.filenames.files
te = ncgr(A.files[fn.index(cg)])['tiles']; tj = ncgr(B.files[fn.index(cg)])['tiles']
D = lambda p, q: (p if p[0] else (0, 0)) != (q if q[0] else (0, 0))
for s in [f for f in fn if f.endswith('NSCR')]:
    ie = render_idx(A.files[fn.index(s)][0x24:], te); ij = render_idx(B.files[fn.index(s)][0x24:], tj)
    pts = {(x, y) for y in range(len(ie)) for x in range(256) if D(ie[y][x], ij[y][x])}
    if not pts: continue
    # row bands
    rows = sorted({y for x, y in pts}); bands = []; 
    for y in rows:
        if bands and y - bands[-1][1] <= 2: bands[-1][1] = y
        else: bands.append([y, y])
    out = []
    for y0, y1 in bands:
        xs = sorted({x for x, y in pts if y0 <= y <= y1}); seg = []
        for x in xs:
            if seg and x - seg[-1][1] <= 6: seg[-1][1] = x
            else: seg.append([x, x])
        out += [(sx, y0, ex, y1) for sx, ex in seg]
    print(s, len(pts), out[:12])
