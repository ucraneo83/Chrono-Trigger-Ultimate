"""Fights in the converted DS rooms, with the enemies the DS script places there: t_foes.py room ...
Stands next to each enemy in turn until a fight starts, photographs it, wins, and compares the gold with the DS reward table.
Look at the picture (work/shots/fights.png): mixed-up tiles mean two enemies share sprite memory (slots.py)."""
import sys,random;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from roms import *
import slots,foes,events
from emu import *
if len(sys.argv)<2:sys.exit(__doc__)
A=arm9();NUM=foes.numbers();BACK={v:k for k,v in NUM.items() if k>250};gold_of=lambda n:int.from_bytes(A[foes.REWARDS+10*BACK.get(n,n)+2:][:2],'little')
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;w[0x2830:0x2850]=bytes([255])*0x20;base=e.save();bad=[];none=[]
W=lambda a:w[a]|w[a+1]<<8
gold=lambda:int.from_bytes(bytes(w[0x2c53:0x2c56]),'little')
fighting=lambda:0<W(0x5e30)<=999 and 0<W(0x5eb0)<=999 and 0<W(0x5f30)<=999
def heal():
    for p in range(3):
        if W(0x5e30+0x80*p)<700:w[0x5e30+0x80*p:0x5e34+0x80*p]=(999).to_bytes(2,'little')*2
DOOR={int(a.split(':')[0]):tuple(map(int,a.split(':')[1:])) for a in open(ROOT/'work'/'entall.txt').read().split()}
def areas(r):
    """middles of the places where the script starts something: x >= a, x <= b, y >= c, y <= d in a row, in any order"""
    n,ptr,c,at=events.parse(ds_event(int.from_bytes(ds_room(r)[12:14],'little')),events.ds_len);out=[];box={}
    for p in sorted(at):
        if c[p]==0x12 and c[p+1] in(0x0b,0x0c) and c[p+3] in(2,3,4,5):box[c[p+1],'min' if c[p+3] in(2,4) else 'max']=c[p+2]
        elif box:
            if len(box)==4:out.append(((box[11,'min']+box[11,'max'])//2,(box[12,'min']+box[12,'max'])//2))
            box={}
    return out
for r in map(int,sys.argv[1:]):
    spots=[l for l in slots.loads(ds_event(int.from_bytes(ds_room(r)[12:14],'little'))) if l[4] is not None];hit=False;seen=set()
    tries=[(a,45) for a in areas(r)]+[((l[4],l[5]+1),45) for l in spots]+[(DOOR[r],70)]*(r in DOOR)
    for (x,y),steps in tries:
        if hit or (x,y) in seen or len(seen)>6 or not 0<y<63:continue
        seen.add((x,y));e.load(base);e.warp(r,x,y,170);random.seed(r)
        for p in range(7):w[0x2612+0x50*p]=w[0x260f+0x50*p]=w[0x2632+0x50*p]=99
        for i in range(steps):
            if i%45<9:e.run(14,random.choice(['UP','DOWN','LEFT','RIGHT']),'B')
            else:e.run(14)                                       # staged openings take up to 500 frames
            if i%7==6:e.tap('A',wait=4)
            if fighting():hit=True;break
            if e.room()!=0x1c0 or w[0x1016f]!=r-512:e.load(base);e.warp(r,x,y,170);random.seed(r+i)      # walked out: in again
    if not hit:none.append(r);continue
    for _ in range(9):heal();e.run(12)
    ids=[w[0xaf0d+k] for k in range(8) if w[0xaf0d+k]!=0xff];want=sum(map(gold_of,ids));g=gold();e.keep()
    for i in range(330):
        heal()
        for k in range(8):
            if w[0xaf0d+k]!=0xff and 1<W(0x5fb0+0x80*k)<65000:w[0x5fb0+0x80*k]=1;w[0x5fb1+0x80*k]=0
        if i<120:e.tap('A',wait=12)
        else:                                                              # strikes alone do not win (Jadewing, Shadow, the Shades): cast the third tech of whoever is ready, Lightning, Ice or Fire
            for p in range(3):w[0x5e34+0x80*p]=99
            for k,t in (('DOWN',6),('A',20),('DOWN',6),('DOWN',6),('A',16),('A',60),('B',6),('B',6)):e.tap(k,wait=t)
        dead=[w[0xaf0d+k] for k in range(8) if w[0xaf0d+k]!=0xff and W(0x5fb0+0x80*k)==0];want=sum(map(gold_of,dead))      # others may wait elsewhere in the room for a fight of their own (644)
        if not fighting() or gold()!=g or len(dead)==len(ids) and not want:break
    ok=bool(dead) and gold()-g==want and e.room()==0x1c0 and w[0x1016f]==r-512
    print('PASS' if ok else 'FAIL',r,[foes.msgs('monster')[BACK.get(n,n)] for n in ids],'gold',gold()-g,'expected',want,'rounds',i,'(by spells)' if i>=120 else '',flush=True)
    if not ok:bad.append(r);e.keep()
print('no fight met',none,'| failed',bad);e.sheet=getattr(e,'sheet',[]);e.contact('fights',6);sys.exit(bool(bad))
