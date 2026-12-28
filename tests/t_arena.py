"""Every new enemy once: t_arena.py first count [names]. Needs the test ROM: build_rooms.py build/tree/Native36.sfc build/enemies.sfc --arena. Fight starts, the enemy acts, it can be beaten, the script goes on."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
L=[l.split(' ',3) for l in open(ROOT/'work'/'arena.txt',encoding='utf8').read().split('\n')];a,n=int(sys.argv[1]),int(sys.argv[2])
e=Emu(ROOT/'build'/'enemies.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;w[0x2830:0x2850]=bytes([255])*0x20;base=e.save();bad=[]
W=lambda x:w[x]|w[x+1]<<8
def alive():return [k for k in range(8) if w[0xaf0d+k]!=0xff and W(0x5fb0+0x80*k)]
pick=[q for q in L if q[1] in sys.argv[3:]] or L[a:a+n]
for room,ds,num,name in pick:
    e.load(base);w[0x1016e]=0
    for p in range(3):w[0x2603+0x50*p:0x2607+0x50*p]=(999).to_bytes(2,'little')*2
    for p in range(7):w[0x2612+0x50*p]=w[0x260f+0x50*p]=w[0x2632+0x50*p]=99        # level and accuracy
    for p in range(7):w[0x260b+0x50*p:0x2613+0x50*p]=bytes([99]*8);w[0x262f+0x50*p:0x2637+0x50*p]=bytes([99]*8)   # a strong party: Shadow Fire of the Crimson Shade kills beginners at one blow, and the fight is lost
    e.warp(int(room),8,11,0);started=False
    for i in range(26):
        e.run(12)
        if w[0xaf0d]==int(num,16) and 0<W(0x5e30)<=999:started=True;break
    if not started:bad.append((name,'no fight'));e.keep();print('FAIL',ds,name,'no fight',flush=True);continue
    e.run(80);hp=[W(0x5fb0+0x80*k) for k in alive()];xp=bytes(w[0x2621:0x2624]);hits=0;last=[W(0x5e30+0x80*p) for p in range(3)];e.keep()
    for i in range(30):
        e.run(16);now=[W(0x5e30+0x80*p) for p in range(3)];hits+=sum(x<y for x,y in zip(now,last));last=now
        for p in range(3):
            if now[p]<400:w[0x5e30+0x80*p:0x5e32+0x80*p]=(999).to_bytes(2,'little')
        if i==20:e.keep()
    for i in range(420):
        for k in alive():
            w[0x5fb0+0x80*k]=1;w[0x5fb1+0x80*k]=0
            if '--soft' in sys.argv:w[0x5fad+0x80*k+0x3e]=w[0x5fad+0x80*k+0x37]=1      # defence fields the enemies' own scripts raise
        for p in range(3):
            if W(0x5e30+0x80*p)<400:w[0x5e30+0x80*p:0x5e32+0x80*p]=(999).to_bytes(2,'little')     # last blows can fell the party
        if i<300:e.tap('A',wait=5)
        else:                                                              # strikes never hit a Jadewing (evasion 100, as on the DS): cast Lightning, Ice or Fire
            for p in range(3):w[0x5e34+0x80*p]=99
            for k,t in (('DOWN',6),('A',20),('DOWN',6),('DOWN',6),('A',16),('A',60),('B',6),('B',6)):e.tap(k,wait=t)
        if w[0x1016e]==1:break
    ok=w[0x1016e]==1
    if not ok:bad.append((name,'does not end'))
    print('ok  ' if ok else 'FAIL',ds,name,'HP',hp,'hits',hits,flush=True)
print('checked',len(pick),'problems',bad);e.contact(f'arena{a}',10)
