import sys,subprocess,importlib,uk2kana2 as U
L=["Приві+т!","До+брий ве+чір!","Я страше+нно злю+ся!","Мене+ звуть Тара+с. Мій деві+з: І+нші — це і+нші, а я — це я+.","Мене+ звуть Тара+с. Зо+вні спо+кій, а всере+дині пала+є при+страсть.","Тара+с-двійни+к, ла+скаво про+симо до ме+не!"]
variants={'v0':dict(ACC='',SEP='',LONG=False),'vA':dict(ACC='’',SEP='/',LONG=False),'vB':dict(ACC='’',SEP='/',LONG=True),'vC':dict(ACC='',SEP='',LONG=True)}
for v,cfg in variants.items():
    U.ACC=cfg['ACC']; U.LONG=cfg['LONG']; U.PUNCT[' ']=cfg['SEP']; U.PUNCT['-']=cfg['SEP']
    for i,t in enumerate(L):
        k=U.uk2kana(t)
        r=subprocess.run(['python3','rec2.py',f'out/{v}_{i}.wav','480',k,'タラスィク','シェウチェンコ','タラス'],capture_output=True,text=True)
        print(v,i,[l for l in r.stdout.split('\n') if 'TTS' in l][:1])
