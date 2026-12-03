import json, os, shutil, struct, ndspy.rom, ndspy.lz10 as lz, ndspy.narc, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '.'))
from nitro import ncgr, ncer
from PIL import Image
U = {x['png']: x for x in json.load(open('dump_uk/index.json'))}
L = json.load(open('sheets/list.json')); CH = json.load(open('sheets/changed.json')); EN = json.load(open('sheets/en_left.json'))
R = ndspy.rom.NintendoDSRom.fromFile('uk_v1.4.nds')
OUT = 'pack/tomodachi_gfx_text'
shutil.rmtree(OUT, ignore_errors=True)
cats = {
 '01_logo_start_verkhnii_ekran': ['Scn/Map/SceneMap2WndTitle/Fw_title_screen.png'],
 '02_tablychky_mapy': [p for p in CH if p.startswith('Scn/Map/') and 'Title' not in p] + [L[i] for i in (2941, 2942, 2943, 250)],
 '03_novyny_mii_lohotyp': ['Scn/Scene/SceneMiiNews/Obj_up_cell010.png', 'Scn/Scene/SceneMiiNews/Obj_up_cell011.png', L[1336], L[1346]],
 '04_reitynhy_zaholovky': [p for p in CH if 'SceneRanking/Fw_' in p],
 '05_miniihry_zaholovky': [p for p in CH if 'SceneTestNg' in p and 'BG_frame' in p] + [CH[199]] + [L[i] for i in list(range(1875, 1885)) + [2004, 2005, 2006, 2007, 2019]],
 '06_3D_tablychky_ta_vyvisky': [L[i] for i in (3008, 3043, 3120, 3124, 3125, 3128, 3277, 3328, 3571, 3572)],
 '07_foto_novyn_z_napysamy': [L[i] for i in (1925, 1926, 1927, 1928, 2279, 2280, 2391, 2394, 2422, 2423, 2424, 2428, 2429, 2504, 2505, 2506, 2507, 2508)],
 '08_ymovirno_ne_vykorystovuietsia': [L[i] for i in list(range(1557, 1591)) + list(range(343, 352)) + [171, 172, 233, 234, 235, 236]],
 '09_zalyshky_anhliiskoiu': [p for p in EN if p not in ('Scn/Map/SceneMap2WndTitle/Fw_title_screen.png', 'Scn/Scene/SceneMiiNews/Obj_up_cell010.png')],
}
def narc(arc):
    return ndspy.narc.NARC(lz.decompress(R.getFileByName(arc)))
def info(x):
    k = x['kind']
    if k == 'BG':
        a = narc(x['arc']); fn = a.filenames.files
        g = ncgr(a.files[fn.index(x['ncgr'])]); scr = a.files[fn.index(x['file'])][0x24:]
        used = set(); pals = set()
        for i in range(len(scr) // 2):
            v, = struct.unpack_from('<H', scr, i * 2); used.add(v & 0x3ff); pals.add(v >> 12)
        return f"фон (BG) 256×{x['h']} (видно 256×192); тайлів 8×8 у графіці: {len(g['tiles'])}, на цьому екрані задіяно {len(used)}; {'16' if g['b4'] else '256'} кольорів на тайл, палітр задіяно: {len(pals)}"
    if k == 'OBJ':
        return f"спрайт (OBJ) {x['w']}×{x['h']}, складено з {len(x['oams'])} шматків: " + ', '.join(f"{w}×{h}" for _, _, w, h in x['oams']) + "; 16 кольорів"
    return f"3D-текстура {x['w']}×{x['h']}, формат {x.get('fmt','?').replace('TextureFormat.','')}"
lines = ['# Графіка Tomodachi Collection, де ще є японський (або англійський) текст', '',
 'У кожній папці: `*_uk.png` — як зараз у v1.4, `*_jp.png` — японський оригінал (якщо відрізняється). Прозорість = колір 0 (прозорий).', '']
for cat, items in cats.items():
    os.makedirs(f'{OUT}/{cat}', exist_ok=True); lines += [f'## {cat}', '']
    seen = set()
    for p in items:
        if p in seen: continue
        seen.add(p); x = U[p]
        if x.get('dup'): x = U[x['dup']]; p = x['png']
        base = p.replace('/', '__').replace('.png', '')
        shutil.copy('dump_uk/' + p, f'{OUT}/{cat}/{base}_uk.png')
        if os.path.exists('dump_jp/' + p) and x['changed']: shutil.copy('dump_jp/' + p, f'{OUT}/{cat}/{base}_jp.png')
        lines.append(f'- `{base}`: {info(x)}')
    lines.append('')
open(f'{OUT}/README.md', 'w').write('\n'.join(lines))
print('\n'.join(lines)[:6000])
