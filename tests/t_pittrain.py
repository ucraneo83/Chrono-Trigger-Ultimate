"""The Arena's training against the DS's rules and tables (docs/ARENA.md): t_pittrain.py [n]
Every trial: a drawn monster and record, item and era picked with the pad, then the changes and the result are compared, then the return: news, values inside their limits."""
import sys,random,math,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import arena as pit
T=pit.tables();N=int(sys.argv[1]) if len(sys.argv)>1 else 200;s8=lambda v:v-256 if v>127 else v;s16=lambda v:v-65536 if v>32767 else v
form=lambda n:T['forms'][10*(n-1):10*n];base=lambda n:T['base'][10*(n-1):10*n]
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');w=e.w;e.field();u=lambda a:w[a]|w[a+1]<<8;rnd=random.Random(11);bad=[]
def put(a,v):w[a]=v&255;w[a+1]=v>>8&255
def check(c,*what):
    if not c:bad.append(what);print('BAD',*what,flush=True)
REC,ITEMS=0x101b2,0x101e1;w[0x1010b]=0;w[0x1010c]=1;w[0x1010e]=1;w[0x1010f]=0x1f;e.warp(667,0x10,0x0d,200);b=e.save()
screen=lambda:u(0x6100)!=0 and w[0x125]==0
got=collections.Counter();want=collections.Counter();var=collections.Counter()
def lists(k):
    p=T['lists'][2*k]|T['lists'][2*k+1]<<8;r=[]
    while T['lists'][p]:r.append(tuple(T['lists'][p:p+3]));p+=3
    return r
shots=set()
for t in range(N):
    e.load(b);f=rnd.randrange(1,50);F=form(f);st,el,home=F[3],F[2],F[9];item,era=rnd.randrange(8),rnd.randrange(5)
    wins=rnd.choice((0,4,5,14,15,29,30,60));lost=rnd.choice((0,4,5));trained=rnd.choice((0,14,15));tec=[0,0,0]
    kinds=[1,2,3,4];rnd.shuffle(kinds)
    for k in range(rnd.randrange(4)):tec[k]=kinds[k]
    hp=rnd.choice((0,500,65536-300,9000));ab=[rnd.choice((0,5,50,95,256-9)) for _ in range(8)]
    for a in range(REC,REC+27):w[a]=0
    w[REC]=f;put(REC+4,wins);w[REC+8]=lost;w[REC+9]=trained;put(REC+10,hp);w[REC+12:REC+20]=bytes(ab);w[REC+20:REC+23]=bytes(tec)
    for a in range(0x101d4,0x101df):w[a]=0
    w[ITEMS:ITEMS+8]=bytes([3]*8);w[0x1010c]|=8;w[0x1010d]=0;e.run(rnd.randrange(40));w[0x125]=4;w[0x117]|=0x40;e.run(110)
    e.tap('A',wait=26)
    for _ in range(item//2):e.tap('DOWN',wait=12)
    if item&1:e.tap('RIGHT',wait=12)
    e.tap('A',wait=26)
    for _ in range(abs(era-1)):e.tap('DOWN' if era<1 else 'UP',wait=12)       # the hand begins at the Present
    e.tap('A',wait=70);who=(t,f,'stage',st,'el',el,'item',item,'era',era)
    if not(w[ITEMS+item]==2 and w[REC+2]==2 and w[REC+26]==16*era+item):check(False,'not sent',who,list(w[ITEMS:ITEMS+8]),w[REC+2],hex(w[REC+26]));continue
    d=s16(u(REC+0x22));S,E,I=T['train'][9*st:9*st+9],T['train'][36+9*era:45+9*era],T['train'][81+9*item:90+9*item]
    lo=s8(S[0])+s8(E[0])+s8(I[0]);check(lo<=d<=lo+19,'HP',who,d,lo)
    for c in range(8):
        v=s8(w[REC+0x24+c]);m=s8(E[1+c])+s8(I[1+c])+(s8(S[1+c]) if c<7 else 0);check(m<=v<=m+(2 if c<7 else 0),'ability',c,who,v,m);var[v-m if c<7 else 'trust']+=1
    # chances of the results, in the DS's order
    extra=35 if item==7 else 0;p=[];left=1.0
    five=lambda q,l:T['evolve'][q+5*l+era]
    if st==0 and wins>=5:p.append((9,.30+extra/100,{five(0,el)}))
    if st==1 and wins>=15:p.append((9,.20+extra/100,{five(20,el)}))
    if st==2 and wins>=30:p.append((9,.20+extra/100,{T['evolve'][40+era]}))
    if st>=2 and (trained>=15 or lost>=5) and home==era:p.append((10,(.20 if st==2 else .10)+extra/100,{five(45,el)} if st==2 else {five(65,q) for q in range(4)}))
    if 1<=item<=4 and item not in tec:p.append((4,{0:.05,1:.35,2:.35,3:.50,4:.05}[era],None))
    if 1<=item<=4 and st<3 and item-1!=el:p.append((5+item-1,.15 if st==2 else .10,{T['affinity'][60*st+15*el+3*era+(item-1-(item-1>el))]}))
    G=lists(5*st+era);g=sum(q[0] for q in G)/100
    if G:p.append((11,g,None))
    r=w[REC+3];may={q[0] for q in p}|{3};check(r in may,'result',who,r,may)
    for k,c,nx in p:
        want[k]+=left*c;left*=1-c
        if r==k and nx is not None:check(w[REC+1] in nx,'next form',who,w[REC+1],nx)
    want[3]+=left;got[r]+=1
    if r==4:
        n=w[REC+23];place=n>>4;check(n&15==item and (tec[place]==0 or 0 not in tec),'new tech',who,hex(n),tec)
    if r==11:check(any((w[REC+24],w[REC+25])==q[1:] for q in G),'gift',who,w[REC+24:REC+26],G)
    check(w[REC+9]==trained+1,'trainings',who)
    # back after ten minutes
    now=e.save();d0=[s8(w[REC+0x24+c]) for c in range(8)];nf=w[REC+1] or f;gift=(w[REC+24],w[REC+25]);nt=w[REC+23]
    for a in range(0x101e9,0x101ec):w[a]=0                       # the time of its return
    e.run(60);w[0x125]=4;w[0x117]|=0x40;e.run(110)
    if r not in shots:shots.add(r);e.keep()
    B=base(nf) if r in(5,6,7,8,9,10) else base(f);h=max(1,min(9999,s16((hp+d&0xffff)+(B[0]|B[1]<<8)&0xffff)));check(u(0x66b0)==h,'HP shown',who,u(0x66b0),h)
    for c in range(8):
        v=(ab[c]+d0[c]+B[2+c])&255;v=0 if v>=0xc0 else min(v,99);check(w[0x66b2+c]==v,'ability shown',c,who,w[0x66b2+c],v)
    e.tap('B',wait=110)                                          # the record is written when one leaves
    check(w[REC]==(nf if 5<=r<=10 else f) and w[REC+2]==0,'form after',who,w[REC],nf)
    if r in(9,10):check(w[REC+8]==0 and w[REC+9]==0 and u(REC+6)==0,'counters cleared',who)
    if r==4:check(w[REC+20+(nt>>4)]==item,'tech learnt',who)
print('results',dict(got));print('expected',{k:round(v,1) for k,v in want.items()});print('chance parts',dict(var))
for k in set(got)|set(want):check(abs(got[k]-want[k])<3.5*math.sqrt(max(want[k],1))+1,'how often',k,got[k],round(want[k],1))
e.contact('t_pittrain',3);print('PASS' if not bad else 'FAIL',len(bad));sys.exit(bool(bad))
