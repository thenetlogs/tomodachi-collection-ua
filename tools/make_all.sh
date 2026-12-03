#!/bin/bash
# usage: make_all.sh VER   (e.g. 0.9) -> work/uk_vVER.nds + patches/tc_uk_vVER.xdelta
set -e
V=$1; T=/home/user/tc
cd $T/work
python3 ../tools/build.py en.nds ../tr/all.json /tmp/claude-0/s1.nds ../font
python3 ../tools/kbd.py /tmp/claude-0/s1.nds /tmp/claude-0/s2.nds
cd $T/gfx
python3 apply.py /tmp/claude-0/s2.nds /tmp/claude-0/s3.nds > /tmp/claude-0/apply.log
python3 mapsigns.py /tmp/claude-0/s3.nds /tmp/claude-0/s4.nds > /tmp/claude-0/map.log
python3 bgjobs.py /tmp/claude-0/s4.nds /tmp/claude-0/s5.nds > /tmp/claude-0/bg.log
SPEC=spec_ban python3 apply.py /tmp/claude-0/s5.nds $T/work/uk_v$V.nds > /tmp/claude-0/ban.log
cd $T/work
# Ukrainian speech lines for the synthesizer (katakana), generated from all.json
# needs: pip install marisa-trie num2words; pip install --no-deps ukrainian-word-stress  (fallback: translation/speech.json)
python3 /mnt/project-files/tomodachi/tools/tts/gen_speech.py /mnt/project-files/tomodachi/dump_en_jp.json ../tr/all.json /tmp/claude-0/speech.json || cp /mnt/project-files/tomodachi/translation/speech.json /tmp/claude-0/speech.json
python3 /mnt/project-files/tomodachi/tools/tts/speech_patch.py uk_v$V.nds /tmp/claude-0/speech.json uk_v$V.nds
python3 /mnt/project-files/tomodachi/tools/tts/hook/apply_hook.py uk_v$V.nds uk_v$V.nds   # Cyrillic names/songs -> katakana reading
xdelta3 -e -9 -f -s jp.nds uk_v$V.nds /mnt/project-files/tomodachi/patches/tc_uk_v$V.xdelta
rm -f /tmp/claude-0/s1.nds /tmp/claude-0/s2.nds /tmp/claude-0/s3.nds /tmp/claude-0/s4.nds /tmp/claude-0/s5.nds
grep -c LOST /tmp/claude-0/apply.log || true
