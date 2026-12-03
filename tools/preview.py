import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
import nftr
from PIL import Image
def render_lines(fontbytes, lines, scale=3, fg=(60,40,20), bg=(255,250,225), pad=4):
    cmap, gl, w, info = nftr.full(fontbytes); c = info['cglp']; cw, ch = c['cellw'], c['cellh']
    def width(s): return sum(w[cmap.get(ord(x), cmap.get(0x3f))][2] for x in s)
    W = max(width(l) for l in lines) + 2*pad; H = ch*len(lines) + 2*pad
    img = Image.new('RGB', (W, H), bg); px = img.load()
    for li, l in enumerate(lines):
        x = pad
        for chx in l:
            gi = cmap.get(ord(chx), cmap.get(0x3f)); left, gw, adv = w[gi]
            bits = ''.join(f'{b:08b}' for b in gl[gi])
            for yy in range(ch):
                for xx in range(cw):
                    if bits[yy*cw+xx] == '1' and xx < gw + 1:
                        px[x+left+xx, pad+li*ch+yy] = fg
            x += adv
    return img.resize((W*scale, H*scale), Image.NEAREST)
