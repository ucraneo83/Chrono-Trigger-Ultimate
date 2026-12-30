"""The Extras as the DS has them, in the running game: the first menu with nine lines, Personal Data with its numbers, the Treasure Atlas by eras and places, and every text page against the DS's data.
Pictures to look at: work/shots/encyclo_*.png"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')];A=sys.argv[1:];sys.argv=['x']
from emu import *
import encyclopages as q,atlas,encyclo,pages
from pages import Page
rom=(R/(A[0] if A else 'build/rooms.sfc')).read_bytes();bad=[]
def check(ok,what,*more):
    print('PASS' if ok else 'FAIL',what,*more,flush=True)
    if not ok:bad.append(what)
# ---- without the emulator: what stands on the pages
row=lambda n:[Page(rom,n).row(y)[1:31].strip() for y in range(28)]
T=q.rooms.__doc__ and atlas.order()[0];n=0x1414;lost=[];gold=0
for era,name,L in T:
    for i in range(10**6):
        p=row(n) if n<0x1414+518 else ['']*28
        if not p[1].startswith(atlas.shown(name)+' '):break
        n+=1
        if p[1].split()[-1].split('/')[0]==p[1].split()[-1].split('/')[1]:break
    text=' '.join(' '.join(row(k)[17:25]) for k in range(max(0x1414,n-140),n));text=' '.join(text.split())
    for k in L:
        for t in atlas.SPOTS[k][1]:
            gold+=1
            if atlas.treasure(k,t) not in text:lost.append((name,k,atlas.treasure(k,t)))
check(n==0x1414+518,'all 518 room pictures stand under the DS\'s 73 places',n-0x1414);check(not [k for k in range(0x1414,n) if any('ummy' in t for t in row(k))],'no treasure is called Dummy');
import chests,events;from roms import ds_event,ds_room
off=[]                                                                                 # the money must be what the player really gets: twice what stands in the chest, or what the room's script pays
for k,(_,L_,_) in enumerate(atlas.SPOTS):
    M_=[atlas.treasure(k,t) for t in L_ if t[0]==3]
    if M_:
        r=atlas.PICTURE[k][1] if atlas.PICTURE[k][1]>531 else atlas.PICTURE[k][3];pay={2*((y[2]|y[3]<<8)&0x7fff) for _,y in chests.ds_chests(r) if y[3]&0x80};c,at=events.parse(ds_event(int.from_bytes(ds_room(r)[12:14],'little')),events.ds_len)[2:]
        S_=[c[p+1]|c[p+2]<<8 for p in at if c[p]==0xcd];pay|={*S_,sum(S_)}
        off+=[(k,hex(r),m,sorted(pay)) for m in M_ if int(m[:-2].replace(',','')) not in pay]
check([o[0] for o in off]==[213],'the money of the Atlas is what the player gets (picture 213, 100 G in room 1E6: not found in a chest or script, shown as the DS shows it)',off);check(not lost,f'all {gold} treasures of the DS are named with their place',lost[:12])
check([Page(rom,a).row(1).split('  ')[0].strip() for a in(0x110a,0x1133,0x1236,0x134d,0x13c1,0x13cf)]==[q.MENU[i]+(' - '+encyclo.KIND(1) if i==3 else '') for i in(0,6,5,3,7,2)],'sections carry the DS\'s names')
import re;off=[];Q=encyclo.order();name=lambda c:encyclo.one(encyclo.msg('item',encyclo.number(c)))
for k,c in enumerate(Q):
    p=row(0x1236+k);t=' '.join(p[5:25]);pay=tuple(int(m[1]) if (m:=re.search(w+r': (\d+) G',t)) else 0 for w in('Purchase','Sell'))
    if p[4]!=name(c) or p[1].split()[-1]!=f'{k+1}/{len(Q)}' or pay!=encyclo.prices(c):off.append((k,p[4],pay,encyclo.prices(c)))
check(len(Q)==259 and not off,'the 259 things of the DS in its order, prices only where a shop has them, half of it when sold',off[:6])
off=[t for t in range(1,117) if [' '.join(x.split()) for x in row(0x134c+t)[21:25] if ' MP ' in x]!=[f'{encyclo.HEROES[a]}: {encyclo.one(encyclo.msg("tech",b))} MP {c}' for a,b,c in encyclo.parts(t)]]
check(not off,'every tech names who takes part with which tech and what it costs him',off)
off=[]
for n in (*range(0x1133,0x1339),*range(0x134d,0x13c1),*range(0x13cf,0x161a)):
    p=row(n)
    if any(p[y] and len(p[y])>3 and p[y]==p[y+1] for y in range(27)) or any('ummy' in x for x in p):off.append(hex(n))
check(not off,'no page has a line twice or the word Dummy',off)
by={name(c):' '.join(row(0x1236+k)[5:25]) for k,c in enumerate(Q)};check('Snail Stop' in by['Spiced Jerky'] and 'Wonder Rock' in by['Lumicite Shard'] and 'Lost Sanctum' in by['Golden Sand'] and 'End of Time' in by['Gate Key']+by['Pendant']+by['Chrono Trigger']+by['Jetbike Key']+by['Seed'],'key items stand with their own places')
foe=[row(0x1140+k) for k in range(246)];check([k for k in range(246) if foe[k][6].endswith('BOSS')]==[*range(158,246)] and sum('???' in x for x in foe[225][6:20])==8,'bosses are marked, Lavos keeps his values to himself',foe[225][6])
# ---- in the game
e=Emu(R/(A[0] if A else 'build/rooms.sfc'),R/'work'/'extrasee.srm');w=e.w;S=(C.c_ubyte*0x20000).from_address(e.D.retro_get_memory_data(0));M=0x1fe00;W=lambda a:w[a]|w[a+1]<<8
def setall(v):
    for k in range(4,0x7b):S[M+k]=v
    S[0x1fe4]=0xff if v else 1;S[0x1fe5]=0x1f if v else 0
def vram():
    b=bytes(e.save());return b
def home():
    for _ in range(8):
        if W(0)==0:break
        e.tap('B',wait=24)
e.run(410);e.tap('START');e.run(170);setall(0xff);e.tap('X',wait=60);seen=[]
for i in range(9):e.keep();seen.append(W(2));e.tap('DOWN',wait=24)
check(seen==list(range(9)) and W(2)==0,'nine lines in the first menu',seen,W(2));e.contact('encyclo_menu',5)
e.tap('UP',wait=24);e.tap('A',wait=30);check(W(0)==0x14,'Personal Data opens');e.keep();home();check(W(2)==8,'B leads back to its line')
e.tap('UP',wait=24);e.tap('A',wait=30);check(W(0)==0x0e and W(6)==17,'Treasure Atlas: 17 world pages',W(6));eras=[]
for k in range(17):
    check(W(2)==k,f'world page {k+1}') if W(2)!=k else None;e.keep();e.tap('A',wait=30);first=W(2);E=[];p0=first
    for _ in range(140):
        E.append(W(2));e.tap('R',wait=16)
        if W(2)==first:break
    eras.append(E)
    if k in(0,16):
        for _ in range(3):e.keep();e.tap('RIGHT',wait=24)
    e.tap('B',wait=30);e.tap('RIGHT',wait=24)
AT=[0,0,0,1,1,1,1,2,2,2,2,3,3,4,5,6,7];per=[[atlas.shown(n) for er,n,_ in T if er==x] for x in range(8)]
names=[[row(0x1414+v)[1].rsplit(None,1)[0] for v in E] for E in eras];check(all(names[k]==per[AT[k]] for k in range(17)),'L and R go through the places of the era, in the DS\'s order',[(k,names[k]) for k in range(17) if names[k]!=per[AT[k]]][:2])
e.contact('encyclo_atlas',6)
# the marks: from the ROM's own table (as the code reads it) to the dots on the screen
import extras_tables_read as X
want=X.marks(rom);many=[v for v in range(518) if want[v]];check(sum(map(len,want))==493,'493 marks in the ROM',sum(map(len,want)));white=0;off=[]
E=X.era(rom);step=1 if 'all' in A else 6
for v in many[::step]:
    w[0]=0x12;w[1]=0;w[0x12]=0;w[0x1c]=0;w[0x1a]=AT.index(E[v]);w[0x1b]=0;w[2]=(v-1)&255;w[3]=(v-1>>8)&255;e.tap('RIGHT',wait=20);P=e.rgb()[2]
    if W(2)!=v:off.append((v,'page',W(2)));continue
    for x,y in want[v]:
        c=P[y+2][3*(x+2):3*(x+2)+3]
        if not(c[0]>200 and c[1]<40 and c[2]<40):off.append((v,x,y,tuple(c)))
    if v in many[:12*step:step]:e.keep()
check(not off,f'a red dot at every treasure of {len(many[::step])} rooms',off[:6]);e.contact('encyclo_marks',6);home()
for sec,pages_ in((8,(0,57,102,181,202,245)),(10,(0,55,95,176,215,256)),(12,(0,60,103))):
    for v in pages_:w[0]=sec;w[1]=0;w[0x12]=0;w[0x1c]=0;w[6]=w[7]=0xff;w[2]=(v-1)&255;w[3]=(v-1>>8)&255;e.tap('RIGHT',wait=34);e.keep()
e.contact('encyclo_pages',6)
print('FAIL' if bad else 'PASS',bad);sys.exit(bool(bad))
