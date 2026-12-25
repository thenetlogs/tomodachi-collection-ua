"""jobsplit.py in.nds out.nds -- описи тесту професій (TmdJobMsg #264–1223) окремим файлом.
TmdJobMsg тримають у пам'яті й новини (ov87/88) та мініігра (ov7): з українськими описами він 133 КБ (JP 79) і купа
закінчується (data abort на вході в новини). Тож повний файл бере лише тест (ov70/71), решта — малий, без описів.
Місце повного файлу — SceneTestNg75 (залишок розробки: жоден код його не відкриває), перейменований у JobD."""
import re, sys, ndspy.rom, ndspy.narc, ndspy.code, ndspy.lz10 as lz
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import bmg
OLD, NEW, SLOT = 'Msg/TmdJobMsgJP_LZ.bin', 'Scn/Scene/JobD_LZ.bin', 'SceneTestNg75_LZ.bin'
rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1]); ov = rom.loadArm9Overlays()
code = ndspy.codeCompression.decompress(rom.arm9) + b''.join(bytes(o.data) for o in ov.values())
assert b'TestNg75' not in code and not re.search(rb'SceneTestNg%', code), 'слот усе-таки використовується'
full = rom.getFileByName(OLD); n = ndspy.narc.NARC(lz.decompress(full)); d = bytes(n.files[0]); T = [e['text'] for e in bmg.parse(d)['entries']]
n.files[0] = bmg.rebuild(d, [' ' if 264 <= i <= 1223 else t for i, t in enumerate(T)]); rom.setFileByName(OLD, lz.compress(n.save()))
f = rom.filenames.subfolder('Scn/Scene').files if hasattr(rom.filenames, 'subfolder') else rom.filenames['Scn']['Scene'].files
i = f.index(SLOT); f[i] = NEW.rsplit('/', 1)[1]; rom.setFileByName(NEW, full)
a, b = OLD.encode(), NEW.encode().ljust(len(OLD), b'\0'); assert len(a) == len(b)
for k in (70, 71):
    o = ov[k]; x = bytes(rom.files[o.fileID]); assert not o.compressed and x.count(a) == 1, (k, x.count(a)); rom.files[o.fileID] = x.replace(a, b)
rom.saveToFile(sys.argv[2]); print('описи професій окремо: повний', len(d), 'малий', len(n.files[0]))
