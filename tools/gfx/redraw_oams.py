import sys,json,re,ndspy.rom,ndspy.lz10 as lz,ndspy.narc
sys.path.insert(0,'/mnt/project-files/tomodachi/tools/gfx')
from nitro import ncer
R=ndspy.rom.NintendoDSRom.fromFile('/mnt/project-files/Tomodachi Collection (Japan) (Rev 1).nds')
txt=open('gfx/tomodachi_gfx_text/README.md').read()
out={}
for m in re.finditer(r'- `([^`]+)`: спрайт',txt):
    b=m.group(1); mm=re.match(r'(.*)__([^_].*?)_cell(\d+)$',b)
    p=mm.group(1).replace('__','/'); f=mm.group(2)+'.NCER'; ci=int(mm.group(3))
    try:
        a=ndspy.narc.NARC(lz.decompress(R.getFileByName(p+'_LZ.bin')))
        cells,_=ncer(a.files[a.filenames.files.index(f)])
        c=cells[ci]; x0=min(o['x'] for o in c); y0=min(o['y'] for o in c)
        out[b]=[[o['x']-x0,o['y']-y0,o['w'],o['h']] for o in c]
    except Exception as e: print('ERR',b,e)
json.dump(out,open('oams.json','w')); print(len(out))
