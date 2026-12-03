"""Ukrainian -> katakana transcription for the SHTTS Japanese speech engine."""
import re
V = {'а':0,'е':1,'и':2,'і':3,'о':4,'у':5}
# soft vowels: (yotated) -> (small kana suffix after i-column, standalone)
SOFT = {'я':('ャ','ヤ'),'ю':('ュ','ユ'),'є':('ェ','イェ'),'ї':('','イ')}
C = {
 'б':'バ ベ ビ ビ ボ ブ', 'в':'ヴァ ヴェ ヴィ ヴィ ヴォ ヴ', 'г':'ハ ヘ ヒ ヒ ホ フ',
 'ґ':'ガ ゲ ギ ギ ゴ グ', 'д':'ダ デ ディ ディ ド ドゥ', 'ж':'ジャ ジェ ジ ジ ジョ ジュ',
 'з':'ザ ゼ ズィ ズィ ゾ ズ', 'й':'ヤ イェ イ イ ヨ ユ', 'к':'カ ケ キ キ コ ク',
 'л':'ラ レ リ リ ロ ル', 'м':'マ メ ミ ミ モ ム', 'н':'ナ ネ ニ ニ ノ ヌ',
 'п':'パ ペ ピ ピ ポ プ', 'р':'ラ レ リ リ ロ ル', 'с':'サ セ スィ シ ソ ス',
 'т':'タ テ ティ ティ ト トゥ', 'ф':'ファ フェ フィ フィ フォ フ', 'х':'ハ ヘ ヒ ヒ ホ フ',
 'ц':'ツァ ツェ ツィ ツィ ツォ ツ', 'ч':'チャ チェ チ チ チョ チュ', 'ш':'シャ シェ シ シ ショ シュ',
 'щ':'シチャ シチェ シチ シチ シチョ シチュ',
}
C = {k: v.split() for k, v in C.items()}
# consonant + soft vowel: i-column stem
ISTEM = {'б':'ビ','в':'ヴィ','г':'ヒ','ґ':'ギ','д':'ディ','ж':'ジ','з':'ジ','к':'キ','л':'リ','м':'ミ',
         'н':'ニ','п':'ピ','р':'リ','с':'シ','т':'ティ','ф':'フィ','х':'ヒ','ц':'ツィ','ч':'チ','ш':'シ','щ':'シチ'}
# bare consonant (cluster / word end)
BARE = {'б':'ブ','в':'ウ','г':'フ','ґ':'グ','д':'ド','ж':'ジュ','з':'ズ','й':'イ','к':'ク','л':'ル',
        'м':'ム','н':'ン','п':'プ','р':'ル','с':'ス','т':'ト','ф':'フ','х':'フ','ц':'ツ','ч':'チ','ш':'シュ','щ':'シチ'}
VOW = 'アエイイオウ'
PUNCT = {',':'、', '.':'．', '!':'！', '?':'？', '…':'．', ':':'、', ';':'、', '—':'、', '-':'', ' ':'', '\n':''}

def word(w):
    out = []; i = 0; w = w.lower().replace('’', "'")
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
                out.append(C[c][V[n]]); i = j + 1; continue
            if n in SOFT:
                if hard_sep or c == 'й':
                    out.append(BARE[c] if c != 'й' else ''); out.append(SOFT[n][1])
                elif c in 'дт':
                    out.append(ISTEM[c] + SOFT[n][1])
                else:
                    out.append(ISTEM.get(c, BARE[c]) + SOFT[n][0])
                i = j + 1; continue
            # bare consonant; н before consonant -> ン ; final consonant
            out.append(BARE[c]); i = j; continue
        if c in V: out.append(VOW[V[c]]); i += 1; continue
        if c in SOFT: out.append(SOFT[c][1]); i += 1; continue
        out.append(c); i += 1
    return ''.join(out)

def uk2kana(text):
    # keep game tags {..} and <\..> untouched
    parts = re.split(r'(\{[0-9a-f]+\}|<[^>]*>)', text)
    res = []
    for p in parts:
        if not p or p.startswith(('{', '<')): res.append(p); continue
        s = ''
        for tok in re.split(r'([^\w\'’]+)', p):
            if not tok: continue
            if re.fullmatch(r"[\w'’]+", tok) and re.search('[а-яіїєґ]', tok.lower()): s += word(tok)
            else: s += ''.join(PUNCT.get(ch, ch) for ch in tok)
        res.append(s)
    out = ''.join(res)
    out = re.sub(r'_+', '_', out).strip('_')
    out = re.sub(r'_?([、．！？])_?', r'\1', out)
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
