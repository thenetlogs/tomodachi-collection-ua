"""BMG (MESGbmg1, UTF-16LE) parser/writer for Tomodachi Collection."""
import struct

def sections(d):
    off=0x20; out={}
    n=struct.unpack_from('<I',d,0xC)[0]
    for _ in range(n):
        m=d[off:off+4].decode(); sz=struct.unpack_from('<I',d,off+4)[0]
        out[m]=(off,sz); off+=sz
    return out

def decode_str(raw):
    """raw: bytes of utf16 string up to terminator. Escapes 0x1A -> {hex}."""
    s=[]; i=0
    while i+1 < len(raw)+1 and i < len(raw):
        c=struct.unpack_from('<H',raw,i)[0]
        if c==0x1A:
            ln=raw[i+2]  # total length in bytes incl 1A00 and len byte
            s.append('{'+raw[i+2:i+ln].hex()+'}'); i+=ln; continue
        if c==0: break
        if c==ord('{'): s.append('{{')
        elif c==ord('}'): s.append('}}')
        else: s.append(chr(c))
        i+=2
    return ''.join(s)

def encode_str(s):
    out=bytearray(); i=0
    while i<len(s):
        ch=s[i]
        if s.startswith('{{',i): out+= '{'.encode('utf-16le'); i+=2; continue
        if s.startswith('}}',i): out+= '}'.encode('utf-16le'); i+=2; continue
        if ch=='{':
            j=s.index('}',i); out+=b'\x1a\x00'+bytes.fromhex(s[i+1:j]); i=j+1; continue
        out+=ch.encode('utf-16le'); i+=1
    return bytes(out)+b'\x00\x00'

def parse(d):
    sec=sections(d)
    io,isz=sec['INF1']; cnt,esz=struct.unpack_from('<HH',d,io+8)
    do,dsz=sec['DAT1']; dat=d[do+8:do+dsz]
    entries=[]
    for k in range(cnt):
        e=d[io+16+k*esz: io+16+(k+1)*esz]
        so=struct.unpack_from('<I',e,0)[0]
        # find terminator respecting escapes
        i=so
        while True:
            c=struct.unpack_from('<H',dat,i)[0]
            if c==0x1A: i+=dat[i+2]; continue
            if c==0: break
            i+=2
        entries.append(dict(attr=e[4:].hex(), off=so, text=decode_str(dat[so:i])))
    mids=None
    if 'MID1' in sec:
        mo,msz=sec['MID1']; mc=struct.unpack_from('<H',d,mo+8)[0]
        mids=list(struct.unpack_from('<%dI'%mc,d,mo+16))
    return dict(count=cnt,esz=esz,entries=entries,mids=mids,sec=sec)

def rebuild(d, texts):
    """Rebuild BMG with new texts (list, same order). Dedups identical offsets naturally by rewriting."""
    sec=sections(d); p=parse(d)
    io,isz=sec['INF1']; esz=p['esz']
    dat=bytearray(b'\x00\x00')  # offset 0 conventionally empty string
    cache={'':0}
    inf=bytearray(d[io:io+isz])
    for k,t in enumerate(texts):
        if t in cache: so=cache[t]
        else:
            so=len(dat); dat+=encode_str(t); cache[t]=so
        struct.pack_into('<I',inf,16+k*esz,so)
    while (len(dat)+8)%32: dat+=b'\x00'
    dat1=b'DAT1'+struct.pack('<I',len(dat)+8)+dat
    out=bytearray(d[:0x20])
    for name in sorted(sec,key=lambda n:sec[n][0]):
        o,s=sec[name]
        out+= inf if name=='INF1' else (dat1 if name=='DAT1' else d[o:o+s])
    struct.pack_into('<I',out,8,len(out))
    return bytes(out)
