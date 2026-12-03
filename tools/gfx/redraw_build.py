import re,json,base64,os
D='gfx/tomodachi_gfx_text'
txt=open(D+'/README.md').read()
oams=json.load(open('oams.json'))
items=[];imgs={}
cat=None
for line in txt.split('\n'):
    m=re.match(r'## (\d\d_\S+)',line)
    if m: cat=m.group(1); continue
    m=re.match(r'- `([^`]+)`: (.*)',line)
    if not m or not cat: continue
    b,info=m.groups()
    kind='BG' if 'фон (BG)' in info else 'OBJ' if 'спрайт' in info else 'TEX'
    it=dict(id=b,cat=cat,kind=kind,info=info)
    fm=re.search(r'формат (\d)',info)
    if fm: it['fmt']=int(fm.group(1))
    if kind=='OBJ': it['pieces']=oams[b]
    pm=re.search(r'палітр задіяно: (\d)',info)
    if pm: it['pals']=int(pm.group(1))
    e={}
    for v in ('jp','uk'):
        p=f'{D}/{cat}/{b}_{v}.png'
        if os.path.exists(p): e[v]='data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
    it['hasJp']='jp' in e
    imgs[b]=e; items.append(it)
json.dump(items,open('site/items.json','w'),ensure_ascii=False)
json.dump(imgs,open('site/images.json','w'))
print(len(items),os.path.getsize('site/images.json'))
