"""rewrap.py all.json out.json report.txt -- balanced line breaks (CSS text-wrap: balance + no short orphans)"""
import sys, os, json, re, ndspy.rom, ndspy.lz10 as lz, ndspy.narc
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gfx'))
from label import Font
R = ndspy.rom.NintendoDSRom.fromFile('/home/user/tc/work/uk_v1.5.nds')
F = Font(ndspy.narc.NARC(lz.decompress(R.getFileByName('Cmn/Font/FontLD12x_LZ.bin'))).files[0])
D = json.load(open('/home/user/tc/work/dump_en_jp.json'))
A = json.load(open(sys.argv[1]))
PH = re.compile(r'\{[0-9a-f]+\}')
def phw(t):
    if t.startswith('{08ff'): return 0
    if t.startswith('{080101'): return 50
    if t.startswith('{08011f'): return 24
    return 40
cache = {}
def W(s):
    if s in cache: return cache[s]
    w = 0; parts = PH.split(s); phs = PH.findall(s)
    txt = ''.join(parts)
    w = F.draw(txt)[1] if txt else 0
    w += sum(phw(p) for p in phs)
    cache[s] = w; return w
SW = W('a a') - W('aa')
SHORT = {'в', 'у', 'і', 'й', 'з', 'а', 'о', 'та', 'не', 'на', 'до', 'за', 'по', 'від', 'що', 'як', 'чи', 'бо', 'й', 'й,', 'ні', 'же'}
def tokens(text):
    ws = text.split(' ')
    out = []
    for w in ws:
        last = out[-1].split(' ')[-1].lower().strip('«(') if out else ''
        if out and (w in ('—', '–') or last in SHORT or re.fullmatch(r'\S{1,2},?', last) or re.fullmatch(r'[0-9A-Za-z]{1,2}[,.]?', w)):
            out[-1] += ' ' + w
        else: out.append(w)
    return out
def wrap(text, k_max, budget):
    tk = tokens(text); n = len(tk); w = [W(t) for t in tk]
    def lw(i, j): return sum(w[i:j]) + SW * (j - i - 1)
    def greedy(M):
        lines = 1; cur = -SW
        for x in w:
            if x > M: return 99
            if cur + SW + x <= M: cur += SW + x
            else: lines += 1; cur = x
        return lines
    if greedy(budget) > k_max: return None
    k = k_max
    if n < k: return None
    lo, hi = max(w), budget
    while lo < hi:
        m = (lo + hi) // 2
        if greedy(m) <= k: hi = m
        else: lo = m + 1
    M = lo
    INF = float('inf')
    best = [[INF] * (k + 1) for _ in range(n + 1)]; prv = [[None] * (k + 1) for _ in range(n + 1)]
    best[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, k + 1):
            for s in range(j - 1, i):
                if best[s][j - 1] == INF: continue
                L = lw(s, i)
                if L > budget: continue
                c = best[s][j - 1] + ((M - L) ** 2 if L <= M else 1.5 * (L - M) ** 2)
                if i < n:
                    end = tk[i - 1][-1:] or ' '
                    if end in '.!?…»~': c -= (0.7 * M) ** 2
                    elif end in ',;:—': c -= (0.42 * M) ** 2
                elif j == k and k > 1 and L < 0.35 * M: c += (0.5 * M) ** 2
                if c < best[i][j]: best[i][j] = c; prv[i][j] = s
    if best[n][k] == INF: return None
    lines = []; i = n; j = k
    while j: s = prv[i][j]; lines.append(' '.join(tk[s:i])); i = s; j -= 1
    return '\n'.join(reversed(lines))
SKIP_FILES = ('Song', 'Staff', 'Ng0', 'TmdMsgJP')
rep = []; n = 0
for f, m in A.items():
    if any(s in f for s in SKIP_FILES) or f not in D: continue
    en = {r['id']: r['en'] for r in D[f]}
    for k, v in m.items():
        if '\n' not in v: continue
        e = en.get(int(k), '')
        blocks = v.split('\n\n'); eb = e.split('\n\n') if e.count('\n\n') == v.count('\n\n') else [e] * len(blocks)
        out = []
        for b, ebk in zip(blocks, eb):
            ls = b.split('\n')
            if len(ls) < 2 or any(re.match(r'\s*[-\[•・*]|.*(----|:$)', l) for l in ls) or any(l.strip() == '' for l in ls):
                out.append(b); continue
            budget = max([W(l) for l in ebk.split('\n') if l] + [W(l) for l in ls])
            r = wrap(' '.join(l.strip() for l in ls), len(ls), budget)
            out.append(r if r else b)
        nv = '\n\n'.join(out)
        if nv != v:
            m[k] = nv; n += 1; rep.append(f'{f} #{k}\n  БУЛО: ' + v.replace('\n', ' / ') + '\n  СТАЛО: ' + nv.replace('\n', ' / '))
json.dump(A, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
open(sys.argv[3], 'w').write('\n'.join(rep))
print('changed', n)
