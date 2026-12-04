"""gen_speech.py dump_en_jp.json all.json out_speech.json
Builds Ukrainian speech lines (katakana for the SHTTS engine) from our translation.
Pairs: display id -> speech id (next entry) in dialogue files; name lists -> reading block (offset)."""
import json, re, sys
import uk2kana2 as U
from num2words import num2words
from ukrainian_word_stress import Stressifier, StressSymbol, OnAmbiguity
from ukrainian_word_stress.stressify_ import Disambiguation
U.LONG = True; U.ACC = '’'; U.PUNCT[' '] = ''; U.PUNCT['\n'] = ''
U.EXC.update({'mii':'ミー','wii':'ウィー','ds':'ディーエス','nintendo':'ニンテンドー','cd':'シーディー','ok':'オーケー',
  'mvp':'エムヴィーピー','нло':'エネロー','tomodachi':'トモダチ','collection':'コレクション','start':'スタート',
  'travel':'トラベル','famicom':'ファミコン','dsi':'ディーエスアイ','movie':'ムービー','award':'アワード','patatas':'パタタス','yurumii':'ユルミー'})
ST = Stressifier(stress_symbol='+', on_ambiguity=OnAmbiguity.First, disambiguation=Disambiguation.Dictionary)
FIX = {'ме+не':'мене+','те+бе':'тебе+','се+бе':'себе+'}
VOW = set('аеиіоуяюєїАЕИІОУЯЮЄЇ')

def stress(t):
    s = ST(t)
    s = re.sub(r'\w[\w+\']*', lambda m: FIX.get(m.group().lower(), m.group()), s)
    # monosyllables: drop the mark (keeps short function words from getting their own accent)
    def mono(m):
        w = m.group(); return w.replace('+','') if sum(c in VOW for c in w) <= 1 else w
    return re.sub(r"[\w+']+", mono, s)

def nums(t):
    t = re.sub(r':00\b', '', t)
    t = t.replace('０','0').translate(str.maketrans('０１２３４５６７８９','0123456789'))
    return re.sub(r'\d+', lambda m: ' ' + num2words(int(m.group()), lang='uk') + ' ', t)

def gen(display, prefix=''):
    import unicodedata
    s = re.sub(r'\{08ff[0-9a-f]+\}', '', display)
    s = unicodedata.normalize('NFKC', s.replace('№', ' номер ')).replace('♀', ' ').replace('♂', ' ')
    s = re.sub(r'\{(?!0801)[0-9a-f]+\}', '', s)          # only name/number tags survive
    for ch in '«»"“”„()[]*/♪☆★%&': s = s.replace(ch, ' ')
    s = s.replace('грн', 'гривень')
    s = re.sub(r'([аеиіоуяюєї])-\1', r'\1', s, flags=re.I)  # Приві-ит -> stressed long anyway
    s = s.replace('~', '!').replace('...', '.').replace('…', '.')
    parts = re.split(r'(\{[0-9a-f]+\})', s)
    s = ''.join(p if p.startswith('{') else stress(nums(p)) for p in parts)
    out = U.uk2kana(s)
    out = re.sub(r'([、．！？])[、．！？]+', r'\1', out)
    out = re.sub(r'^[、．]+', '', out)
    out = prefix + out
    if len(out) > 250:
        cut = max(out.rfind(c, 0, 250) for c in '．！？')
        out = out[:cut+1] if cut > 0 else out[:250]
    return out

KAT = re.compile(r'^[\u30a0-\u30ff_＿．、！？!?,.ー’\'/\s\u3000~〜…・｜。，～]+$')
KATA1 = re.compile(r'[\u30a1-\u30fa]')
def is_speech(jp, loose=True):
    s = re.sub(r'\{[0-9a-f]+\}|<[^>]*>', '', jp)
    if not s: return False
    if KAT.match(s): return True
    if not loose: return False
    # mostly-katakana speech lines with a stray hiragana word (e.g. 'このマンションガ…')
    return len(KATA1.findall(s)) >= 0.6 * len(s) and len(s) >= 6

def same_word(jp):
    return re.sub(r'\{08ff[0-9a-f]+\}|<[^>]*>|[ーッ！!？?、。,.．＿_・\s「」]', '', jp)

PAIR_FILES = ['Talk','TalkCool','TalkDry','TalkNagomi','TalkNori','Trouble','News','MiniContents','Select','Miitouch','Contents','Etc']
OFFSETS = {'Item':255, 'Costume':300, 'Job':120}

def main(dump, alljs, outp):
    D = json.load(open(dump)); T = json.load(open(alljs)); OUT = {}; stats = {}
    for short in PAIR_FILES:
        f = f'Msg_Tmd{short}MsgJP_LZ.bin'; L = D[f]; tr = T.get(f, {}); o = {}
        for i in range(len(L) - 1):
            a, b = L[i], L[i+1]
            if str(a['id']) not in tr or str(b['id']) in tr or not is_speech(b['jp']): continue
            # katakana display line (interjections like ヤッホー！): accept only if the next line is the same word, stretched
            if is_speech(a['jp'], False) and same_word(a['jp']) != same_word(b['jp']): continue
            jp = b['jp']; m = re.match(r'^((?:<[^>]*>)*)', jp); pre = m.group(1)
            if '<\\' in jp[len(pre):]: continue          # sung / shaped lines: keep Japanese
            o[str(b['id'])] = gen(tr[str(a['id'])], pre)
        OUT[f] = o; stats[short] = len(o)
    for short, off in OFFSETS.items():
        f = f'Msg_Tmd{short}MsgJP_LZ.bin'; L = D[f]; tr = T.get(f, {}); o = {}
        for i in range(off):
            j = i + off
            if j < len(L) and str(i) in tr and is_speech(L[j]['jp']):
                o[str(j)] = gen(tr[str(i)])
        OUT[f] = o; stats[short] = len(o)
    json.dump(OUT, open(outp, 'w'), ensure_ascii=False, indent=0)
    print(stats, sum(stats.values()))

if __name__ == '__main__': main(*sys.argv[1:4])
