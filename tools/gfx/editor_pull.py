"""editor_pull.py DBDIR OUTDIR -- малюнки зі статусом «Готово» з редактора перемальовки -> PNG для збірки.
DBDIR: тека з JSON-документами колекції drawings (ArtifactData query status==done, out_dir=...).
OUTDIR/screen/<id>.png — цілі BG-екрани (id закінчується на _screen), OUTDIR/tex/ — 3D-текстури (Mdl__…):
REDRAW_FULL=OUTDIR tools/make_all.sh VER перетворює їх на «лише різницю» (redraws.py/texins.py --diff) і вставляє.
OUTDIR/obj/ — спрайти: поки що лише складаються сюди, вставки ще нема.
Малюнок «Готово» без png = «змін не треба», пропускається."""
import sys, os, json, glob, base64, io
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
n = {'screen': 0, 'tex': 0, 'obj': 0, 'skip': 0}
for f in sorted(glob.glob(os.path.join(src, '*.json'))):
    d = json.load(open(f)); d = d.get('data', d)
    i = os.path.basename(f)[:-5]
    if d.get('status') != 'done': continue
    png = d.get('png')
    if not png: n['skip'] += 1; continue
    im = Image.open(io.BytesIO(base64.b64decode(png.split(',', 1)[1]))).convert('RGBA')
    # прозорість у редакторі лише 0/255; напівпрозоре -> поріг 128 (правило: жодної напівпрозорості)
    a = im.getchannel('A').point(lambda v: 255 if v >= 128 else 0); im.putalpha(a)
    k = 'screen' if i.endswith('_screen') else 'tex' if i.startswith('Mdl__') else 'obj'
    os.makedirs(os.path.join(out, k), exist_ok=True)
    im.save(os.path.join(out, k, i + '.png')); n[k] += 1
    print(k, i, im.size)
print('ВСЬОГО', n)
