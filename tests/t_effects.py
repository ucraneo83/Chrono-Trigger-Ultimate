"""Colours, brightness, light and pieces of the map in the scripts. No emulator, seconds.
In every script: no change of colours runs past the 256th, behind which the item bag lies (builds up to 9 lost items at the fall of Zeal).
In the original's rooms: these commands have the original's numbers, none is left out; what the DS only added is allowed."""
import sys,os;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from roms import *;import effects
rom=(R/os.environ.get('ROM','build/rooms.sfc')).read_bytes();at=lambda a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(rom[a:a+3],'little'));bad=0
def check(ok,t):
    global bad;bad+=not ok;print('PASS' if ok else 'FAIL',t)
j=at(0x56e5);EV=at(j+13)+0xc00;over=[];other=[];n=0;seen=set()
for r in [*ROOMS,*range(512,669)]:
    e=event_id(r) if r<512 else r
    if e in seen:continue
    seen.add(e);x=bytes(unlz(at(0x3cf9f0+3*e if r<512 else EV+3*(r-512)),rom));q=effects.over(x)
    if q:over.append((f'{r:X}' if r<512 else r,q))
    if r<512:
        n+=1
        for a,b,X,Y,p in effects.groups(x,snes_event(r)):
            if effects.screen(X,Y) and (r,p) not in effects.LEAVE or (r,p) in effects.TOO:other.append((f'{r:X}',[z.hex(' ') for z in X],[z.hex(' ') for z in Y]))
check(not over,f'colours: {len(seen)} scripts, none runs past the 256th {len(over)} {over[:4]}');check(not other,f'{n} scripts of the original: picture, colours, light and sounds are its own {len(other)} {other[:3]}')
songs=[]
for r in [*ROOMS,*range(512,669)]:
    for z in effects.commands(bytes(unlz(at(0x3cf9f0+3*event_id(r) if r<512 else EV+3*(r-512)),rom)))[0]:
        n=z[1] if z[0]==0xea else z[2] if z[0]==0xec and z[1] in(0x10,0x11,0x14,0x15) else 0
        if 0x53<=n<0x57:songs.append((f'{r:X}' if r<512 else r,z.hex(' ')))
check(not songs,f'songs: no script asks for the Arena\'s four pieces by a number that means another song on the DS {len(songs)} {songs[:3]}')
sys.exit(bad)
