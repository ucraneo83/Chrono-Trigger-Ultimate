"""DS room 629: walk into the first fight, win it (enemies set to 1 HP), be back in the same room, open and close the menu."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;bad=0
def check(ok,text):
    global bad;bad+=not ok;print('PASS' if ok else 'FAIL',text,flush=True)
W=lambda a:w[a]|w[a+1]<<8
gold=lambda:int.from_bytes(bytes(w[0x2c53:0x2c56]),'little')
party=[W(0x2603+0x50*i) for i in range(3)]
fighting=lambda:0<W(0x5e30)<=999 and 0<W(0x5eb0)<=999 and 0<W(0x5f30)<=999
foes=lambda:{k:W(0x5fb0+0x80*k) for k in range(8) if 1<W(0x5fb0+0x80*k)<5000}
def dark(rows):return sum(not any(r) for r in rows[16:200])
e.warp(629,5,62,170);g=gold();start=fighting();fight=False
for k in ['UP']*6+['RIGHT']*5+['UP']*30:
    e.run(18,k,'B')
    if fighting():fight=True;break
e.run(120);f=foes();check(not start and fight and len(f)==3,f'fight starts, party HP {[W(0x5e30+0x80*i) for i in range(3)]}, enemies {f}');e.keep()
for i in range(130):
    for k in foes():w[0x5fb0+0x80*k]=1;w[0x5fb1+0x80*k]=0
    e.tap('A',wait=14)
    if gold()!=g:break
e.run(30);e.keep()
for _ in range(20):e.tap('A',wait=16)
e.run(90);check(gold()>g,f'fight won, gold {g} -> {gold()}');check(e.room()==0x1c0 and w[0x1016f]==117,'back in room 629');e.keep();a=e.rgb()[2]
e.tap('X',wait=150);m=e.rgb()[2];e.keep();opened=sum(x!=y for x,y in zip(a,m))>150 and sum(len(set(zip(r[0::3],r[1::3],r[2::3]))) for r in m)<.8*sum(len(set(zip(r[0::3],r[1::3],r[2::3]))) for r in a)
check(opened,'menu is on screen')
for _ in range(2):e.tap('B',wait=100)
e.run(60);b=e.rgb()[2];e.keep();check(e.room()==0x1c0 and w[0x1016f]==117 and dark(b)<=dark(a),'menu closed, room 629 drawn again')
e.run(40,'DOWN');e.keep();e.contact('battle',3);sys.exit(bad)
