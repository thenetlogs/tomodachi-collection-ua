"""mkfood.py out.png -- вивіска крамниці їжі на мапі: FOOD -> ЇЖА. Лише змінені пікселі (для assets/redraw_tex).
Штрих 2 px, кольори й тінь знизу — як у літер оригіналу; крапки Ї 2x2, теж із тінню."""
import sys
from PIL import Image
M, C, D = (255, 230, 139), (255, 115, 57), (222, 82, 24)  # літери, тло вивіски, тінь
X, Y, W, H = 27, 17, 26, 8  # поле старого напису
L = ['......  ........  ......',
     'mm..mm  mm.mm.mm  .mmmm.',
     'mm..mm  mm.mm.mm  mmmmmm',
     '......  .mmmmmm.  mm..mm',
     '..mm..  ..mmmm..  mm..mm',
     '..mm..  .mmmmmm.  mmmmmm',
     '..mm..  mm.mm.mm  mm..mm',
     '..mm..  mm.mm.mm  mm..mm']
im = Image.new('RGBA', (64, 32), (0, 0, 0, 0)); im.paste(C + (255,), (X, Y, X + W, Y + H)); px = im.load(); x0 = X + (W - len(L[0])) // 2
ink = {(x0 + i, Y + j) for j, r in enumerate(L) for i, c in enumerate(r) if c == 'm'}
for x, y in ink:
    if (x, y + 1) not in ink: px[x, y + 1] = D + (255,)
for p in ink: px[p] = M + (255,)
im.save(sys.argv[1])
