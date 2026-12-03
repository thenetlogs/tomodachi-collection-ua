"""regions.py ARC NCGR NCER|NSCR cell|- [gap] -> diff clusters (canvas coords)"""
import sys, ndspy.rom, ndspy.lz10 as lz, ndspy.narc
from label import *
arc, cg, src, cell = sys.argv[1:5]; gap = int(sys.argv[5]) if len(sys.argv) > 5 else 5
def get(f): r = ndspy.rom.NintendoDSRom.fromFile(f); return ndspy.narc.NARC(lz.decompress(r.getFileByName(arc)))
A = get('/home/user/tc/work/en.nds'); B = get('/home/user/tc/work/jp.nds'); fn = A.filenames.files
g = ncgr(A.files[fn.index(cg)]); te = g['tiles']; tj = ncgr(B.files[fn.index(cg)])['tiles']
if src.endswith('NCER'):
    cells, _ = ncer(A.files[fn.index(src)]); cv = Canvas(cells[int(cell)], shift_of(g['mapping']))
else:
    cv = Canvas.from_screen(A.files[fn.index(src)][0x24:], 32)
def boxes(pts):
    pts = set(pts); out = []
    while pts:
        st = [pts.pop()]; comp = [st[0]]
        while st:
            x, y = st.pop()
            for p in list(pts):
                if abs(p[0] - x) <= gap and abs(p[1] - y) <= 3:
                    pts.discard(p); st.append(p); comp.append(p)
        out.append((min(p[0] for p in comp), min(p[1] for p in comp), max(p[0] for p in comp), max(p[1] for p in comp)))
    return sorted(out, key=lambda b: (b[1] // 8, b[0]))
en = [p for p in cv.m if cv.get(te, p) and cv.get(te, p) != cv.get(tj, p)]
jp = [p for p in cv.m if cv.get(tj, p) and cv.get(te, p) != cv.get(tj, p)]
print('EN', boxes(en)); print('JP', boxes(jp))
