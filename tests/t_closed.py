"""Closed entries of the Extras: a stretch of them is one page with ???, in both directions; A and B on it; no names of closed films and songs. t_closed.py [rom]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests')]
from emu import *
rom=R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc');sv=bytearray((R/'work'/'seed08.srm').read_bytes()[:0x2000]);sv+=bytes(0x20000-len(sv));sv[0x1fe2]=0xff;sv[0x1fe3]=1;sv[0x1fe4]=1;sv[0x1fe5]=0;sv[0x1fe6]=0xa5
(R/'work'/'t_closed.srm').write_bytes(sv);bad=[];M=0x1fe00;GAP=M+0x100;SECTION={1:'gallery',2:'songs',3:'techs',4:'enemies',5:'things',6:'endings'}
def ok(c,t):
    print('ok  ' if c else 'FAIL',t,flush=True)
    if not c:bad.append(t)
e=Emu(rom,R/'work'/'t_closed.srm');w=e.w;S=(C.c_ubyte*0x20000).from_address(e.D.retro_get_memory_data(0));e.D.retro_get_memory_data.restype=C.c_void_p;V=(C.c_ubyte*0x10000).from_address(e.D.retro_get_memory_data(3))
line=lambda y:''.join(chr(V[0xf800+64*y+2*x]) if 32<=V[0xf800+64*y+2*x]<127 else ' ' for x in range(32))
page=lambda:[line(y) for y in range(28)]
e.run(410);e.tap('START');e.run(170);S[M]=ord('C');S[M+1]=ord('T')
for k in range(2,0x7e):S[M+k]=0
for k in range(4,0x76):                                                       # every third to fifth bit: short and long stretches
    for b in range(8):
        n=8*(k-4)+b
        if n%11 in(0,1,5) or n%64==40:S[M+k]|=1<<b
e.tap('X',wait=140)
def at(i):
    """in the first menu to entry i, then into it"""
    for _ in range(20):
        if w[0]==0 and w[2]==i:break
        e.tap('RIGHT',wait=70)
    ok(w[0]==0 and w[2]==i,f'first menu: entry {i}');e.tap('A',wait=100)
def walk(key,most):
    out=[]
    for _ in range(most):
        out.append((w[2]|w[3]<<8,S[GAP]));e.tap(key,wait=40)
        if len(out)>3 and (w[2]|w[3]<<8,S[GAP])==out[0]:break
    return out
for i,name in SECTION.items():
    at(i);n=w[6]|w[7]<<8;r=walk('RIGHT',2*n+4);l=walk('LEFT',2*n+4);O={p for p,g in r if not g};G=sorted({p for p,g in r if g})
    if i==2:ok(not G,f'{name}: closed ones are passed over, {len(O)} of {n} open')
    else:
        ok(G and O,f'{name}: {len(O)} of {n} open, {len(G)} stretches of closed ones');nxt=lambda p,d:(p+d)%n
        ok(all((g2==0 and (q==nxt(p,1) if not g else q in O)) or (g2 and not g and q==nxt(p,1) and q not in O) for (p,g),(q,g2) in zip(r,r[1:])),f'{name}: to the right one step or one page ??? at a time')
        ok({p for p,g in l if not g}==O and all(nxt(p,1) in O for p,g in l if g),f'{name}: to the left the same ones, ??? beside the open one it is left to')
        runs=sum(1 for p in range(n) if p not in O and (p-1)%n in O);ok(len(G)==runs,f'{name}: every stretch has one page ({runs})')
        while not S[GAP]:e.tap('RIGHT',wait=40)
        t=page();ok(any('???' in x for x in t) and not any('HP' in x for x in t),f'{name}: ??? stands on the page: {t[1].strip()}');e.keep()
        p=w[2];z=w[0x12];e.tap('A',wait=60);ok(w[2]==p and w[0x12]==z and S[GAP],f'{name}: A changes nothing there')
    if i in(2,):
        while (w[2]|w[3]<<8)<10:e.tap('RIGHT',wait=40)
        t=page();shown=[t[5+3*q][5:30].strip() for q in range(7)];first=min(max((w[2]|w[3]<<8)-3,0),n-7)
        ok([x=='???' for x in shown]==[first+q not in O for q in range(7)],f'{name}: names of closed ones are ???: {shown}');e.keep()
    e.tap('B',wait=90);ok(w[0]==0,f'{name}: B leads back to the first menu')
at(4)
while S[GAP]:e.tap('RIGHT',wait=40)
e.tap('A',wait=80);ok(w[0x12]==1,'enemies: A shows the large picture')
while not S[GAP]:e.tap('RIGHT',wait=60)
ok(w[0x12]==1,'large pictures: ??? comes there, too');e.keep();e.tap('RIGHT',wait=80);ok(not S[GAP] and w[0x12]==1,'and behind it the next large picture');e.keep()
while not S[GAP]:e.tap('RIGHT',wait=60)
e.tap('B',wait=80);ok(w[0]==8 and w[0x12]==0,'B on ???: back to the small pages');e.tap('B',wait=90);ok(w[0]==0,'and once more: the first menu')
e.contact('closed',4);print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
