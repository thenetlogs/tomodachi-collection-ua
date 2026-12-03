"""rec2.py OUT.wav FRAMES [line47|-] [nick surname name readings|-]"""
import os,sys
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'
from desmume.emulator import DeSmuME
import say_poke
out,fr=sys.argv[1],int(sys.argv[2]); line=sys.argv[3] if len(sys.argv)>3 else '-'
rd=sys.argv[4:7] if len(sys.argv)>6 else None
e=DeSmuME(); e.open('/home/user/tc/at/base.nds'); e.volume_set(100); e.savestate.load_file('/home/user/tc/at/st/m1.st')
if line!='-': say_poke.poke(e,line)
if rd:
    for a,t in zip((0x2391e84,0x2391ed6,0x2391f28),rd):
        b=t.encode('utf-16le')+b'\0'*24
        for i,x in enumerate(b): e.memory.write_byte(a+i,x)
def cb(addr,size):
    R=e.memory.register_arm9; p=R[0]
    print('TTS<-', bytes(e.memory.unsigned[p:p+300]).split(b'\0')[0].decode('shift_jis','replace'))
e.memory.register_exec(0x2084830,cb,4)
e.lib._Z9WAV_BeginPKc7WAVMode(out.encode(),0)
e.input.touch_set_pos(66,52)
for _ in range(6): e.cycle(with_joystick=False)
e.input.touch_release()
for _ in range(fr): e.cycle(with_joystick=False)
e.lib._Z7WAV_Endv()
