#!/bin/bash
# Повна збірка українського ROM із чистого японського.
# usage: tools/make_all.sh VER
#   потрібні: work/jp.nds — чистий JP ROM v1.1 (MD5 7AB6ACD97168F6D70E953A9C8057337C)
#             work/en.nds — той самий ROM з англ. патчем CarlosA49 (Tomodachi_Collection_EN_v1.0.xdelta)
#   результат: work/uk_vVER.nds, patches/tc_uk_vVER.xdelta і patches/tc_uk_vVER.bps
set -e
V=${1:?вкажи версію, напр. 2.3}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
W=$ROOT/work; TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
export TC_JP=${TC_JP:-$W/jp.nds}
[ -f "$TC_JP" ] || { echo "немає $TC_JP"; exit 1; }
[ -f "$W/en.nds" ] || { echo "немає $W/en.nds (див. README, розділ «Збірка»)"; exit 1; }
OUT=$W/uk_v$V.nds
# 1. тексти + шрифти з кирилицею
python3 "$ROOT/tools/build.py" "$W/en.nds" "$ROOT/translation/all.json" "$TMP/s1.nds" "$ROOT/font"
# 2. українська клавіатура
python3 "$ROOT/tools/kbd.py" "$TMP/s1.nds" "$TMP/s2.nds"
# 3. графіка з текстом: спрайти, вивіски мапи, фони, вигуки міні-ігор
cd "$ROOT/tools/gfx"
python3 apply.py "$TMP/s2.nds" "$TMP/s3.nds" > "$TMP/apply.log"
python3 mapsigns.py "$TMP/s3.nds" "$TMP/s4.nds" > "$TMP/map.log"
python3 bgjobs.py "$TMP/s4.nds" "$TMP/s5.nds" > "$TMP/bg.log"
SPEC=spec_ban python3 apply.py "$TMP/s5.nds" "$OUT" > "$TMP/ban.log"
# 4. озвучка синтезатором (готові рядки в translation/speech.json)
python3 "$ROOT/tools/tts/speech_patch.py" "$OUT" "$ROOT/translation/speech.json" "$OUT"
python3 "$ROOT/tools/tts/hook/apply_hook.py" "$OUT" "$OUT"
# доповнити до розміру оригіналу (64 МБ) байтами 0xFF, як у картриджі
python3 -c "import os,sys; p=sys.argv[1]; n=os.path.getsize(sys.argv[2]); f=open(p,'ab'); f.write(b'\\xff'*max(0,n-os.path.getsize(p)))" "$OUT" "$TC_JP"
# 5. патч
mkdir -p "$ROOT/patches"
xdelta3 -e -9 -f -s "$TC_JP" "$OUT" "$ROOT/patches/tc_uk_v$V.xdelta"
python3 "$ROOT/tools/bps.py" make "$TC_JP" "$OUT" "$ROOT/patches/tc_uk_v$V.bps"
echo "Готово: $OUT, patches/tc_uk_v$V.{xdelta,bps}; не влізло підписів: $(grep -c LOST "$TMP/apply.log" || true)"
