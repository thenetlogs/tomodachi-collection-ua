# usage: make_batch.py FILE.bin src.txt  -> merges into batchN.json given as 3rd arg
import json,re,sys
sys.path.insert(0,'/home/user/tc/tr')
from expand import expand
f,src,out=sys.argv[1],sys.argv[2],sys.argv[3]
D=json.load(open('/home/user/tc/work/dump_en_jp.json'))[f]
tr={}
for l in open(src).read().splitlines():
    if not l.strip(): continue
    i,t=l.split('|',1); t=t.replace('@1','{08011f000100}').replace('@','{08011f000000}'); tr[int(i)]=expand(t.replace('/','\n'))
byen={}
if len(sys.argv)>4:
    for mf,ms in zip(sys.argv[4::2],sys.argv[5::2]):
        MD=json.load(open('/home/user/tc/work/dump_en_jp.json'))[mf]
        for l in open(ms).read().splitlines():
            if not l.strip(): continue
            i,t=l.split('|',1); t=t.replace('@1','{08011f000100}').replace('@','{08011f000000}')
            byen[MD[int(i)]['en']]=expand(t.replace('/','\n'))
byen.update({D[i]['en']:t for i,t in tr.items()})
def skip(t):
    b=re.sub(r'\{[^}]*\}','',t)
    return not b.strip() or (not re.search('[A-Za-z]',b) and re.search(r'[゠-ヿ]',b))
res={}; miss=[]
for e in D:
    if e['id'] in tr: res[str(e['id'])]=tr[e['id']]
    elif skip(e['en']): continue
    elif e['en'] in byen: res[str(e['id'])]=byen[e['en']]
    else: miss.append((e['id'],e['en'][:60]))
try: b=json.load(open(out))
except FileNotFoundError: b={}
b[f]=res; json.dump(b,open(out,'w'),ensure_ascii=False,indent=1)
print(len(res),'missing:',miss)
