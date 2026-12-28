"""The Arena of the Ages as played, by the hall's own script: t_hall.py [smidge 1-4]
Opening, choice of a smidge, starter's kit, first look, training (the clock put on), return, a prize match, the merchant."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
pick=int(sys.argv[1]) if len(sys.argv)>1 else 1
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');w=e.w;bad=[]
VAR=0x1010b;REC=0x101b2;ITEMS=0x101e1;u=lambda a:w[a]|w[a+1]<<8
def check(ok,what):
    print('ok  ' if ok else 'BAD ',what,flush=True)
    if not ok:bad.append(what);e.keep()
def at(o=1):return u(0x1800+2*o)/16,u(0x1880+2*o)/16
def screen():return bool(w[0x117]&0x40)
def go(x,y,first='x',tol=5):
    """walks to a place, trying the other way round when something is in the way"""
    for turn in range(6):
        for ax in ((first,'y' if first=='x' else 'x') if turn%2==0 else ('y' if first=='x' else 'x',first)):
            stuck=0
            for _ in range(500):
                p=at();d=(x-p[0]) if ax=='x' else (y-p[1])
                if abs(d)<=tol or stuck>6:break
                e.run(3,('RIGHT' if d>0 else 'LEFT') if ax=='x' else ('DOWN' if d>0 else 'UP'));q=at();stuck=stuck+1 if q==p else 0
        p=at()
        if abs(p[0]-x)<=tol and abs(p[1]-y)<=tol:break
        if turn>1:e.run(20,('DOWN','LEFT','DOWN','RIGHT')[turn%4])                 # around whoever stands there
    e.run(4)
def talk(until,most=90,key='A'):
    for i in range(most):
        if until():return True
        e.run(4,key);e.run(26)
    return until()
def beside(o,side):
    x,y=at(o)
    if side=='D':go(x,y+70,'y')
    dx,dy,face={'L':(-22,0,'RIGHT'),'R':(22,0,'LEFT'),'D':(0,20,'UP')}[side];go(x+dx,y+dy,'y' if side!='D' else 'x');e.run(6,face);e.run(6)
def quiet(n=40):
    """nobody speaks and the leader can walk"""
    x=at();e.run(8,'LEFT');e.run(2);y=at();e.run(8,'RIGHT');e.run(4);return x!=y
e.field()
for a in [*range(VAR,VAR+4),*range(REC,REC+27),*range(0x101d4,0x101df),*range(ITEMS,ITEMS+11)]:w[a]=0
w[VAR+3]=1;w[VAR+4]=0x06;e.warp(667,2,13,200);e.keep()
check(talk(lambda:w[VAR+1]&4,220),'opening runs to its end (var 0C = %02X)'%w[VAR+1]);e.run(60)
for _ in range(30):
    if quiet():break
    e.tap('A',wait=20)
MASTER=8
beside(MASTER,'L');e.keep();check(talk(lambda:at(16)[1]<330),'the smidges come in');e.run(60);talk(quiet,40);e.keep()
x,y=at(15+pick);go(x,at()[1]);go(x,300,'x');e.run(20,'DOWN');e.keep()
check(talk(lambda:w[VAR]==pick),f'smidge {pick} chosen (var 0B = {w[VAR]:02X})');e.keep()
check(talk(screen,90),'first look at its abilities');check(list(w[ITEMS:ITEMS+8])==[1]*8,f'starter kit {list(w[ITEMS:ITEMS+8])}');e.run(120);e.keep();e.tap('A',wait=60);e.keep();check(screen(),'training is not offered yet')
e.tap('B',wait=150);check(w[REC]==pick and not screen(),f'record begun with form {w[REC]}');talk(quiet,40);e.keep()
beside(MASTER,'L');check(talk(screen,20),'the stable screen');e.run(100)
for k in ('A','A'):e.tap(k,wait=60)                      # train, first item (Slops)
e.keep();e.tap('A',wait=90);check(w[ITEMS]==0 and w[REC+2]==2,f'sent to train: items {list(w[ITEMS:ITEMS+8])} state {w[REC+2]}')
hp=u(0x101d4);check(90<=hp<=109,f'HP change {hp} (Slops, the present: 90-109)');d=[x-256 if x>127 else x for x in w[0x101d6:0x101de]]
lim=[(4,6),(6,8),(2,4),(-6,-4),(-2,0),(3,5),(2,4),(0,0)];check(all(a<=x<=b for x,(a,b) in zip(d,lim)),f'changes {d} inside {lim}')
e.run(200);e.keep();talk(quiet,60);e.keep();check(w[VAR+1]&0x40,f'the script knows it is away (var 0C = {w[VAR+1]:02X})')
beside(MASTER,'L');e.tap('A',wait=80);e.keep();check(not screen(),'away: no screen');talk(quiet,20)
w[0x402]+=11;e.warp(0x1d0,16,16,200);e.warp(667,2,13,220);e.keep();r=talk(lambda:not w[VAR+1]&0x40 and quiet(),80);check(r and not w[VAR+1]&0xc0,f'it comes back after ten minutes (var 0C = {w[VAR+1]:02X})')
e.keep();beside(MASTER,'L');check(talk(screen,20),'stable screen with the result');e.run(110);e.keep()
e.tap('DOWN',wait=20);e.tap('A',wait=40);e.keep();e.tap('B',wait=120);check(w[REC+2]==0 and u(REC+10)==hp and w[REC+9]==1,f'kept: HP bonus {u(REC+10)}, trainings {w[REC+9]}, techs {list(w[REC+20:REC+23])}')
talk(quiet,40);BOSS=9;gold=u(0x2c53);w[0x2c53]=0xd0;w[0x2c54]=7;beside(BOSS,'D');e.keep()
ok=talk(screen,160);check(ok,f'the Pit (fee: {2000-u(0x2c53)} G)');check(2000-u(0x2c53)==100,'tier 1 costs 100 G');e.run(700);w[0x65b4]=1;w[0x65b5]=0
for i in range(200):
    if not screen():break
    e.run(30);e.run(4,'A')
check(not screen(),'battle over, back in the hall');e.run(100);e.keep();check(u(REC+4)+w[REC+8]==1,f'record: wins {u(REC+4)}, lost {w[REC+8]}, state {w[REC+2]}')
e.sheet=e.sheet[-6:];e.contact('t_hall',6);print('leader',at(),'boss',at(9));print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
