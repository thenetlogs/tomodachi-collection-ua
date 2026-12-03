import json, re, sys
sys.path.insert(0, '.')
from expand import expand
import batch1 as B
D = json.load(open('/home/user/tc/work/dump_en_jp.json'))
def short(s):  # en -> shorthand for matching
    return re.sub(r'\{08ff0000([0-9a-f]{2})00\}', r'<\1>', s)
out = {}
for f, m in [('Msg_TmdCommonMsgJP_LZ.bin', B.COMMON), ('Msg_TmdMainRoomMsgJP_LZ.bin', B.MAINROOM),
             ('Msg_TmdRoomMsgJP_LZ.bin', B.ROOM), ('Msg_TmdEtcMsgJP_LZ.bin', B.ETC)]:
    out[f] = {str(k): expand(v) for k, v in m.items()}
sel = {}
miss = set()
for r in D['Msg_TmdSelectMsgJP_LZ.bin']:
    s = short(r['en'])
    if s in B.SELECT_BY_EN: sel[str(r['id'])] = expand(B.SELECT_BY_EN[s])
    elif re.search('[A-Za-z]', s) and not re.search(r'[぀-ヿ]', s): miss.add(s)
out['Msg_TmdSelectMsgJP_LZ.bin'] = sel
print('select unmatched:', miss)
json.dump(out, open('batch1.json', 'w'), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in out.items()})
