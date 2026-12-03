import ndspy.rom,ndspy.lz10 as lz,ndspy.narc,sys,json
a=ndspy.rom.NintendoDSRom.fromFile('../work/en.nds');b=ndspy.rom.NintendoDSRom.fromFile('../work/jp.nds')
names={}
def walk(folder,prefix=''):
  for i,f in enumerate(folder.files): names[folder.firstID+i]=prefix+f
  for n,sub in folder.folders: walk(sub,prefix+n+'/')
walk(a.filenames)
out={}
for i,(x,y) in enumerate(zip(a.files,b.files)):
  n=names.get(i,'')
  if x==y or not n.startswith('Scn/'): continue
  X=ndspy.narc.NARC(lz.decompress(x));Y=ndspy.narc.NARC(lz.decompress(y))
  fn=lambda N:[f for f in N.filenames.files] if not N.filenames.folders else None
  ch=[]
  for j,(p,q) in enumerate(zip(X.files,Y.files)):
    if p!=q: ch.append((X.filenames.files[j] if X.filenames.files else str(j),len(p),sum(u!=v for u,v in zip(p,q)) if len(p)==len(q) else 'len'))
  out[n]=ch
  print(n, ch)
