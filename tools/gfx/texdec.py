import struct
from PIL import Image
def _c(ct):
    return (ct.r * 255 // 31, ct.g * 255 // 31, ct.b * 255 // 31)
def decode(t, pal):
    w, h, f = t.width, t.height, int(t.format); d = t.data1
    cols = [_c(c) for c in (pal.colors if pal else [])] or [(i * 8 % 256,) * 3 for i in range(256)]
    P = lambda i: cols[i % len(cols)]
    im = Image.new('RGBA', (w, h)); px = im.load(); tr0 = t.isColor0Transparent
    if f in (2, 3, 4):
        bpp = {2: 2, 3: 4, 4: 8}[f]; per = 8 // bpp; m = (1 << bpp) - 1
        for i in range(w * h):
            v = (d[i // per] >> ((i % per) * bpp)) & m
            px[i % w, i // w] = (0, 0, 0, 0) if (tr0 and v == 0) else P(v) + (255,)
    elif f in (1, 6):
        for i in range(w * h):
            b = d[i]
            if f == 1: idx, a = b & 31, (b >> 5) * 255 // 7
            else: idx, a = b & 7, (b >> 3) * 255 // 31
            px[i % w, i // w] = P(idx) + (a,)
    elif f == 7:
        for i in range(w * h):
            v, = struct.unpack_from('<H', d, i * 2)
            px[i % w, i // w] = ((v & 31) * 255 // 31, ((v >> 5) & 31) * 255 // 31, ((v >> 10) & 31) * 255 // 31, 255 if v >> 15 else 0)
    elif f == 5:
        d2 = t.data2; bw = w // 4
        for b in range(len(d) // 4):
            word, = struct.unpack_from('<I', d, b * 4); pe, = struct.unpack_from('<H', d2, b * 2)
            off = (pe & 0x3fff) * 2; mode = pe >> 14
            c = [P(off + k) for k in range(4)]
            mix = lambda a, bb, x, y: tuple((a[k] * x + bb[k] * y) // (x + y) for k in range(3))
            if mode == 0: L = [c[0], c[1], c[2], None]
            elif mode == 1: L = [c[0], c[1], mix(c[0], c[1], 1, 1), None]
            elif mode == 2: L = c
            else: L = [c[0], c[1], mix(c[0], c[1], 5, 3), mix(c[0], c[1], 3, 5)]
            bx, by = (b % bw) * 4, (b // bw) * 4
            for k in range(16):
                v = (word >> (k * 2)) & 3; col = L[v]
                if by + k // 4 < h: px[bx + k % 4, by + k // 4] = (0, 0, 0, 0) if col is None else col + (255,)
    return im
