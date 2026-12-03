import sys,ndspy.rom,ndspy.lz10 as lz,ndspy.narc
from nitro import *
rom=sys.argv[1]; arc=sys.argv[2]; cg=sys.argv[3]; out=sys.argv[4]; pb=int(sys.argv[5]) if len(sys.argv)>5 else 0
def get(romf):
    r=ndspy.rom.NintendoDSRom.fromFile(romf); return ndspy.narc.NARC(lz.decompress(r.getFileByName(arc)))
A=get('../work/en.nds'); B=get('../work/jp.nds')
fn=A.filenames.files
ia=fn.index(cg)
pal=[f for f in fn if f.endswith('.NCLR')]
P=nclr(A.files[fn.index(pal[0])])
ga=ncgr(A.files[ia]); gb=ncgr(B.files[ia])
mark={i for i,(x,y) in enumerate(zip(ga['tiles'],gb['tiles'])) if x!=y}
print('palettes',pal,'tiles',len(ga['tiles']),'changed',len(mark),'b4',ga['b4'],'map',hex(ga['mapping']),ga['tx'],ga['ty'])
ia_=render_tiles(ga['tiles'],P,palbank=pb,b4=ga['b4'],mark=mark); ib_=render_tiles(gb['tiles'],P,palbank=pb,b4=gb['b4'],mark=mark)
im=Image.new('RGB',(ia_.width*2+8,ia_.height),'white'); im.paste(ia_,(0,0)); im.paste(ib_,(ia_.width+8,0))
im=im.resize((im.width*2,im.height*2),Image.NEAREST); im.save(out)
