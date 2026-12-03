import re
def enc(t):
    b=b''
    for p in re.split(r'(\{[0-9a-f]+\})',t):
        if p.startswith('{'): b+=b'\x1a\x00'+bytes.fromhex(p[1:-1])
        else: b+=p.encode('utf-16le')
    return b+b'\0\0'
def poke(e,text,addr=0x2241ee8):
    if text is None: return
    for i,x in enumerate(enc(text)): e.memory.write_byte(addr+i,x)
