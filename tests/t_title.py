"""The Arena and the Extras from the file screen: hidden until a game was finished; Y puts the file's party into the hall;
a save made there keeps the file's own place in the story; the rug leads back to the title: t_title.py"""
import sys,ctypes as C;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests')]
from emu import *
bad=[]
def check(ok,t):
    print('ok  ' if ok else 'BAD ',t,flush=True)
    if not ok:bad.append(t)
def power(name,done):
    s=bytearray((ROOT/'work'/'seed08.srm').read_bytes())
    if done:s[0x1fe2]=0xff
    p=ROOT/'work'/name;p.write_bytes(s);e=Emu(ROOT/'build'/'rooms.sfc',p);e.run(410);e.tap('START');e.run(170);return e
hint=lambda e:bytes(e.w[0x548c:0x54b4]);room=lambda e:e.room() if e.room()!=0x1c0 else 512+e.w[0x1016f]
e=power('t_title0.srm',False);w=e.w;e.keep();h0=hint(e);b=e.save()
for k in('X','Y'):e.load(b);e.tap(k,wait=200);e.keep();check(e.room()==0 and w[0x54]<3 and hint(e)==h0,f'no finished game: {k} does nothing')
del e
e=power('t_title1.srm',True);w=e.w;e.keep();check(hint(e)!=h0,'finished game: the line with X and Y shows');b=e.save()
m=(C.c_ubyte*8192).from_address(e.D.retro_get_memory_data(0));u=lambda a:w[a]|w[a+1]<<8;place=bytes(m[0x5f3:0x5f3+16]);old=bytes(m)
e.tap('X',wait=300);e.keep();check(e.room()==0,'X: the Extras open');e.load(b)
e.tap('Y',wait=60);e.run(400);e.keep();check(room(e)==667 and w[0x1010e]&2,f'Y: the hall (room {room(e)}, 0E = {w[0x1010e]:02X}) at {u(0x1802)//16,u(0x1882)//16}')
check(bytes(w[0x2400:0x2410])==old[0:16],'with the bag of that file')
for i in range(220):                                       # the opening talk of a first visit
    if w[0x1010c]&4 and w[0x11f]:break
    e.run(4,'A');e.run(26)
e.run(60);e.keep();check(w[0x1010c]&4!=0,'the first visit is played')
e.load(b)                                                  # and as someone who has a monster already
at=lambda o=1:(u(0x1800+2*o)/16,u(0x1880+2*o)/16)
def go(x,y):
    for _ in range(3):
        for ax in(1,0,1):
            for _ in range(300):
                p=at();d=(x-p[0]) if ax==0 else (y-p[1])
                if abs(d)<=4:break
                e.run(3,('RIGHT' if d>0 else 'LEFT') if ax==0 else ('DOWN' if d>0 else 'UP'))
e.tap('Y',wait=20)
for i in range(60):
    if room(e)==667 and w[0x1010e]&2:break
    e.run(4)
w[0x1010b]=1;w[0x1010c]=0x0f;w[0x1010e]|=1;w[0x101b2]=1;w[0x101b2+4]=7;e.run(400);e.keep()
w[0x2c53]=0x39;w[0x2c54]=0x30;w[0x2c55]=0                   # 12345 G as a mark
for x,y in ((120,232),(130,278),(440,278),(488,250)):go(x,y)
e.run(30);e.keep();print('at the save point',at());e.run(6,'A');e.run(120);e.keep();check(w[0x117]&0x40,'the save screen opens')
e.tap('DOWN',wait=30);e.keep();e.tap('A',wait=90);e.keep();e.tap('A',wait=150);e.keep()
new=bytes(m);slots=[q for q in range(3) if new[q*0xa00:q*0xa00+0xa00]!=old[q*0xa00:q*0xa00+0xa00]];print('slots written',slots)
if slots:
    q=slots[0];a=q*0xa00;check(q!=0 and new[a+0x5f3:a+0x5f3+16]==place,'the save keeps the story place '+new[a+0x5f3:a+0x5f3+6].hex(' '));check(new[a+0x711]&0x32==0 and new[a+0x603+0x1b2]==1 and new[a+0x603+0x1b6]==7,f'variable 0E {new[a+0x711]:02X}, the monster is in it')
    check(w[0x1010e]&2,'the visit goes on')
    e.D.retro_reset();e.run(410);e.tap('START');e.run(170);e.keep();check(w[0x54]==1,'the hand rests on the new save');e.tap('A',wait=200);e.keep()
    r=[]
    for i in range(12):
        r.append(e.room());
        if e.room()==0x1f3:break
        e.tap('START');e.run(95);e.tap('A');e.run(80)
    e.run(100);e.keep();check(0x1f3 in r and u(0x2c53)==12345,f'"Continue" resumes the story there: rooms {[hex(x) for x in r]}, {u(0x2c53)} G')
e.contact('t_title',5);print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
