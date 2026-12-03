import struct
def parse(d):
    # returns dict codepoint->glyph index, plus header info
    assert d[:4]==b'RTFN'
    hsize=struct.unpack_from('<H',d,0xC)[0]
    off=hsize
    cmap={}; info={}
    while off < len(d):
        magic=d[off:off+4]; size=struct.unpack_from('<I',d,off+4)[0]
        if size==0: break
        if magic==b'FNIF':
            info['finf']=d[off+8:off+size].hex()
            info['lineh']=d[off+9]
        elif magic==b'PLGC':
            cw,ch,bpg,bl,mw,bpp,flags=struct.unpack_from('<BBHBBBB',d,off+8)
            info['cglp']=dict(cellw=cw,cellh=ch,bytes=bpg,bpp=bpp,count=(size-16)//bpg)
        elif magic==b'PAMC':
            first,last,typ,_,nxt=struct.unpack_from('<HHHHI',d,off+8)
            p=off+20
            if typ==0:
                base=struct.unpack_from('<H',d,p)[0]
                for i,c in enumerate(range(first,last+1)): cmap[c]=base+i
            elif typ==1:
                for i,c in enumerate(range(first,last+1)):
                    g=struct.unpack_from('<H',d,p+2*i)[0]
                    if g!=0xFFFF: cmap[c]=g
            elif typ==2:
                n=struct.unpack_from('<H',d,p)[0]
                for i in range(n):
                    c,g=struct.unpack_from('<HH',d,p+2+4*i); cmap[c]=g
        off+=size
    return cmap,info

def full(d):
    """Return (cmap, glyphs(bytes list), widths list[(left,glyphw,adv)], cglp dict)"""
    import struct
    cmap,info=parse(d)
    hsize=struct.unpack_from('<H',d,0xC)[0]; off=hsize
    glyphs=[];widths={}
    while off<len(d):
        magic=d[off:off+4]; size=struct.unpack_from('<I',d,off+4)[0]
        if size==0: break
        if magic==b'PLGC':
            c=info['cglp']; bpg=c['bytes']
            for i in range(c['count']): glyphs.append(d[off+16+i*bpg: off+16+(i+1)*bpg])
        elif magic==b'HDWC':
            first,last=struct.unpack_from('<HH',d,off+8)
            for i in range(last-first+1):
                widths[first+i]=tuple(d[off+16+3*i:off+19+3*i])
        off+=size
    return cmap,glyphs,widths,info

def render(glyph,cw,ch,bpp=1):
    bits=''.join(f'{b:08b}' for b in glyph)
    rows=[]
    for y in range(ch):
        rows.append(''.join('#' if bits[(y*cw+x)*bpp]=='1' else '.' for x in range(cw)))
    return rows
