"""Ukrainian -> katakana transcription for the SHTTS Japanese speech engine."""
import re
V = {'а':0,'е':1,'и':2,'і':3,'о':4,'у':5}
# soft vowels: (yotated) -> (small kana suffix after i-column, standalone)
SOFT = {'я':('ャ','ヤ'),'ю':('ュ','ユ'),'є':('ェ','イェ'),'ї':('','イ')}
C = {
 'б':'バ ベ ビ ビ ボ ブ', 'в':'ヴァ ヴェ ヴィ ヴィ ヴォ ヴ', 'г':'ガ ゲ ギ ギ ゴ グ',
 'ґ':'ガ ゲ ギ ギ ゴ グ', 'д':'ダ デ ディ ディ ド ドゥ', 'ж':'ジャ ジェ ジ ジ ジョ ジュ',
 'з':'ザ ゼ ズィ ズィ ゾ ズ', 'й':'ヤ イェ イ イ ヨ ユ', 'к':'カ ケ キ キ コ ク',
 'л':'ラ レ リ リ ロ ル', 'м':'マ メ ミ ミ モ ム', 'н':'ナ ネ ニ ニ ノ ヌ',
 'п':'パ ペ ピ ピ ポ プ', 'р':'ラ レ リ リ ロ ル', 'с':'サ セ スィ シ ソ ス',
 'т':'タ テ ティ ティ ト トゥ', 'ф':'ファ フェ フィ フィ フォ フ', 'х':'ハ ヘ ヒ ヒ ホ フ',
 'ц':'ツァ ツェ ツィ ツィ ツォ ツ', 'ч':'チャ チェ チ チ チョ チュ', 'ш':'シャ シェ シ シ ショ シュ',
 'щ':'シチャ シチェ シチ シチ シチョ シチュ',
}
C = {k: v.split() for k, v in C.items()}
C['ʣ'] = 'ザ ゼ ゼ ジ ゾ ヅ'.split()
# Сергій's choice: и sounds like е (2026-12-01)
for k in C: C[k][2] = C[k][1]
# consonant + soft vowel: i-column stem
ISTEM = {'ʣ':'ジ','б':'ビ','в':'ヴィ','г':'ギ','ґ':'ギ','д':'ディ','ж':'ジ','з':'ジ','к':'キ','л':'リ','м':'ミ',
         'н':'ニ','п':'ピ','р':'リ','с':'シ','т':'ティ','ф':'フィ','х':'ヒ','ц':'ツィ','ч':'チ','ш':'シ','щ':'シチ'}
# bare consonant (cluster / word end)
BARE = {'ʣ':'ヅ','т':'ト','д':'ド',
        'б':'ブ','в':'ウ','г':'グ','ґ':'グ','ж':'ジュ','з':'ズ','й':'イ','к':'ク','л':'ル',
        'м':'ム','н':'ン','п':'プ','р':'ル','с':'ス','ф':'フ','х':'フ','ц':'ツ','ч':'チ','ш':'シュ','щ':'シチ'}
VOW = 'アエエイオウ'
SEP = ''
PUNCT = {',':'、', '.':'．', '!':'！', '?':'？', '…':'．', ':':'、', ';':'、', '—':'、', '-':'', ' ':SEP, '\n':SEP}

ACC = '’'; LONG = False
# exceptions: word (lowercase, without stress marks) -> ready katakana
EXC = {'mii': 'ミー'}
def word(w):
    k = w.lower().replace('+', '').replace('\u0301', '')
    if k in EXC: return EXC[k]
    w = w.lower().replace('\u0301', '+')
    st = set(); clean = ''
    for ch in w:
        if ch == '+': st.add(len(clean) - 1)
        else: clean += ch
    w = clean.replace('дз', 'ʣ')
    out = []; i = 0
    def mark(k):
        if k in st:
            out.append(ACC)
            if LONG and out[-2][-1] not in 'ンー': out.append('ー')
    while i < len(w):
        c = w[i]; n = w[i+1] if i+1 < len(w) else ''
        if c in ("ь", "'"): i += 1; continue
        if c in C:
            # skip soft sign between consonant and vowel
            j = i + 1
            while j < len(w) and w[j] in ("ь", "'"): j += 1
            n = w[j] if j < len(w) else ''
            hard_sep = j > i + 1 and w[i+1] == "'"
            if n in V:
                out.append(C[c][V[n]]); mark(j); i = j + 1; continue
            if n in SOFT:
                if hard_sep or c == 'й':
                    out.append(BARE[c] if c != 'й' else ''); out.append(SOFT[n][1])
                elif c in 'дт':
                    out.append(ISTEM[c] + SOFT[n][1])
                else:
                    out.append(ISTEM.get(c, BARE[c]) + SOFT[n][0])
                mark(j); i = j + 1; continue
            # bare consonant; н before consonant -> ン ; final consonant
            if c == 'й' and out: out.append('ィ'); i = j; continue
            out.append(BARE[c]); i = j; continue
        if c in V: out.append(VOW[V[c]]); mark(i); i += 1; continue
        if c in SOFT: out.append(SOFT[c][1]); mark(i); i += 1; continue
        out.append(c); i += 1
    return ''.join(out)

def uk2kana(text):
    # keep game tags {..} and <\..> untouched
    parts = re.split(r'(\{[0-9a-f]+\}|<[^>]*>)', text)
    res = []
    for p in parts:
        if not p or p.startswith(('{', '<')): res.append(p); continue
        s = ''
        for tok in re.split(r"([^\w'+\u0301]+)", p):
            if not tok: continue
            if re.fullmatch(r"[\w'+\u0301]+", tok) and (re.search('[а-яіїєґ]', tok.lower()) or tok.lower() in EXC): s += word(tok)
            else: s += ''.join(PUNCT.get(ch, ch) for ch in tok)
        res.append(s)
    out = ''.join(res)
    out = re.sub(r'/+', '/', out).strip('/')
    out = re.sub(r'/?([、．！？])/?', r'\1', out)
    return out

if __name__ == '__main__':
    import sys
    for t in sys.argv[1:]: print(t, '->', uk2kana(t))

def speech_line(display):
    """Display line from our translation -> speech line for the synthesizer."""
    s = re.sub(r'\{08ff[0-9a-f]+\}', '', display)      # colour/format tags
    s = s.replace('«', '').replace('»', '').replace('"', '')
    s = re.sub(r'([аеиіоуяюєї])-\1', r'\1ー', s, flags=re.I)   # Приві-ит -> long vowel
    s = re.sub(r'([аеиіоуяюєї])-([аеиіоуяюєї])', r'\1ー', s, flags=re.I)
    s = s.replace('~', '！').replace('...', '．')
    out = uk2kana(s)
    out = out.replace('ー', 'ー')
    return re.sub(r'([、．！？])+', r'\1', out)
