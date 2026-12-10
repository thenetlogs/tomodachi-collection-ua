"""BG (NSCR+NCGR 4bpp) image-level editing."""
import struct
from nitro import *
def screen_entries(scr):
    return [struct.unpack_from('<H', scr, i * 2)[0] for i in range(len(scr) // 2)]
def render_idx(scr, tiles, w=32):
    E = screen_entries(scr); h = len(E) // w
    img = [[(0, 0)] * (w * 8) for _ in range(h * 8)]
    for i, v in enumerate(E):
        t, hf, vf, pb = v & 0x3ff, (v >> 10) & 1, (v >> 11) & 1, v >> 12
        tl = tiles[t] if t < len(tiles) else [0] * 64
        for k, c in enumerate(tl):
            xx, yy = k % 8, k // 8
            if hf: xx = 7 - xx
            if vf: yy = 7 - yy
            img[(i // w) * 8 + yy][(i % w) * 8 + xx] = (c, pb)
    return img
def encode(img, w=32):
    """img rows of (idx,bank) -> tiles list, screen entries"""
    h = len(img) // 8; tiles = []; index = {}; ents = []
    for ty in range(h):
        for tx in range(w):
            cell = [img[ty * 8 + k // 8][tx * 8 + k % 8] for k in range(64)]
            banks = [b for c, b in cell if c]
            pb = max(set(banks), key=banks.count) if banks else 0
            px = tuple(c for c, b in cell)
            found = None
            for hf in (0, 1):
                for vf in (0, 1):
                    v = tuple(px[(7 - k // 8 if vf else k // 8) * 8 + (7 - k % 8 if hf else k % 8)] for k in range(64))
                    if v in index: found = (index[v], hf, vf); break
                if found: break
            if not found:
                index[px] = len(tiles); tiles.append(list(px)); found = (len(tiles) - 1, 0, 0)
            t, hf, vf = found
            ents.append(t | (hf << 10) | (vf << 11) | (pb << 12))
    return tiles, ents
def write_bg(ncgr_bytes, nscr_bytes, tiles, ents):
    g = ncgr(ncgr_bytes); cap = g['dsize'] // 32
    assert len(tiles) <= cap, (len(tiles), cap)
    tiles = tiles + [[0] * 64] * (cap - len(tiles))
    d = bytearray(ncgr_bytes)
    b = bytearray()
    for t in tiles:
        for k in range(0, 64, 2): b.append(t[k] | (t[k + 1] << 4))
    d[g['data_off']:g['data_off'] + len(b)] = b
    s = bytearray(nscr_bytes)
    for i, v in enumerate(ents): struct.pack_into('<H', s, 0x24 + i * 2, v)
    return bytes(d), bytes(s)

def encode_keep(img, base, reserved, cap, w=32):
    tiles = [list(base[t]) if t in reserved else [0] * 64 for t in range(max(reserved, default=-1) + 1)]
    index = {}
    for t in sorted(reserved): index.setdefault(tuple(base[t]), t)
    free = (t for t in range(cap) if t not in reserved)
    ents = []
    for ty in range(len(img) // 8):
        for tx in range(w):
            cell = [img[ty * 8 + k // 8][tx * 8 + k % 8] for k in range(64)]
            banks = [b for c, b in cell if c]
            pb = max(set(banks), key=banks.count) if banks else 0
            px = tuple(c for c, b in cell); found = None
            for hf in (0, 1):
                for vf in (0, 1):
                    v = tuple(px[(7 - k // 8 if vf else k // 8) * 8 + (7 - k % 8 if hf else k % 8)] for k in range(64))
                    if v in index: found = (index[v], hf, vf); break
                if found: break
            if not found:
                t = next(free)
                while len(tiles) <= t: tiles.append([0] * 64)
                tiles[t] = list(px); index[px] = t; found = (t, 0, 0)
            t, hf, vf = found
            ents.append(t | (hf << 10) | (vf << 11) | (pb << 12))
    return tiles, ents
