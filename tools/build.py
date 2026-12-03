"""Inject translated BMG texts and Ukrainian fonts into the English ROM.
usage: build.py en.nds translations.json out.nds [glyph_dir]
translations.json: {"Msg_TmdCommonMsgJP_LZ.bin": {"2": "Так", ...}, ...}
glyph_dir: folder with glyphs08.py/glyphs10.py/glyphs12.py -> fonts get Ukrainian Cyrillic
"""
import sys, json, ndspy.rom, ndspy.narc, ndspy.lz10
sys.path.insert(0, __file__.rsplit('/',1)[0])
import bmg
src, tr, out = sys.argv[1:4]
gdir = sys.argv[4] if len(sys.argv) > 4 else None
rom = ndspy.rom.NintendoDSRom.fromFile(src)
T = json.load(open(tr))
for key, repl in T.items():
    path = key.replace('Msg_', 'Msg/', 1)
    fid = rom.filenames.idOf(path)
    narc = ndspy.narc.NARC(ndspy.lz10.decompress(rom.files[fid]))
    d = bytes(narc.files[0])
    texts = [e['text'] for e in bmg.parse(d)['entries']]
    for k, v in repl.items(): texts[int(k)] = v
    narc.files[0] = bmg.rebuild(d, texts)
    rom.files[fid] = ndspy.lz10.compress(narc.save())
    print(path, len(repl), 'strings')
if gdir:
    import fontpatch
    for s in ['08', '10', '12']:
        fid = rom.filenames.idOf(f'Cmn/Font/FontLD{s}x_LZ.bin')
        narc = ndspy.narc.NARC(ndspy.lz10.decompress(rom.files[fid]))
        narc.files[0] = fontpatch.patch(bytes(narc.files[0]), f'{gdir}/glyphs{s}.py')
        rom.files[fid] = ndspy.lz10.compress(narc.save())
        print('font', s, 'patched')
rom.saveToFile(out)
