"""The three Shades that close the parts of the Dimensional Vortex, as played: walk in, talk, win the fight, and the scene must go on to the world map.
(The DS's scripts wait there until the Shade stands where the first hero is; with a wrong object number that never came true.)  t_shades.py [rom]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
e=Emu(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc'),R/'work'/'seed08.srm');e.field();w=e.w;W=lambda a:w[a]|w[a+1]<<8;bad=0
w[0x2830:0x2850]=bytes([255])*0x20
for p in range(7):
    w[0x2603+0x50*p:0x260b+0x50*p]=(999).to_bytes(2,'little')*2+(99).to_bytes(2,'little')*2
    w[0x2612+0x50*p]=w[0x260f+0x50*p]=w[0x2632+0x50*p]=99
b=e.save()
for room,x,y,shade,to in ((645,42,60,0xfd,0x1f6),(646,24,19,0xfc,0x1f0),(647,24,12,0xfe,0x1f2)):
    e.load(b);e.warp(room,x,y,170);fight=won=None
    for i in range(420):
        foes=[k for k in range(8) if w[0xaf0d+k]!=0xff] if w[0xaf0d]==shade and 0<W(0x5e30)<=999 else []
        if foes and fight is None:fight=i
        if fight is None:
            if i<25:e.run(8,'UP')
            e.tap('A',wait=16)
        elif won is None:
            for k in foes:
                if 1<W(0x5fb0+0x80*k)<65000:w[0x5fb0+0x80*k]=1;w[0x5fb1+0x80*k]=0
            for p in range(3):
                if 0<W(0x5e30+0x80*p)<700:w[0x5e30+0x80*p:0x5e32+0x80*p]=(999).to_bytes(2,'little')
                w[0x5e34+0x80*p]=99
            if i-fight<14:e.tap('A',wait=16)
            else:
                for k,t in (('DOWN',6),('A',20),('DOWN',6),('DOWN',6),('A',16),('A',60),('B',6),('B',6)):e.tap(k,wait=t)
            if foes and all(W(0x5fb0+0x80*k)==0 for k in foes):won=i;e.keep()
        else:e.tap('A',wait=16)
        if e.room()!=0x1c0:break
    e.keep();ok=fight is not None and won is not None and e.room()==to;bad+=not ok
    print('PASS' if ok else 'FAIL',f'room {room}: fight at step {fight}, won at {won}, step {i} in room {e.room():X}, should be {to:X}',flush=True)
e.contact('shades',4);sys.exit(bad)
