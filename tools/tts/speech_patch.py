"""speech_patch.py in.nds speech.json out.nds  - write Ukrainian speech lines (katakana) into BMG files."""
import sys, json, ndspy.rom, ndspy.narc, ndspy.lz10
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import bmg
rom = ndspy.rom.NintendoDSRom.fromFile(sys.argv[1]); S = json.load(open(sys.argv[2]))
for key, repl in S.items():
    fid = rom.filenames.idOf(key.replace('Msg_', 'Msg/', 1))
    narc = ndspy.narc.NARC(ndspy.lz10.decompress(rom.files[fid])); d = bytes(narc.files[0])
    texts = [e['text'] for e in bmg.parse(d)['entries']]
    for k, v in repl.items(): texts[int(k)] = v
    narc.files[0] = bmg.rebuild(d, texts); rom.files[fid] = ndspy.lz10.compress(narc.save())
    print(key, len(repl))
rom.saveToFile(sys.argv[3])
