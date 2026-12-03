"""Patch soft keyboard: replace kana (Hira/Kata) char tables in arm9 with Ukrainian.
usage: kbd.py in.nds out.nds"""
import sys, os, ndspy.rom, ndspy.codeCompression as cc
rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1])
d = bytearray(cc.decompress(rom.arm9))
HIRA = '﻿あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよ！？らりるれろわをん、。ー'
KATA = '﻿アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨ！？ラリルレロワヲン、。ー'
# 10 columns x 5 rows, stored column-major, then the extra key (top right).
# Rows follow the Ukrainian ЙЦУКЕН layout as far as a 10-wide grid allows.
ROWS = ['йцукенгшщз',
        'фівапролдж',
        'ячсмитьбюх',
        "їєґ'-.,!?~",
        ':;()&♪☆★…%']
assert all(len(r) == 10 for r in ROWS)
low = ''.join(ROWS[r][c] for c in range(10) for r in range(5)) + '—'
assert len(low) == 51, len(low)
up = low.upper()
assert len(up) == 51
for old, new in ((HIRA, '﻿' + low), (KATA, '﻿' + up)):
    ob, nb = old.encode('utf-16le'), new.encode('utf-16le')
    assert len(ob) == len(nb)
    i = d.find(ob); assert i >= 0, old[:5]
    d[i:i + len(ob)] = nb
# store arm9 uncompressed: zero the 'compressed static end' in module params
import struct
m = d.find(bytes.fromhex('2106c0dede c00621'.replace(' ','')))
struct.pack_into('<I', d, m - 0x1c + 0x14, 0)
# shop quantity label hardcoded in arm9 by the EN patch: 'Has' (3 chars max)
_h = d.find('Has\0'.encode('utf-16le'))
if _h >= 0: d[_h:_h + 8] = 'Є\0\0\0'.encode('utf-16le')
rom.arm9 = bytes(d)
# ov93: drop hardcoded 'Island' suffix after the island name field (UA texts say 'острів X')
ovs = rom.loadArm9Overlays()
o = bytearray(ovs[93].data)
i = o.find('Island'.encode('utf-16le')); assert i >= 0
o[i:i + 12] = bytes(12)
rom.files[ovs[93].fileID] = bytes(o)
# ov79: ranking score suffix 'pt' (UTF-16, 8-byte slot) -> 'оч'
o = bytearray(ovs[79].data)
i = o.find('pt\0\0'.encode('utf-16le')); assert i >= 0 and o.count('pt\0'.encode('utf-16le')) == 1
o[i:i + 8] = 'оч\0\0'.encode('utf-16le')
rom.files[ovs[79].fileID] = bytes(o)
# kana index tabs (a/ka/sa...) in Mii lists: Cyrillic names all go to 'Other', so the
# 10 tabs stay as empty buttons. Their text is a separate 16x16 OAM (first OAM of cells 3..22):
# zero its tiles so only the button underneath shows.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gfx'))
from nitro import ncer, ncgr, shift_of, oam_tiles
import ndspy.narc, ndspy.lz10 as lz
for a in ('List_MiiList', 'List_RightJobList', 'List_TushinList', 'List_WriteSongList'):
    n = f'Scn/List/{a}_LZ.bin'; A = ndspy.narc.NARC(lz.decompress(rom.getFileByName(n))); fn = A.filenames.files
    gi = fn.index('Obj_list.NCGR'); g = ncgr(A.files[gi]); sh = shift_of(g['mapping'])
    cells, _ = ncer(A.files[fn.index('Obj_Mii_list.NCER')])
    txt, other = set(), set()
    for ci, c in enumerate(cells):
        for j, o in enumerate(c or []):
            (txt if 3 <= ci <= 22 and j == 0 else other).update(t for t, _, _ in oam_tiles(o, sh))
    assert not txt & other and g['b4']
    d = bytearray(A.files[gi])
    for t in txt: d[g['data_off'] + t * 32:g['data_off'] + t * 32 + 32] = bytes(32)
    A.files[gi] = bytes(d); rom.setFileByName(n, lz.compress(A.save()))
rom.saveToFile(sys.argv[2])
