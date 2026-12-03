import sys
from PIL import Image, ImageDraw
H=25
def glyph(ch):
    ops=[]; R=lambda *a: ops.append(('r',a)); P=lambda *a,fill=1: ops.append(('p',(a,fill))); C=lambda *a: ops.append(('c',a)); X=lambda *a: ops.append(('x',a))
    if ch=='Т': W=15; R(0,0,14,4); R(5,0,9,24)
    elif ch=='О': W=15; R(0,0,14,24); X(5,5,9,19); C(0,0,14,24,2); C(5,5,9,19,1,True)
    elif ch=='М': W=19; R(0,0,4,24); R(14,0,18,24); P((0,0),(5,0),(9.5,11),(14,0),(19,0),(12,18),(7,18))
    elif ch=='Д': W=19; R(3,0,15,4); R(3,0,7,20); R(11,0,15,20); R(0,20,18,24); R(0,24,4,28); R(14,24,18,28); C(3,0,15,20,1)
    elif ch=='А': W=17; P((5,0),(12,0),(17,25),(12,25),(10.6,20),(6.4,20),(5,25),(0,25)); X(8,5,8,7); P((6.9,15),(10.1,15),(9,8),(8,8),fill=0)
    elif ch=='Ч': W=15; R(0,0,4,14); R(10,0,14,24); R(0,11,14,15); C(0,0,4,15,2,False,'bl')
    elif ch=='І': W=5; R(0,0,4,24)
    elif ch=='К': W=16; R(0,0,4,24); P((4,9),(10,0),(16,0),(8.5,12.5),(16,25),(10,25),(4,16))
    elif ch=='Л': W=16; R(4,0,15,4); R(11,0,15,24); R(4,0,8,22); R(0,20,7,24); C(0,20,7,24,1,False,'tl')
    elif ch=='Е': W=13; R(0,0,4,24); R(0,0,12,4); R(0,10,11,14); R(0,20,12,24)
    elif ch=='Ш': W=20; R(0,0,3,24); R(8,0,11,24); R(16,0,19,24); R(0,21,19,24)
    elif ch=='Н': W=15; R(0,0,4,24); R(10,0,14,24); R(0,10,14,14)
    return W,ops
def render(lines, gap=3, lead=31):
    S=Image.new('1',(200,80),0); d=ImageDraw.Draw(S)
    for li,(txt,ox) in enumerate(lines):
        x=ox; y=li*lead
        for ch in txt:
            W,ops=glyph(ch)
            for k,a in ops:
                if k=='r': d.rectangle((x+a[0],y+a[1],x+a[2],y+a[3]),fill=1)
                elif k=='x': d.rectangle((x+a[0],y+a[1],x+a[2],y+a[3]),fill=0)
                elif k=='p':
                    pts,f=a; d.polygon([(x+p[0],y+p[1]) for p in pts],fill=f)
                elif k=='c':
                    x0,y0,x1,y1,r=a[:5]; inner=len(a)>5 and a[5]; which=a[6] if len(a)>6 else 'all'
                    cs={'tl':(x0,y0,1,1),'tr':(x1,y0,-1,1),'bl':(x0,y1,1,-1),'br':(x1,y1,-1,-1)}
                    for nm,(cx,cy,sx,sy) in cs.items():
                        if which!='all' and nm!=which: continue
                        for i in range(r):
                            for j in range(r-i):
                                px,py=cx+sx*i,cy+sy*j
                                if inner: px,py=cx+sx*i,cy+sy*j  # inner counter: fill corner
                                S.putpixel((x+px,y+py),1 if inner else 0)
            x+=W+gap
    return S

BLACK=(0,0,0);CREAM=(255,255,230);EDGE=(255,246,189);DARK=(57,49,8)
def effects(S):
    w,h=S.size; B=lambda x,y: 0<=x<w and 0<=y<h and S.getpixel((x,y))
    out=Image.new('RGBA',(w+4,h+4),(0,0,0,0))
    sh=set()
    for y in range(h):
        for x in range(w):
            if B(x,y):
                for dx,dy in ((1,1),(2,2),(1,2),(2,1)): sh.add((x+dx,y+dy))
    for (x,y) in sh:
        if not B(x,y): out.putpixel((x,y),CREAM+(255,))
    for y in range(h+4):
        for x in range(w+4):
            if B(x,y): out.putpixel((x,y),BLACK+(255,)); continue
            if out.getpixel((x,y))[3]: continue
            if (x-1,y) in sh and not B(x-1,y) or (x,y-1) in sh and not B(x,y-1): out.putpixel((x,y),EDGE+(255,))
    return out
if __name__=='__main__':
    S=render([('ТОМОДАЧІ',0),('КОЛЕКШН',0)])
    bb=S.getbbox(); print('bbox',bb)
    S=S.crop((0,0,bb[2],bb[3]))
    o=effects(S); o.save('logo_a.png'); o.resize((o.width*6,o.height*6),Image.NEAREST).save('logo_a_x6.png')

def with_tm(o, S):
    J=Image.open('../title/jp_title.png').convert('RGB'); Y=(255,230,0)
    # row2 right edge
    bb=S.crop((0,31,S.width,S.height)).getbbox(); rx=bb[2]+3; ty=31+25-7
    big=Image.new('RGBA',(max(o.width,rx+9),o.height),(0,0,0,0)); big.paste(o,(0,0))
    for j in range(7):
        for i in range(8):
            c=J.getpixel((193+i,112+j))
            if c!=Y: big.putpixel((rx+i,ty+j),c+(255,))
    return big
