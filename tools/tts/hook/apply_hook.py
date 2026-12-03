"""apply_hook.py in.nds out.nds  - Cyrillic -> katakana reading for names/songs (hook at 0x20372d0, code in ITCM)."""
import sys, struct, ndspy.rom, ndspy.code
HERE = __file__.rsplit('/', 1)[0]
blob = open(f'{HERE}/hook.bin', 'rb').read()
rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1])
m = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress, rom.arm9CodeSettingsPointerAddress)
itcm = [s for s in m.sections if s.ramAddress == 0x01FF8000][0]
assert len(itcm.data) == 0x320, hex(len(itcm.data))
itcm.data = bytearray(itcm.data) + blob
itcm.data += bytes((-len(itcm.data)) % 4)
main = [s for s in m.sections if s.ramAddress == 0x02000000][0]
o = 0x20372d0 - 0x02000000
assert bytes(main.data[o:o+4]) == bytes.fromhex('f84f2de9'), main.data[o:o+8].hex()   # push {r3-r11,lr}
main.data = bytearray(main.data)
main.data[o:o+8] = struct.pack('<II', 0xE51FF004, 0x01FF8320)                          # ldr pc,[pc,#-4]; .word entry
rom.arm9 = m.save(compress=False)
rom.saveToFile(sys.argv[2]); print('ok', len(blob))
