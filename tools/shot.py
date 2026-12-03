import sys
from desmume.emulator import DeSmuME
rom, out, frames = sys.argv[1], sys.argv[2], int(sys.argv[3])
emu = DeSmuME()
emu.open(rom)
emu.volume_set(0)
taps = [int(x) for x in sys.argv[4:]]  # frames at which to tap A
from desmume.controls import Keys, keymask
for f in range(frames):
    if f in taps: emu.input.keypad_add_key(keymask(Keys.KEY_A))
    if f-6 in taps: emu.input.keypad_rm_key(keymask(Keys.KEY_A))
    emu.cycle(with_joystick=False)
emu.screenshot().save(out)
