"""Validate translations: placeholders, line pixel widths.
usage: check.py dump_en_jp.json translations.json font10_uk.bin"""
import sys, json, re
sys.path.insert(0, __file__.rsplit('/',1)[0])
import nftr
dump, tr, font = sys.argv[1:4]
D = json.load(open(dump)); T = json.load(open(tr))
cmap, _, W, _ = nftr.full(open(font,'rb').read())
CODE = re.compile(r'\{[0-9a-f]+\}')
def width(line):
    line = CODE.sub('', line).replace('{{','{').replace('}}','}')
    # placeholder name ~ 10 chars * 6px
    return sum(W[cmap[ord(c)]][2] if ord(c) in cmap else 10 for c in line)
def namew(s): return 60 * len(re.findall(r'\{0801(01|1e|1f|15)', s))
filemax = {}
for f, rows in D.items():
    # box limit: widest English line, or widest Japanese line (the original layout), in this file
    en_max = max([width(l) + namew(l) for r in rows for l in r['en'].split('\n') if re.search('[A-Za-z]', l)] or [0])
    jp_max = max([width(l) + namew(l) for r in rows for l in r['jp'].split('\n') if re.search('[\u3040-\u30ff\u4e00-\u9fff]', l) and '<\\' not in l] or [0])
    filemax[f] = max(en_max, jp_max)
errs = warns = 0
for f, repl in T.items():
    rows = D[f]
    for k, uk in repl.items():
        en = rows[int(k)]['en']
        if sorted(CODE.findall(uk)) not in (sorted(CODE.findall(en)), sorted(CODE.findall(rows[int(k)]['jp']))):  # англ. патч місцями губить коди: jp теж годиться
            print(f'ERR codes {f}#{k}: {CODE.findall(en)} vs {CODE.findall(uk)}'); errs += 1
        missing = [c for c in CODE.sub('', uk) if ord(c) not in cmap and c not in '\n']
        if missing: print(f'ERR glyph {f}#{k}: {set(missing)}'); errs += 1
        for l in uk.split('\n'):
            w = width(l) + namew(l)
            if w > filemax[f]: print(f'ERR width {f}#{k}: {w}>{filemax[f]} «{l}»'); errs += 1
        enw = max(width(l) + namew(l) for l in en.split('\n'))
        ukw = max(width(l) + namew(l) for l in uk.split('\n'))
        if '\n' not in en and ukw > enw * 1.3 and ukw - enw > 12:
            print(f'warn label {f}#{k}: {ukw}px vs en {enw}px «{uk}» / «{en}»'); warns += 1
        if uk.count('\n') > en.count('\n'):
            print(f'warn lines {f}#{k}: {uk.count(chr(10))+1} vs {en.count(chr(10))+1}'); warns += 1
print(f'{sum(len(v) for v in T.values())} strings, {errs} errors, {warns} warnings')
sys.exit(1 if errs else 0)
