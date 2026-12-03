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
    assert crc16(O[:0x15E]) == struct.unpack_from('<H', O, 0x15E)[0], 'CRC заголовка оригіналу'
    out = bytearray(O)
    used = struct.unpack_from('<I', O, 0x80)[0]
    al = lambda x: (x + 0x1FF) & ~0x1FF
    starts = sorted(o for o, s in lo.values() if s)
    new = {}; inplace = moved = 0; cur = al(used)
    def room(k):
        """місце під елемент: до кінця його 0x200-вирівнювання, якщо там лише 0xFF; для ARM9 — до наступного елемента"""
        o, s = lo[k]
        if k == 'arm9':
            nxt = min(x for x in starts if x > o); return nxt - o
        e = o + s; pe = al(e)
        return pe - o if all(x == 0xFF for x in O[e:pe]) else s
    for k in sorted(lo, key=lambda k: lo[k][0]):
        if k == 'fat': continue
        oo, os_ = lo[k]; data = B[lb[k][0]:lb[k][0] + lb[k][1]]
        if data == O[oo:oo + os_]: new[k] = (oo, os_); continue
        if len(data) <= room(k):
            out[oo:oo + len(data)] = data; new[k] = (oo, len(data)); inplace += 1   # залишок слота не чіпаємо
        else:
            out[cur:cur + len(data)] = data; new[k] = (cur, len(data)); cur = al(cur + len(data)); moved += 1
    fo, fs = lo['fat']
    out[fo:fo + fs] = b''.join(struct.pack('<II', new[i][0], new[i][0] + new[i][1]) for i in range(fs // 8))
    new['fat'] = (fo, fs)
    end = max(max(o + s for o, s in new.values()), used)
    assert end <= len(O), hex(end)
    # заголовок: оригінальний, міняємо лише те, що змінилося у зібраному ROM, і зміщення
    h = bytearray(O[:0x200])
    h[0x20:0x60] = B[0x20:0x60]          # ARM9/ARM7/FNT/FAT/OVT (розміри, адреси)
    P = lambda o, v: struct.pack_into('<I', h, o, v)
    a9s = struct.unpack_from('<I', B, 0x2C)[0]
    P(0x20, new['arm9'][0]); P(0x2C, a9s); P(0x30, new['arm7'][0]); P(0x40, new['fnt'][0]); P(0x48, fo)
    P(0x50, new['ovt9'][0] if new['ovt9'][1] else 0); P(0x58, new['ovt7'][0] if new['ovt7'][1] else 0)
    if 'banner' in new: P(0x68, new['banner'][0])
    P(0x80, end)
    out[:0x200] = h
    struct.pack_into('<H', out, 0x15E, crc16(out[:0x15E]))
    open(outp, 'wb').write(out)
    print(f'на місці: {inplace}, у хвіст: {moved}, ARM9 @ {hex(new["arm9"][0])}, кінець даних {hex(end)}')

if __name__ == '__main__': main(*sys.argv[1:4])
