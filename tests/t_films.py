"""All ten films at their moments, as on the DS: t_films.py [film ...]
0 opening after power on; 1-5, 7 when a certain text of the scene closes, 5 on the way from room 127 to the map 1F3, 6 from F3 to 1B0; 8 after ending 1, 9 after ending 13.
Every film: starts at its moment, shows moving pictures, its sound track plays, ends by itself or by Start, and the game goes on. Without the film file: the game goes on at once."""
import sys,ctypes as C,shutil;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests')]
from emu import *
M=ROOT/'build'/'msu'/'Chrono Trigger - Ultimate.sfc';shutil.copyfile(ROOT/'build'/'rooms.sfc',M);bad=[]
def check(ok,t):
    print('ok  ' if ok else 'BAD ',t,flush=True)
    if not ok:bad.append(t)
want=[int(x) for x in sys.argv[1:]] or list(range(10));u=lambda a:e.w[a]|e.w[a+1]<<8
def lit():wd,h,p=e.rgb();return sum(max(p[y][3*x:3*x+3])>24 for y in range(20,200,12) for x in range(4,wd,12))
def pic():wd,h,p=e.rgb();return hash(b''.join(bytes(p[y]) for y in range(20,200,3)))
def film(n,least):
    """is a film running? counts how often the picture changes in 120 pictures, at 15 a second"""
    old=None;c=0
    for i in range(60):                                          # some begin with a black part, on the DS as well (the wedding: 7 seconds)
        if lit():break
        e.run(10)
    for i in range(120):
        e.run(1);q=pic();c+=q!=old and old is not None;old=q
    e.keep();ok=18<=c<=70;check(ok,f'film {n}: {c} picture changes in two seconds');return ok
sys.path.insert(0,str(R/'src'/'dsport'))
from events import parse,snes_len
from roms import unlz,event_id
rom=(ROOT/'build'/'rooms.sfc').read_bytes()
def script(room):
    i=event_id(room);a=int.from_bytes(rom[0x3cf9f0+3*i:0x3cf9f3+3*i],'little');n,ptr,c,at=parse(bytes(unlz(a&0x3fffff if a>=0xc00000 else a,rom)),snes_len);return n,ptr,c,at
SCENES={1:(0xe2,0x21,0x39,0x38,0x17,{0x150:0x0c},'Robo wakes up'),2:(0x111,3,0x6c,6,2,{},'Ayla'),3:(0xa3,0xc6,0x84,7,0xf,{0x57:2},'Frog and the Masamune'),4:(0xac,0x55,0x87,7,0x2e,{},'Magus'),7:(0x1a7,0xc3,0xc8,8,0xa,{},'Lavos in the Ocean Palace')}
e=Emu(M,ROOT/'work'/'seed08.srm');w=e.w
if 0 in want:
    e.run(150);film(0,0);k=0
    while k<40 and e.w[0x100]==0 and pic()!=0:
        e.run(4,'START');e.run(30);k+=1
        if lit()==0:break
    e.run(300);e.keep();check(lit()>0,'after the opening: the title')
    e.D.retro_reset()
def skip():
    e.run(4,'START');e.run(120)
def start():
    e.D.retro_reset();e.run(200)
    for _ in range(6):                                          # past the opening
        e.run(4,'START');e.run(60)
        if e.w[0x54]<4 and bytes(e.w[0x548c:0x5490])!=bytes(4) and lit()>60 and e.w[0x100]==0:break
at=lambda o=1:(u(0x1800+2*o)/16,u(0x1880+2*o)/16)
for n in [x for x in want if x in SCENES]:
    room,text,story,x,y,mem,name=SCENES[n];e.D.retro_reset();e.run(200);skip();e.field();w=e.w;w[0x10000]=story
    for a,v in mem.items():w[0x10000+a]=v
    w[0x2980:0x2983]=bytes([0,3 if n==4 else 1,5 if n==2 else 4 if n in(3,4) else 3 if n==1 else 2]);e.warp(room,x,y,200);e.keep()
    N,ptr,c,ops=script(room);spots=[p for p in sorted(ops) if c[p] in(0xbb,0xc0,0xc1,0xc2) and c[p+1]==text];assert spots,(hex(room),text)
    p=spots[0];o=max((ptr[16*k],k) for k in range(N) if ptr[16*k]<=p)[1]
    for t in range(60):                                          # the scene plays by itself up to those words
        if w[0x12a]==text:break
        e.run(4,'A');e.run(20)
    how='the scene led there'
    if w[0x12a]!=text:w[0x1180+2*o]=p&255;w[0x1181+2*o]=p>>8;e.run(60);how='set to the words'
    for t in range(40):
        if w[0x12a]==text:break
        e.run(4,'A');e.run(20)
    e.run(300);e.keep();check(w[0x12a]==text,f'{name}: its words are on the screen (room {room:x}, text {w[0x12a]:02X}; {how})')
    v0=u(0x1180+2*o);e.run(4,'A');e.run(40)
    if film(n,18):
        skip();e.run(100);e.keep();check(lit()>0 and e.room()==room,f'film {n} skipped, the scene goes on in room {e.room():x}')
        for t in range(12):e.run(4,'A');e.run(26)
        check(u(0x1180+2*o)!=v0 or w[0x12a]!=text,f'the script moves on ({v0:x} -> {u(0x1180+2*o):x}, text {w[0x12a]:02X})')
for n,frm,to,story,mem,x,y,name in ((5,0x127,0x1f3,0x93,{},0x3f,9,"Lavos falls"),(6,0xf3,0x1b0,0xae,{0xee:2},7,0x18,"the Epoch's first flight")):
    if n not in want:continue
    e.D.retro_reset();e.run(200);skip();e.field();w=e.w;w[0x10000]=story
    for a,v in mem.items():w[0x10000+a]=v
    e.warp(frm,6,9,200);e.keep();check(e.room()==frm,f'{name}: in room {e.room():x}');w[0x10000]=story;w[0x112]=to&255;w[0x113]=to>>8;w[0x114]=x;w[0x115]=y;w[0x116]=1;w[0x117]|=0x80;e.run(120)
    if film(n,18):skip();e.run(200);e.keep();check(lit()>0 and e.room()==to,f'film {n} skipped, on to {e.room():x}')
for n,ending in ((8,1),(9,13)):
    if n not in want:continue
    e.D.retro_reset();e.run(200);skip();e.field();w=e.w;w[0x10182]=0x80|ending;e.run(40);e.run(4,'A');e.run(160)
    if film(n,18):skip();e.run(400);e.keep();check(lit()>0,f'film {n} skipped, the end goes on: room {e.room():x}')
e.contact('t_films',8);print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
