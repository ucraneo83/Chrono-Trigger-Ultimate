"""The DS's descriptions, results, places, chapters and chest messages in their windows (pictures to be looked at). Checked by itself: the chests open, the fight comes and is won with messages, every place on the maps is reached."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;b=e.save();W=lambda a:w[a]|w[a+1]<<8;bad=[]
def check(ok,t):
    print('PASS' if ok else 'FAIL',t,flush=True)
    if not ok:bad.append(t)
bag=[0x06,0x0c,0x25,0x36,0x4f,0x56,0x3a,0x2b,0x7c,0x95,0xbd,0xc8,0xca,0xd6,0xdc,0xe0,0xf1,0xf4]
for i in range(256):w[0x2400+i]=bag[i] if i<len(bag) else 0;w[0x2500+i]=2 if i<len(bag) else 0
e.tap('X',wait=80);e.tap('RIGHT',wait=40);e.tap('A',wait=60);e.tap('A',wait=30)
for i in range(len(bag)):
    e.run(26)
    if i%2==0 or i>12:e.keep()
    e.tap('DOWN',wait=8)
e.load(b)
for c in range(3):w[0x2830+c]=8;w[0x2837+c]=0xff
e.tap('X',wait=80);e.tap('RIGHT',wait=30);e.tap('RIGHT',wait=30);e.tap('A',wait=60);e.tap('A',wait=60);e.keep();e.tap('DOWN',wait=50);e.keep()
e.load(b);e.tap('X',wait=80)
for _ in range(5):e.tap('RIGHT',wait=22)
e.tap('A',wait=70);e.keep()
e.contact('misc_menu',6)
import chests
for r,k in ((605,322),(546,281),(546,281)):
    x,y=[c for q,c in chests.ds_chests(r) if q==k][0][:2]
    for dx,dy,f in ((0,1,'UP'),(0,-1,'DOWN'),(-1,0,'RIGHT'),(1,0,'LEFT')):
        e.load(b);e.warp(r,x+dx,y+dy,170);s=bytes(w[0x10001:0x10030]);e.run(3,f);e.tap('A',wait=110)
        if bytes(w[0x10001:0x10030])!=s:e.keep();check(w[0x126],f'chest {k} of room {r}: open, with its message');break
    else:check(False,f'chest {k} of room {r}: does not open')
e.tap('A',wait=40);e.tap('A',wait=110);e.keep()
e.load(b);e.warp(629,5,62,170)
for k in ['UP']*6+['RIGHT']*5+['UP']*30:
    e.run(18,k,'B')
    if 0<W(0x5e30)<=999 and 0<W(0x5eb0)<=999 and 0<W(0x5f30)<=999:break
e.run(150);seen=[];won=0;check(0<W(0x5e30)<=999 and 0<W(0x5eb0)<=999,'the fight of room 629 begins')
for i in range(420):
    for q in range(3):w[0x5e30+0x80*q:0x5e34+0x80*q]=(999).to_bytes(2,'little')*2
    alive=[q for q in range(8) if 1<=W(0x5fb0+0x80*q)<5000]
    for q in alive:w[0x5fb0+0x80*q]=1;w[0x5fb1+0x80*q]=0
    if W(0x5fb0)|W(0x5fb0+0x80)|W(0x5fb0+0x180) and not won:e.tap('A',wait=12);continue
    won+=1;e.run(8)
    if won%7==0:e.tap('A',wait=1)
    if won%7==5:
        z=b''.join(e.rgb()[2][10:26])
        if z not in seen:seen.append(z);e.keep()
    if won>110:break
check(won>110 and len(seen)>=2,f'it is won, {len(seen)} messages')
e.sheet=e.sheet[:14]
import worlds
for n,want in ((0,(6,7,3)),(1,(24,25)),(3,(52,54)),(2,(38,)),(4,(66,))):
    E=worlds.tables(dsfile('EventTable',n),8)[0] if 'dsfile' in globals() else worlds.tables(worlds.dsfile('EventTable',n),8)[0]
    for x in E:
        if x[2] in want:
            want=tuple(k for k in want if k!=x[2]);e.load(b);w[0x10000]=0xd4
            for i in range(0x100,0x120):w[0x10000+i]=0xff
            e.warp(0x1f0+n,2*x[0]+2*(n in(2,6)),2*x[1]+2*(n in(2,6)),260);e.keep();check(e.room()==0x1f0+n,f'map {n}: place {x[2]}')
    check(not want,f'map {n}: all its places are in the table')
e.contact('misc_play',6);sys.exit(bool(bad))
