"""patchfill.py -- заповнити вирізане місце шматками тієї ж картинки (exemplar-based inpainting, Criminisi 2004): текстура лишається справжньою, без розмиття.
fill(im, mask, src=None, r=3, w=(1, 1)): mask, src — булеві масиви; src — звідки можна брати (типово все поза маскою)."""
import numpy as np
from PIL import Image
def fill(im, mask, src=None, r=3):
    a = np.array(im.convert('RGBA')).astype(np.float32); H, W = mask.shape; hole = mask & (a[..., 3] > 0); known = ~hole & (a[..., 3] > 0); ok = known if src is None else known & src
    ys, xs = np.where(hole)
    if not len(ys): return im
    S = 2 * r + 1; V = np.lib.stride_tricks.sliding_window_view
    A = np.pad(a[..., :3], ((r, r), (r, r), (0, 0))); full = V(np.pad(ok, r), (S, S)).all((2, 3)); sy, sx = np.where(full); assert len(sy) > 20, 'замало зразків'
    P = V(np.pad(a[..., :3], ((r, r), (r, r), (0, 0))), (S, S), (0, 1)).transpose(0, 1, 3, 4, 2)[sy, sx]  # знімок вихідних шматків
    conf = np.where(hole, 0, 1).astype(np.float32); K = np.pad(known, r); C = np.pad(conf, r)
    while hole.any():
        k = K[r:-r, r:-r]; edge = hole & (np.roll(k, 1, 0) | np.roll(k, -1, 0) | np.roll(k, 1, 1) | np.roll(k, -1, 1)); best = None
        ey, ex = np.where(edge if edge.any() else hole)
        for y, x in zip(ey, ex):
            kk = K[y:y + S, x:x + S]; c = C[y:y + S, x:x + S].sum() / S / S; q = A[y:y + S, x:x + S].sum(-1); g = 0.
            if kk.sum() > 6:
                gy = np.abs(np.diff(q, axis=0))[kk[1:] & kk[:-1]]; gx = np.abs(np.diff(q, axis=1))[kk[:, 1:] & kk[:, :-1]]; g = max(gy.max(initial=0), gx.max(initial=0)) / 765
            s = c * (.15 + g)
            if best is None or s > best[0]: best = (s, y, x, c)
        _, y, x, c = best; kk = K[y:y + S, x:x + S]; q = A[y:y + S, x:x + S]
        d = (((P - q) ** 2) * kk[None, ..., None]).sum((1, 2, 3)) + .02 * ((sy - y) ** 2 + (sx - x) ** 2); p = P[d.argmin()]
        need = np.pad(hole, r)[y:y + S, x:x + S]; A[y:y + S, x:x + S][need] = p[need]; C[y:y + S, x:x + S][need] = c; K[y:y + S, x:x + S] |= need
        hole[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1] = False
    a[..., :3] = A[r:-r, r:-r]; return Image.fromarray(a.round().astype('uint8')).copy()
