import uk2kana2 as U
cons = sorted(U.C)  # includes 'ʣ'
def arr(s, n): 
    v=[ord(c) for c in s][:n]; return v+[0]*(n-len(v))
lines=['typedef unsigned short u16;','#define NC %d'%len(cons)]
lines.append('static const u16 CONS[NC]={%s};'%','.join(str(ord(c)) for c in cons))
lines.append('static const u16 CV[NC][6][3]={%s};'%','.join('{'+','.join('{%s}'%','.join(map(str,arr(U.C[c][v],3))) for v in range(6))+'}' for c in cons))
lines.append('static const u16 ISTEM[NC][3]={%s};'%','.join('{%s}'%','.join(map(str,arr(U.ISTEM.get(c,U.BARE[c]),3))) for c in cons))
lines.append('static const u16 BARE[NC][3]={%s};'%','.join('{%s}'%','.join(map(str,arr(U.BARE[c],3))) for c in cons))
vow='аеиіоу'; lines.append('static const u16 VOWC[6]={%s};'%','.join(str(ord(c)) for c in vow))
lines.append('static const u16 VOWK[6]={%s};'%','.join(str(ord(c)) for c in U.VOW))
soft='яюєї'; lines.append('static const u16 SOFTC[4]={%s};'%','.join(str(ord(c)) for c in soft))
lines.append('static const u16 SOFTSMALL[4]={%s};'%','.join(str(ord(U.SOFT[c][0]) if U.SOFT[c][0] else 0) for c in soft))
lines.append('static const u16 SOFTBIG[4][2]={%s};'%','.join('{%s}'%','.join(map(str,arr(U.SOFT[c][1],2))) for c in soft))
open('tables.h','w').write('\n'.join(lines)+'\n')
print(len(cons), cons)
