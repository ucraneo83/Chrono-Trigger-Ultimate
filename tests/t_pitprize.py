"""The end of the Arena's battles against the DS's rules: wins, wins in a row, losses, trust, prize lists, special opponents, what lands in the bag: t_pitprize.py [battles]"""
import sys,random,math,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import arena as pit
T=pit.tables();N=int(sys.argv[1]) if len(sys.argv)>1 else 80;form=lambda n:T['forms'][10*(n-1):10*n];base=lambda n:T['base'][10*(n-1):10*n]
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');w=e.w;e.field();u=lambda a:w[a]|w[a+1]<<8;rnd=random.Random(5);bad=[];s8=lambda v:v-256 if v>127 else v
def put(a,v):w[a]=v&255;w[a+1]=v>>8&255
def check(c,*what):
    if not c:bad.append(what);print('BAD',*what,flush=True)
REC,ITEMS,FT=0x101b2,0x101e1,0x6580;w[0x1010b]=0;w[0x1010c]=1;w[0x1010e]=1;e.warp(667,0x10,0x0d,200);b=e.save();got=collections.Counter()
def lists(k):
    p=T['lists'][2*k]|T['lists'][2*k+1]<<8;r=[]
    while T['lists'][p]:r.append(tuple(T['lists'][p:p+3]));p+=3
    return r
def bag():return {w[0x2400+i]:w[0x2500+i] for i in range(256) if w[0x2400+i] and w[0x2500+i]}
row=0
for t in range(N):
    e.load(b);f=rnd.randrange(1,50);st=form(f)[3];tier=rnd.randrange(3);win=rnd.random()<.6;row=rnd.choice((0,2,9));wins=rnd.choice((0,254,998,999));lost=rnd.choice((0,4,255))
    for a in range(REC,REC+27):w[a]=0
    w[REC]=f;put(REC+4,wins);put(REC+6,row);w[REC+8]=lost;w[REC+20]=1;w[REC+19]=rnd.choice((0,3));tr=w[REC+19]
    for a in range(0x101d4,0x101df):w[a]=0
    w[ITEMS:ITEMS+8]=bytes(8);w[0x1010c]|=8;w[0x1010d]=tier;e.run(rnd.randrange(50));old=bag();w[0x125]=6;w[0x117]|=0x40
    for i in range(1500):
        e.run(1,*(('A',) if i%8<4 else ()))
        if u(FT+0x18)>4 and w[0x79]==0 and i>60:break
    foe=w[FT+0x30];k=0x30 if win else 0;put(FT+k+4,1);w[FT+k+10]=0;put(FT+0x30-k+0x18,u(FT+0x30-k+0x1a))
    for i in range(1500):                                       # the one with one HP falls: its gauge stays empty
        e.run(4);w[FT+k+0x18]=w[FT+k+0x19]=0
        if u(FT+k+4)==0:break
        if w[0x79]==0:put(FT+0x30-k+0x18,u(FT+0x30-k+0x1a))
    won=win                                                   # the one with one HP falls
    for i in range(300):
        if u(0x6100)==0 or w[0x25]==0 and i>40:break
        e.run(12);e.run(3,'A')
    for i in range(60):
        e.run(10)
        if bytes(w[REC+2:REC+3])!=b'\0':break
    e.run(60);who=(t,'form',f,'stage',st,'tier',tier,'foe',foe,'won' if won else 'lost')
    check(w[REC+2]==(12 if won else 13),'state',who,w[REC+2])
    check(u(REC+4)==(min(999,wins+1) if won else wins),'wins',who,wins,u(REC+4));check(u(REC+6)==((row+1) if won and foe<0x32 else 0)        # a special opponent starts the row anew
   ,'in a row',who,row,u(REC+6));check(w[REC+8]==(lost if won else min(255,lost+1)),'losses',who,lost,w[REC+8])
    d=s8(w[0x101dd]);want=s8(T['trust'][(4 if won else 0)+st]);check(d==want,'trust',who,d,want)
    L=lists(20+tier if won and foe<0x32 else 26 if won else 27) if True else [];now=bag();new={i:now.get(i,0)-old.get(i,0) for i in set(now)|set(old) if now.get(i,0)!=old.get(i,0)};tn=[w[ITEMS+i] for i in range(8)]
    prize=(next(iter(new)),0) if new else (next((i for i in range(8) if tn[i]),None),1)
    ok=any(prize==q[1:] for q in L) and sum(new.values())+sum(tn)==1;got[(tier if foe<0x32 else 'master') if won else 'lost',prize]+=1
    check(ok,'prize',who,new,tn,L)
for k in sorted(got,key=str):print(k,got[k],end='; ')
print();print('PASS' if not bad else 'FAIL',len(bad));sys.exit(bool(bad))
