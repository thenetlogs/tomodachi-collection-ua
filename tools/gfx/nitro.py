import struct
from PIL import Image
def sect(d,magic):
    i=d.find(magic); return i
def nclr(d):
    i=sect(d,b'TTLP'); bpp,=struct.unpack_from('<I',d,i+8); size,=struct.unpack_from('<I',d,i+0x10); off,=struct.unpack_from('<I',d,i+0x14)
    p=i+8+off; cols=[]
    for k in range(size//2):
        c,=struct.unpack_from('<H',d,p+2*k); cols.append(((c&31)*255//31,((c>>5)&31)*255//31,((c>>10)&31)*255//31))
    return cols
def ncgr(d):
    i=sect(d,b'RAHC'); ty,tx,bpp,mapping,tiled,dsize,doff=struct.unpack_from('<HHIIIII',d,i+8)
    p=i+8+doff  # doff relative to section+8? typically 0x18 -> data at section+0x20
    data=d[p:p+dsize]
    b4 = (bpp==3)
    tsz=32 if b4 else 64
    tiles=[]
    for t in range(dsize//tsz):
        raw=data[t*tsz:(t+1)*tsz]
        if b4: px=[v for byte in raw for v in (byte&15,byte>>4)]
        else: px=list(raw)
        tiles.append(px)
    return dict(tiles=tiles,b4=b4,tx=tx,ty=ty,data_off=p,dsize=dsize,mapping=mapping)
def render_tiles(tiles,pal,cols=32,palbank=0,b4=True,mark=None):
    n=len(tiles); rows=(n+cols-1)//cols
    im=Image.new('RGB',(cols*8,rows*8),(255,0,255))
    px=im.load()
    for t,tile in enumerate(tiles):
        ox,oy=(t%cols)*8,(t//cols)*8
        for k,v in enumerate(tile):
            c = pal[(palbank*16+v)%len(pal)] if b4 else pal[v%len(pal)]
            if v==0: c=(40,40,40) if not(mark and t in mark) else (90,0,0)
            px[ox+k%8,oy+k//8]=c
    return im

SHAPES={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
def ncer(d):
    i=sect(d,b'KBEC'); n,ext,coff,mapping=struct.unpack_from('<HHII',d,i+8)
    base=i+8+coff; esz=16 if ext&1 else 8
    oambase=base+n*esz
    cells=[]
    for c in range(n):
        noam,attr,ooff=struct.unpack_from('<HHI',d,base+c*esz)
        oams=[]
        for k in range(noam):
            a0,a1,a2=struct.unpack_from('<HHH',d,oambase+ooff+k*6)
            y=a0&0xff; y=y-256 if y>=128 else y
            x=a1&0x1ff; x=x-512 if x>=256 else x
            shape=a0>>14; size=a1>>14
            w,h=SHAPES[(shape,size)]
            oams.append(dict(x=x,y=y,w=w,h=h,tile=a2&0x3ff,pal=a2>>12,hf=(a1>>12)&1,vf=(a1>>13)&1,b8=(a0>>13)&1,off=oambase+ooff+k*6))
        cells.append(oams)
    return cells,mapping
def shift_of(mapping):
    return {0x10:0,0x100010:1,0x200010:2,0x300010:3}.get(mapping,0)
def oam_tiles(o,shift):
    """list of (tileindex, dx, dy) for a 4bpp OAM, 1D mapping"""
    t0=o['tile']<<shift; res=[]
    tw,th=o['w']//8,o['h']//8
    for ty in range(th):
        for tx in range(tw):
            res.append((t0+ty*tw+tx,tx*8,ty*8))
    return res
def render_cell(oams,tiles,pal,shift,mark=None):
    if not oams: return Image.new('RGB',(8,8)),[]
    x0=min(o['x'] for o in oams); y0=min(o['y'] for o in oams)
    x1=max(o['x']+o['w'] for o in oams); y1=max(o['y']+o['h'] for o in oams)
    im=Image.new('RGB',(x1-x0,y1-y0),(40,40,40)); px=im.load(); used=[]
    for o in reversed(oams):
        for t,dx,dy in oam_tiles(o,shift):
            used.append(t)
            if t>=len(tiles): continue
            for k,v in enumerate(tiles[t]):
                if v==0: continue
                xx=dx+k%8; yy=dy+k//8
                if o['hf']: xx=o['w']-1-xx
                if o['vf']: yy=o['h']-1-yy
                px[o['x']-x0+xx,o['y']-y0+yy]=pal[(o['pal']*16+v)%len(pal)]
    return im,used
