#include "tables.h"
static u16 BUF[192];

static u16 lower(u16 c){
    if (c>=0x410 && c<=0x42F) return c+0x20;          /* А-Я */
    if (c>=0x400 && c<=0x40F) return c+0x50;          /* Ѐ-Џ (Є І Ї) */
    if (c==0x490) return 0x491;                       /* Ґ */
    return c;
}
static int ci(u16 c){ for(int i=0;i<NC;i++) if(CONS[i]==c) return i; return -1; }
static int vi(u16 c){ for(int i=0;i<6;i++) if(VOWC[i]==c) return i; return -1; }
static int si(u16 c){ for(int i=0;i<4;i++) if(SOFTC[i]==c) return i; return -1; }
static int isap(u16 c){ return c==0x44C || c==0x27 || c==0x2019 || c==0x2BC; }  /* ь ' ’ ʼ */
static int iscyr(u16 c){ return (c>=0x400 && c<=0x45F) || c==0x490 || c==0x491; }

static int put(int o, const u16 *s, int n){ for(int i=0;i<n && s[i] && o<190;i++) BUF[o++]=s[i]; return o; }

/* returns src unchanged if no Cyrillic, otherwise pointer to katakana buffer */
const u16 *uk_translit(const u16 *src){
    int has=0, len=0;
    for(; src[len] && len<120; len++) if(iscyr(src[len])) has=1;
    if(!has) return src;
    u16 w[124]; int n=0;
    for(int i=0;i<len;i++){ u16 c=lower(src[i]);
        if(c==0x434 && i+1<len && lower(src[i+1])==0x437){ c=0x2A3; i++; }  /* дз -> ʣ */
        w[n++]=c; }
    int o=0;
    for(int i=0;i<n;){
        u16 c=w[i]; int k;
        if(isap(c)){ i++; continue; }
        if((k=ci(c))>=0){
            int j=i+1; while(j<n && isap(w[j])) j++;
            u16 nx = j<n ? w[j] : 0; int hard = (j>i+1 && w[i+1]!=0x44C);
            int v, s;
            if((v=vi(nx))>=0){ o=put(o,CV[k][v],3); i=j+1; continue; }
            if((s=si(nx))>=0){
                if(hard || c==0x439){ if(c!=0x439) o=put(o,BARE[k],3); o=put(o,SOFTBIG[s],2); }
                else if(c==0x434 || c==0x442){ o=put(o,ISTEM[k],3); o=put(o,SOFTBIG[s],2); }
                else { o=put(o,ISTEM[k],3); if(SOFTSMALL[s]) BUF[o++]=SOFTSMALL[s]; }
                i=j+1; continue; }
            if(c==0x439 && o>0){ BUF[o++]=0x30A3; i=j; continue; }   /* й after vowel -> small ィ */
            o=put(o,BARE[k],3); i=j; continue;
        }
        if((k=vi(c))>=0){ BUF[o++]=VOWK[k]; i++; continue; }
        if((k=si(c))>=0){ o=put(o,SOFTBIG[k],2); i++; continue; }
        if(o<190) BUF[o++]=c; i++;
    }
    BUF[o]=0;
    return BUF;
}
