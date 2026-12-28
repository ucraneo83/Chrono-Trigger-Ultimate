"""The Arena's battle rules, turn by turn, against the DS's formulas and tables (docs/ARENA.md): t_pitrules.py [turns] [entries]
Part 1: turns with drawn abilities, items, states: damage, healing, chances, elements, states, counters, items used up, gauges.
Part 2: many battles entered: the opponent, its grade, values and habits, for every stage and tier."""
import sys,random,math,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import arena as pit
T=pit.tables();N=int(sys.argv[1]) if len(sys.argv)>1 else 240;M=int(sys.argv[2]) if len(sys.argv)>2 else 160
form=lambda n:T['forms'][10*(n-1):10*n];base=lambda n:T['base'][10*(n-1):10*n];tech=lambda k:T['techs'][3*k:3*k+3]
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');w=e.w;e.field();u=lambda a:w[a]|w[a+1]<<8;rnd=random.Random(7);bad=[]
def put(a,v):w[a]=v&255;w[a+1]=v>>8
def check(c,*what):
    if not c:bad.append(what);print('BAD',*what,flush=True)
w[0x1010b]=0;w[0x1010c]=1;w[0x1010e]=1;e.warp(667,0x10,0x0d,200);b=e.save();FT=0x6580;SZ=0x30
def enter(f,tier,row=0,wait=0,known=(1,2,3)):
    e.load(b);w[0x101b2]=f;w[0x1010c]|=8;w[0x1010d]=tier
    for k,v in enumerate(known):w[0x101c6+k]=v
    put(0x101b8,row)                                             # wins in a row
    e.run(wait);w[0x125]=6;w[0x117]|=0x40
def begin():
    for i in range(1500):
        e.run(1,*(('A',) if i%8<4 else ()))
        if u(FT+0x18)>4 and w[0x79]==0 and i>60:return
    raise SystemExit('no battle')
def snap(k):a=FT+SZ*k;return bytes(w[a:a+SZ])
hits=collections.Counter()
enter(20,0);begin()
for turn in range(N):
    if turn%40==39:                                             # another pair of monsters
        enter(rnd.randrange(1,50),rnd.randrange(3),0,rnd.randrange(60));begin()
    side=rnd.randrange(2)
    for k in (0,1):
        a=FT+SZ*k;put(a+4,60000);put(a+6,rnd.choice((1500,5000,9999)));w[a+2]=rnd.randrange(4);w[a+3]=rnd.randrange(16)
        for i in range(8):w[a+8+i]=rnd.randrange(5,100)
        s=[rnd.randrange(0,4) if rnd.random()<.3 else 0 for _ in range(3)];w[a+0x11:a+0x14]=bytes(s);w[a+0x10]=(s[0]>0)|(s[1]>0)<<1|(s[2]>0)<<2
        fx=rnd.choice((0,0,0,2,3,4));w[a+0x14]=fx;w[a+0x15]=rnd.randrange(1,5) if fx else 0;w[a+0x16]=rnd.randrange(9)
    put(FT+SZ*side+0x18,u(FT+SZ*side+0x1a));put(FT+SZ*(1-side)+0x18,0);act0=[snap(0),snap(1)];w[0x74]=w[0x73]=200                          # the house does not pick another item meanwhile
    for i in range(80):
        p=[snap(0),snap(1)];e.run(1)
        if w[0x79]:break
    else:raise SystemExit('nobody acts')
    side=w[0x51]
    act,dmg,miss,crit,used,heal,item=w[0x52],u(0x54),w[0x56],w[0x57],w[0x58],w[0x7a],w[0x59];me,you=p[side],p[1-side]
    ab,st=me[8:16],me[0x10];held=me[0x16];ev=0 if you[0x10]&1 else you[10];acc=0 if st&1 else ab[4];strength=ab[0]+(5 if me[0x14]==2 else 0)
    for i in range(1500):
        e.run(1)
        if not w[0x79]:break
    q=[snap(0),snap(1)];a,o=q[side],q[1-side];who=(turn,side,held,act)
    c=60+ab[7]//3
    if held<8 and not st&2:hits['use']+=used>0;hits['use want']+=min(c,100)/100;hits['use n']+=1
    else:check(not used,'used without an item',who)
    if side==0 or w[0x74]>150:check((a[0x16]==8)==(held==8 or used>0),'item left',who,a[0x16])      # (the house may have picked a new one at once)
    kind=held-1 if used and 1<=held<=4 else None;knows=kind is not None and me[3]>>kind&1
    if used and held in(0,5,6,7):
        check(act==6,'item for itself',who)
        if held==0:
            want=(me[6]|me[7]<<8)*(100+ab[7])//1000;check(heal and dmg==want,'healing',who,dmg,want)
    elif knows:check(act==2+kind,'tech',who,kind)
    else:check(act in(0,1) and not(used and act==1),'strike',who)
    if act!=6:
        hits['hit']+=not miss;hits['hit want']+=((1000-4*ev)//10)/100;hits['hit n']+=1
        if not miss:
            if not(used and not knows):hits['crit']+=crit;hits['crit want']+=min(acc,100)/100;hits['crit n']+=1
            z=0 if not crit else 2 if me[0x14]==4 else 1
            def shield(v):return max(1,v*2//3 if you[0x14]==3 else v)
            if knows:
                cl=tech(form(me[0])[5+kind])[2];S=set()
                for r in range(10*cl,10*cl+21):
                    v=(r*ab[5]*(200-you[8+3])<<z)//1000
                    if me[2]==kind:v*=2
                    if you[2]==kind:v//=2
                    S.add(shield(v))
            else:S={shield((r*strength*(200-you[8+6])<<z)//1000) for r in range(60,81)}
            check(dmg in S,'damage',who,dmg,min(S),max(S),'crit',crit)
            check(u(FT+SZ*(1-side)+4)==max(0,(you[4]|you[5]<<8)-dmg),'HP',who)
            state=tech(form(me[0])[5+kind] if knows else form(me[0])[4])[1];want=bytearray(you[0x11:0x14])
            if state:want[state-1]=3;hits['state']+=1
            check(o[0x11:0x14]==bytes(want) and o[0x10]==(want[0]>0)|(want[1]>0)<<1|(want[2]>0)<<2,'states of the other',who,state,o[0x10:0x14].hex(),bytes(want).hex())
        else:check(o[4:8]==you[4:8] and o[0x10:0x14]==you[0x10:0x14],'a miss does nothing',who)
    want=[max(0,v-1) for v in me[0x11:0x14]];check(list(a[0x11:0x14])==want and a[0x10]==(want[0]>0)|(want[1]>0)<<1|(want[2]>0)<<2,'own states',who,a[0x10:0x14].hex(),want)
    fx,t=me[0x14],me[0x15]
    if act==6 and held in(5,6,7):fx,t={5:(2,7),6:(3,4),7:(4,3)}[held]
    t=max(0,t-1);fx=fx if t else 0;check((a[0x14],a[0x15])==(fx,t),'effects',who,(a[0x14],a[0x15]),(fx,t))
print('turns',N,{k:round(v,1) for k,v in hits.items()})
for k in('use','hit','crit'):
    n=hits[k+' n'];check(abs(hits[k]-hits[k+' want'])<3.5*math.sqrt(n)/2+1,'chance',k,hits[k],hits[k+' want'],n)
seen=collections.Counter();needs,odds=(3,3,5,5),(75,60,60,50);master=((0x32,),(0x33,0x34),(0x35,0x36),(0x37,));ms=collections.Counter()
stages={s:[n for n in range(1,50) if form(n)[3]==s] for s in range(4)}
for k in range(M):
    s,tier=k%4,k//4%3;f=rnd.choice(stages[s]);row=rnd.choice((0,needs[s]-1,needs[s],9));enter(f,tier,row,rnd.randrange(50))
    for i in range(400):
        e.run(1)
        if w[FT+SZ+3]==15 and w[FT+SZ]:break
    e.run(4);foe=w[FT+SZ];o=snap(1);L=T['foes'];p=L[4*tier+s];common=set(L[p+1:p+1+L[p]]);special=foe in master[s]
    check(foe in common or (special and row>=needs[s]),'opponent',(s,tier,row),foe,sorted(common))
    if row>=needs[s]:ms[s]+=special;seen[s]+=1
    g0,g1,r0,r1=T['tiers'][4*(7*s+(6 if special else tier)):][:4];ok=False
    for g in range(g0,g1+1):
        G=T['grades'][10*g:10*g+10];B=base(foe);hp=(G[0]|G[1]<<8)+(B[0]|B[1]<<8)&0xffff;v=[G[2+c]+B[2+c]&255 for c in range(8)]        # lower grades take away
        if (o[4]|o[5]<<8)==hp==(o[6]|o[7]<<8) and list(o[8:16])==v:ok=True;seen['grade',s,tier,g]+=1
    check(ok,'values of the opponent',(s,tier,foe),o[4:16].hex(),(g0,g1));check(r0<=o[0x17]<=r1,'habits',(s,tier,foe),o[0x17],(r0,r1))
    check(o[2]==form(foe)[2],'element',foe);check((o[0x1a]|o[0x1b]<<8)==444+2280//(1+o[9]),'gauge limit',foe)
print('entries',M,'masters after enough wins in a row',{s:(ms[s],seen[s],odds[s]) for s in range(4)},'grades met',sorted(k[1:] for k in seen if isinstance(k,tuple)))
for s in range(4):
    if seen[s]:check(abs(ms[s]-seen[s]*odds[s]/100)<3.5*math.sqrt(seen[s])/2+1,'masters',s,ms[s],seen[s])
print('PASS' if not bad else 'FAIL',len(bad));sys.exit(bool(bad))
