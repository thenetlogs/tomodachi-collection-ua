"""Add/replace glyphs in a Tomodachi Collection NFTR font (1bpp)."""
import struct, importlib.util

UK = 'АБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯабвгґдеєжзиіїйклмнопрстуфхцчшщьюя'

def load_art(path):
    spec = importlib.util.spec_from_file_location('g', path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.COPY, m.ART, getattr(m, 'WADJ', {})

def blocks(d):
    off = struct.unpack_from('<H', d, 0xC)[0]; out = []
    while off < len(d):
        m = d[off:off+4]; sz = struct.unpack_from('<I', d, off+4)[0]
        if not sz: break
        out.append((m, off, d[off:off+sz])); off += sz
    return out

def art_to_bits(start, art, cw, ch):
    rows = [r for r in art.strip('\n').split('\n')]
    grid = [[0]*cw for _ in range(ch)]
    w = max(len(r) for r in rows)
    assert w <= cw, (w, cw)
    for i, r in enumerate(rows):
        assert start+i < ch
        for x, c in enumerate(r):
            if c == '#': grid[start+i][x] = 1
    return grid, w

def grid_to_bytes(grid, cw, ch, nbytes):
    bits = ''.join(str(grid[y][x]) for y in range(ch) for x in range(cw))
    bits += '0' * (nbytes*8 - len(bits))
    return bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))

def bytes_to_grid(b, cw, ch):
    bits = ''.join(f'{x:08b}' for x in b)
    return [[int(bits[y*cw+x]) for x in range(cw)] for y in range(ch)]

def patch(d, artpath, chars=UK):
    import nftr
    COPY, ART, WADJ = load_art(artpath)
    cmap, glyphs, widths, info = nftr.full(d)
    c = info['cglp']; cw, ch, nb = c['cellw'], c['cellh'], c['bytes']
    glyphs = list(glyphs); widths = [widths[i] for i in range(len(glyphs))]
    newmap = {}
    chars = chars + ''.join(k for k in ART if k not in chars)
    for chr_ in chars:
        if chr_ in COPY:
            src = cmap[ord(COPY[chr_])]
            g, wt = glyphs[src], widths[src]
        else:
            start, art = ART[chr_]
            grid, w = art_to_bits(start, art, cw, ch)
            g = grid_to_bytes(grid, cw, ch, nb); wt = (1, w, w+1)
        if chr_ in WADJ:  # (extra left bearing, extra advance)
            dl, da = WADJ[chr_]; wt = (wt[0]+dl, wt[1], wt[2]+da)
        cp = ord(chr_)
        if cp in cmap:
            glyphs[cmap[cp]] = g; widths[cmap[cp]] = wt
        else:
            newmap[cp] = len(glyphs); glyphs.append(g); widths.append(wt)
    # rebuild
    bl = blocks(d)
    hdr = bytearray(d[:struct.unpack_from('<H', d, 0xC)[0]])
    finf = bytearray([b for b in bl if b[0] == b'FNIF'][0][2])
    plgc_old = [b for b in bl if b[0] == b'PLGC'][0][2]
    hdwc_old = [b for b in bl if b[0] == b'HDWC'][0][2]
    pamcs = [b[2] for b in bl if b[0] == b'PAMC']
    pad = lambda x: x + b'\x00' * ((-len(x)) % 4)
    plgc_body = plgc_old[8:16] + b''.join(glyphs)
    plgc = pad(b'PLGC' + struct.pack('<I', 0) + plgc_body); plgc = plgc[:4] + struct.pack('<I', len(plgc)) + plgc[8:]
    hdwc_body = struct.pack('<HHI', 0, len(glyphs)-1, struct.unpack_from('<I', hdwc_old, 12)[0]) + b''.join(bytes(w) for w in widths)
    hdwc = pad(b'HDWC' + b'\0\0\0\0' + hdwc_body); hdwc = hdwc[:4] + struct.pack('<I', len(hdwc)) + hdwc[8:]
    # codes that fall inside a type-1 (table) block must be written there: the lookup
    # takes the first block whose range covers the code.
    for i, p in enumerate(pamcs):
        first, last, typ = struct.unpack_from('<HHH', p, 8)
        if typ != 1: continue
        p = bytearray(p)
        for cp in [c for c in newmap if first <= c <= last]:
            struct.pack_into('<H', p, 20 + 2*(cp-first), newmap.pop(cp))
        pamcs[i] = bytes(p)
    if newmap:
        # merge into the existing type-2 (scan) block: the game's lookup stops at the first
        # block whose range covers the code, so a separate trailing block is never reached.
        # Entries are kept sorted (binary search).
        idx = [i for i, p in enumerate(pamcs) if struct.unpack_from('<H', p, 12)[0] == 2]
        assert idx, 'no type-2 PAMC'
        i2 = idx[-1]; p = pamcs[i2]
        n = struct.unpack_from('<H', p, 20)[0]
        items = dict(struct.unpack_from('<HH', p, 22 + 4*k) for k in range(n))
        items.update(newmap); items = sorted(items.items())
        first, last = struct.unpack_from('<HH', p, 8)
        body = struct.pack('<HHHHI', first, last, 2, 0, 0) + struct.pack('<H', len(items)) + b''.join(struct.pack('<HH', a, b) for a, b in items)
        p = pad(b'PAMC' + b'\0\0\0\0' + body); p = p[:4] + struct.pack('<I', len(p)) + p[8:]
        pamcs[i2] = p
    off_plgc = len(hdr) + len(finf); off_hdwc = off_plgc + len(plgc); off_pamc = off_hdwc + len(hdwc)
    struct.pack_into('<III', finf, 8+8, off_plgc+8, off_hdwc+8, off_pamc+8)
    out_p = []; o = off_pamc
    for i, p in enumerate(pamcs):
        p = bytearray(p); nxt = (o + len(p) + 8) if i < len(pamcs)-1 else 0
        struct.pack_into('<I', p, 16, nxt); out_p.append(bytes(p)); o += len(p)
    out = bytearray(hdr + finf + plgc + hdwc + b''.join(out_p))
    struct.pack_into('<I', out, 8, len(out))
    return bytes(out)
