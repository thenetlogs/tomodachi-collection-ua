"""bps.py make SRC TGT OUT.bps | bps.py apply SRC PATCH OUT  — простий BPS-кодер/декодер (специфікація byuu)."""
import sys, zlib, struct
K = 32; STEP = 16
def num(n):
    out = bytearray()
    while True:
        x = n & 0x7f; n >>= 7
        if n == 0: out.append(0x80 | x); return out
        out.append(x); n -= 1
def rdnum(b, p):
    d = 0; s = 1
    while True:
        x = b[p]; p += 1; d += (x & 0x7f) * s
        if x & 0x80: return d, p
        s <<= 7; d += s
def ext(a, i, b, j, lim):
    """довжина спільного префікса a[i:] і b[j:] (до lim)"""
    n = 0; c = 4096
    while n < lim:
        c = min(c, lim - n)
        if a[i+n:i+n+c] == b[j+n:j+n+c]: n += c; c *= 2
        elif c > 1: c //= 2
        else: break
    return n
def make(src, tgt):
    idx = {}
    for p in range(0, len(src) - K, STEP): idx.setdefault(src[p:p+K], p)
    out = bytearray(b'BPS1') + num(len(src)) + num(len(tgt)) + num(0)
    t = 0; lit = bytearray(); srel = 0; trel = 0
    def flush():
        nonlocal lit
        if lit: out.extend(num(((len(lit) - 1) << 2) | 1)); out.extend(lit); lit = bytearray()
    N = len(tgt)
    while t < N:
        # 1) той самий зсув у джерелі
        if t < len(src):
            n = ext(src, t, tgt, t, min(len(src), N) - t)
            if n >= 8: flush(); out.extend(num(((n - 1) << 2) | 0)); t += n; continue
        # 2) повтор байта (заповнення)
        if t > 0 and tgt[t] == tgt[t-1]:
            n = ext(tgt, t - 1, tgt, t, N - t)  # перекривний збіг = повтор
            if n >= 16:
                flush(); d = (t - 1) - trel
                out.extend(num(((n - 1) << 2) | 3)); out.extend(num((abs(d) << 1) | (d < 0))); trel = t - 1 + n; t += n; continue
        # 3) копія з іншого місця джерела
        if t + K <= N:
            p = idx.get(tgt[t:t+K])
            if p is not None:
                n = ext(src, p, tgt, t, min(len(src) - p, N - t))
                flush(); d = p - srel
                out.extend(num(((n - 1) << 2) | 2)); out.extend(num((abs(d) << 1) | (d < 0))); srel = p + n; t += n; continue
        lit.append(tgt[t]); t += 1
    flush()
    out += struct.pack('<I', zlib.crc32(src)) + struct.pack('<I', zlib.crc32(tgt))
    out += struct.pack('<I', zlib.crc32(out))
    return bytes(out)
def apply(src, pat):
    assert pat[:4] == b'BPS1'
    assert zlib.crc32(pat[:-4]) == struct.unpack('<I', pat[-4:])[0], 'CRC патча'
    p = 4; ss, p = rdnum(pat, p); ts, p = rdnum(pat, p); ms, p = rdnum(pat, p); p += ms
    assert ss == len(src) and zlib.crc32(src) == struct.unpack('<I', pat[-12:-8])[0], 'не той ROM'
    out = bytearray(); srel = trel = 0; end = len(pat) - 12
    while p < end:
        d, p = rdnum(pat, p); a = d & 3; n = (d >> 2) + 1
        if a == 0: out += src[len(out):len(out)+n]
        elif a == 1: out += pat[p:p+n]; p += n
        else:
            o, p = rdnum(pat, p); o = -(o >> 1) if o & 1 else (o >> 1)
            if a == 2: srel += o; out += src[srel:srel+n]; srel += n
            else:
                trel += o
                for _ in range(n): out.append(out[trel]); trel += 1
    assert len(out) == ts and zlib.crc32(out) == struct.unpack('<I', pat[-8:-4])[0], 'CRC результату'
    return bytes(out)
if __name__ == '__main__':
    c, a, b, o = sys.argv[1:5]
    A = open(a, 'rb').read(); B = open(b, 'rb').read()
    open(o, 'wb').write(make(A, B) if c == 'make' else apply(A, B))
