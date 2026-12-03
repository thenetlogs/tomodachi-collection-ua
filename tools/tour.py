"""Headless run with scripted input. usage: tour.py rom outprefix script
script: comma list of FRAME:ACTION, ACTION = A|B|START|UP|DOWN|LEFT|RIGHT|shot|touch=x;y"""
import sys
from desmume.emulator import DeSmuME
from desmume.controls import Keys, keymask
rom, pre, script = sys.argv[1], sys.argv[2], sys.argv[3]
ev = {}
for item in script.split(','):
    f, a = item.split(':'); ev.setdefault(int(f), []).append(a)
emu = DeSmuME(); emu.open(rom); emu.volume_set(0)
K = {'A':Keys.KEY_A,'B':Keys.KEY_B,'START':Keys.KEY_START,'UP':Keys.KEY_UP,'DOWN':Keys.KEY_DOWN,'LEFT':Keys.KEY_LEFT,'RIGHT':Keys.KEY_RIGHT}
release = {}; n = 0; last = max(ev)
for f in range(last + 1):
    for a in ev.get(f, []):
        if a in K: emu.input.keypad_add_key(keymask(K[a])); release.setdefault(f + 6, []).append(('k', a))
        elif a.startswith('touch='):
            x, y = map(int, a[6:].split(';')); emu.input.touch_set_pos(x, y); release.setdefault(f + 6, []).append(('t', None))
        elif a == 'shot':
            emu.screenshot().save(f'{pre}_{n:02d}.png'); n += 1
    for kind, a in release.pop(f, []):
        if kind == 'k': emu.input.keypad_rm_key(keymask(K[a]))
        else: emu.input.touch_release()
    emu.cycle(with_joystick=False)
