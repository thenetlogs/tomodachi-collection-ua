"""relayout.py orig.nds built.nds out.nds
Перекладає зібраний ROM у розкладку оригіналу: незмінені файли на своїх зміщеннях,
змінені, що влазять, на своєму місці (залишок слота 0xFF), більші в кінець.
Розмір = розмір оригіналу. Потрібно, щоб позиційний diff (і «наївні» BPS/IPS) був малим."""
import sys, struct
def crc16(b, crc=0xFFFF):
    for x in b:
        crc ^= x
        for _ in range(8): crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc
def layout(d):
    U = lambda o: struct.unpack_from('<I', d, o)[0]
    it = {}
    a9o, a9s = U(0x20), U(0x2C)
    if d[a9o + a9s:a9o + a9s + 4] == b'\x21\x06\xc0\xde': a9s += 12   # nitro footer
    it['arm9'] = (a9o, a9s)
    for k, (o, s) in {'arm7': (0x30, 0x3C), 'fnt': (0x40, 0x44), 'fat': (0x48, 0x4C), 'ovt9': (0x50, 0x54), 'ovt7': (0x58, 0x5C)}.items():
        it[k] = (U(o), U(s))
    bo = U(0x68)
    if bo: it['banner'] = (bo, 0x840 if struct.unpack_from('<H', d, bo)[0] == 1 else 0xA00 if struct.unpack_from('<H', d, bo)[0] == 2 else 0x1240)
    fo, fs = it['fat']
    for i in range(fs // 8):
        s, e = struct.unpack_from('<II', d, fo + i * 8); it[i] = (s, e - s)
    return it
def main(op, bp, outp):
    O = open(op, 'rb').read(); B = open(bp, 'rb').read()
    lo, lb = layout(O), layout(B)
    assert set(lo) == set(lb)
    out = bytearray(O)
    used = struct.unpack_from('<I', O, 0x80)[0]
    cur = (used + 0x1FF) & ~0x1FF
    new = {}
    a9 = B[lb['arm9'][0]:lb['arm9'][0] + lb['arm9'][1]]
    A0 = lo['arm9'][0]; A1 = A0 + len(a9)
    out[A0:A1] = a9; new['arm9'] = (A0, len(a9))
    def hit(o, s): return s and o < A1 and o + s > A0 and (o, s) != lo['arm9']
    moved = 0
    for k in sorted(lo, key=lambda k: lo[k][0]):
        if k in ('arm9', 'fat'): continue
        oo, os_ = lo[k]; data = B[lb[k][0]:lb[k][0] + lb[k][1]]
        if len(data) == 0: new[k] = (oo, 0); continue
        if not hit(oo, os_) and len(data) <= os_:
            out[oo:oo + os_] = data + b'\xff' * (os_ - len(data)); new[k] = (oo, len(data))
        else:
            out[cur:cur + len(data)] = data; new[k] = (cur, len(data)); cur = (cur + len(data) + 0x1FF) & ~0x1FF; moved += 1
    # FAT (той самий розмір)
    fo, fs = lo['fat']; assert not hit(fo, fs)
    fat = b''.join(struct.pack('<II', new[i][0], new[i][0] + new[i][1]) for i in range(fs // 8))
    out[fo:fo + fs] = fat; new['fat'] = (fo, fs)
    end = max(o + s for o, s in new.values())
    assert end <= len(O), hex(end)
    # заголовок: беремо зі зібраного ROM і ставимо нові зміщення
    h = bytearray(B[:0x200])
    P = lambda o, v: struct.pack_into('<I', h, o, v)
    P(0x20, new['arm9'][0]); P(0x30, new['arm7'][0]); P(0x40, new['fnt'][0]); P(0x48, fo)
    P(0x50, new['ovt9'][0] if new['ovt9'][1] else 0); P(0x58, new['ovt7'][0] if new['ovt7'][1] else 0)
    if 'banner' in new: P(0x68, new['banner'][0])
    P(0x80, end)
    h[0x14] = O[0x14]
    out[:0x200] = h
    struct.pack_into('<H', out, 0x15E, crc16(out[:0x15E]))
    open(outp, 'wb').write(out)
    print(f'перенесено в кінець: {moved}, кінець даних {hex(end)}')
if __name__ == '__main__': main(*sys.argv[1:4])
