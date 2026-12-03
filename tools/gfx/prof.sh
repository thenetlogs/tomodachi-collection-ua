#!/bin/bash
# usage: prof.sh rom outprefix
export SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy
S="900:touch=128;148,1010:touch=128;174,1160:touch=100;148,1310:touch=128;148,1450:touch=128;148,1610:touch=128;148,1770:touch=128;148,1900:touch=55;90,1920:touch=105;139,1940:touch=55;75,1960:touch=105;75,1980:touch=105;107,2000:touch=73;107,2030:touch=128;172,2210:touch=128;148,2400:touch=128;148,2560:touch=128;148,2710:touch=79;102,2860:touch=75;181,3000:shot"
timeout 900 python3 /home/user/tc/tools/tour.py $1 $2 "$S" >/dev/null 2>&1
