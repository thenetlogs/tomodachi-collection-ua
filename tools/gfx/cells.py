"""cells.py ARC NCGR NCER NCLR out.png  -> sheet of cells containing changed tiles (EN vs JP)"""
import sys,ndspy.rom,ndspy.lz10 as lz,ndspy.narc
from nitro import *
from PIL import ImageDraw
arc,cg,ce,cl,out=sys.argv[1:6]
def get(f): r=ndspy.rom.NintendoDSRom.fromFile(f); return ndspy.narc.NARC(lz.decompress(r.getFileByName(arc)))
A=get('../work/en.nds');B=get('../work/jp.nds'); fn=A.filenames.files
P=nclr(A.files[fn.index(cl)]); ga=ncgr(A.files[fn.index(cg)]); gb=ncgr(B.files[fn.index(cg)])
mark={i for i,(x,y) in enumerate(zip(ga['tiles'],gb['tiles'])) if x!=y}
cells,m=ncer(A.files[fn.index(ce)]); sh=shift_of(ga['mapping'])
ims=[]
for ci,c in enumerate(cells):
    im,used=render_cell(c,ga['tiles'],P,sh)
    if mark & set(used):
        imj,_=render_cell(ncer(B.files[fn.index(ce)])[0][ci],gb['tiles'],P,sh)
        ims.append((ci,im,imj))
W=max(max(a.width,b.width) for _,a,b in ims)*2+40
H=sum(max(a.height,b.height)+4 for _,a,b in ims)
sheet=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(sheet); y=0
for ci,a,b in ims:
    d.text((0,y),str(ci),fill='black'); sheet.paste(a,(24,y)); sheet.paste(b,(24+a.width+10,y)); y+=max(a.height,b.height)+4
sheet=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST); sheet.save(out)
print(len(cells),'cells',len(ims),'changed', 'shift',sh)
