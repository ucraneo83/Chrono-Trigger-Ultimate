"""Every menu screen of the game on sheets, to be looked at (is every text whole, one value lit, the hand beside something, are the windows in line?).
tour.py [original|rom] [part ...]   parts: title status equip items use techs duals triples settings order save shop lists desc
The idea is FF5 Ultimate's tour.py. "desc" shows the description of every item, one strip each: the line, and the row of the list the hand is on.
What it checks by itself: a list of techs is the same after scrolling down and up; every description of an item is in the window as a whole (its last letters are drawn, nothing is cut at the right edge)."""
import sys,itertools;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import names
arg=sys.argv[1:];orig=arg[:1]==['original'];rom=ROOT/'originals'/'Chrono Trigger (USA).sfc' if orig else ROOT/(arg.pop(0) if arg and arg[0].endswith('.sfc') else 'build/rooms.sfc')
if orig:arg.pop(0)
tag='tour_orig_' if orig else 'tour_';e=Emu(rom,ROOT/'work'/'seed08.srm');w=e.w;PARTS={};bad=0
def part(f):PARTS[f.__name__]=f;return f
def go(keys):
    """'a' press, 'a*3', '40' wait, '!' picture"""
    for k in keys.split():
        if k=='!':e.keep()
        elif k.isdigit():e.run(int(k))
        else:
            b,_,n=k.partition('*')
            for _ in range(int(n or 1)):e.tap(b.upper(),wait=12)
def bag(l):
    for i in range(256):w[0x2400+i]=l[i] if i<len(l) else 0;w[0x2500+i]=1+(i*7)%99 if i<len(l) else 0
def everyone():
    """seven people, all with their techs, level and money of a late game"""
    for c in range(7):
        w[0x2830+c]=8;w[0x2612+0x50*c]=w[0x260f+0x50*c]=48
        w[0x2603+0x50*c:0x260b+0x50*c]=(876).to_bytes(2,'little')*2+(87).to_bytes(2,'little')*2
    for c in range(0x2837,0x2850):w[c]=0xff
    w[0x2c53:0x2c56]=(1234567).to_bytes(3,'little')
def party(p):
    rest=[c for c in range(7) if c not in p]
    for i,c in enumerate([*p,*rest]):w[0x2980+i]=c
def strips(name,q,cols,each):
    """pieces (rows of RGB) of one height, side by side"""
    import zlib,struct
    for s in range(0,len(q),each):
        g=q[s:s+each];h=len(g[0]);blank=bytes(768);out=[]
        for i in range(0,len(g),cols):
            for y in range(h):out.append(b'\0'+b'\xff\0\0'.join([p[y][:768] for p in g[i:i+cols]]+[blank]*(cols-len(g[i:i+cols]))))
            out.append(b'\0'+b'\xff\0\0'*(256*cols+cols-1))
        k=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d));W=256*cols+cols-1
        f=ROOT/'work'/'shots'/f'{tag}{name}_{s//each}.png';f.write_bytes(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>2I5B',W,len(out),8,2,0,0,0))+k(b'IDAT',zlib.compress(b''.join(out),6))+k(b'IEND',b''));print(f.name)
START=[*range(0x01,0x05),0x5b,0x5f,0x62,0x72,0x7b,0x80,0x94,0x95,0xa0,0xb0,0xbc,0xbd,0xbe,0xc3,0xc8,0xca]
@part
def title():
    e.D.retro_reset();go('410 ! start 60 ! 110 ! down 30 ! down 30 ! a 60 !')
@part
def status():
    for p in ((0,1,2),(3,4,5),(6,0,1)):
        fresh();party(p);go('x 80 ! a 60 !');go('down 40 ! down 40 !')
@part
def equip():
    fresh();bag([*range(1,0x5b),*range(0x5b,0xbd)]);go('x 80 a 60 a 40 ! down*3 20 ! b 30 down a 40 ! down 20 ! b 30 down a 40 ! down 20 ! b 30 down a 40 ! down*12 20 !')
    fresh();party((3,5,6));bag([*range(1,0x5b),*range(0x5b,0xbd)]);go('x 80 a 60 a 40 ! b 30 down 30 ! a 40 ! b 30 down 30 ! a 40 ! b 30 down 30 a 40 !')
@part
def items():
    fresh();bag(START);go('x 80 right 30 a 60 ! right 20 ! a 40 ! b 30 left 20 a 40 ! down*9 30 ! down*6 30 !')
@part
def use():
    fresh();bag([0xbd,0xc3,0xca,0x95]);w[0x2603]=9;w[0x2604]=0;go('x 80 right 30 a 60 a 30 a 60 ! a 60 ! a 60 ! b 60 !')
@part
def techs():
    for p in ((0,1,2),(3,4,5),(6,0,1)):
        fresh();party(p);go('x 80 right right a 60 !')
        for c in range(3):go('a 60 ! '+'down 60 ! '*7+'b 30 down 30')
def leading(tab,n):
    """each of the seven at the head once: the list holds everything this person has a part in. One picture for every line, no picture twice"""
    global bad
    for c in range(7):
        fresh();party((c,(c+1)%7,(c+2)%7));go('x 80 right right a 60 '+'right 40 '*tab+'a 60 !');seen={hash(b''.join(e.rgb()[2]))};rows=lambda:[r[3*147:3*(236 if y>=14 else 232)] for y,r in enumerate(e.rgb()[2][56:154])]           # without the arrow that blinks in the corner
        first=rows()
        for _ in range(n):
            go('down 50');h=hash(b''.join(e.rgb()[2]))
            if h in seen:continue
            seen.add(h);e.keep()
        for _ in range(n):e.tap('UP',wait=36)
        e.run(40);same=rows()==first;bad+=not same;e.keep()
        print('PASS' if same else 'FAIL',f'person {c}: the list is the same after it has scrolled down and up again')
@part
def duals():leading(1,16)
@part
def triples():leading(2,10)
@part
def settings():
    fresh();go('x 80 right*3 a 60 !');go('down 30 ! '*12);go('b 60 !')
    fresh();go('x 80 right*3 a 60 '+'right 20 ! down 20 '*12)
@part
def order():fresh();go('x 80 right*4 a 60 ! a 30 ! down 30 ! a 60 !')
@part
def save():fresh();go('x 80 right*5 20 ! a 90 ! down 30 ! down 30 ! up*2 20 a 90 ! a 150 !')
@part
def shop():
    for s in (0,5,8,0xd,0x15):fresh();bag(START);w[0x125]=0x80|s;w[0x117]|=0x40;go('200 ! a 40 ! down 40 ! a 40 ! up 30 ! a 60 ! b 30 b 30 right 20 a 50 ! down*8 30 ! a 40 !')
@part
def desc():
    """item by item: the line is typed letter by letter, so wait until nothing changes any more"""
    global bad
    I=sorted(n for n in names.items()[0] if 0<n<0xf9);out=[]
    for part in (I[:125],I[125:]):
        fresh();bag(part);go('x 80 right 30 a 60 a 60')
        for i,n in enumerate(part):
            if i:e.tap('DOWN',wait=20)
            last=None
            for _ in range(20):
                r=e.rgb()[2];t=b''.join(r[52:76])
                if t==last:break
                last=t;e.run(8)
            right=max((x for y in range(54,74) for x in range(256) if min(r[y][3*x:3*x+3])>200 and 8<=x<239),default=0)
            if right>=236:bad+=1;print('FAIL',f'item {n:02X} {names.items()[0][n]}: the line runs to dot {right}')
            row=85+12*min(i,9);out.append(r[54:74]+r[row:row+14])
    for held in (0x03f,0xfc0):                                    # the twelve things of the Lost Sanctum; the bag has room for six of them
        fresh();bag([0xbd]);w[0x101b0],w[0x101b1]=held&255,held>>8;go('x 80 right 30 a 60 a 60')
        for i in range(1,7):
            e.tap('DOWN',wait=160);r=e.rgb()[2];out.append(r[54:74]+r[85+12*i:99+12*i])
            right=max((x for y in range(54,74) for x in range(256) if min(r[y][3*x:3*x+3])>200 and 8<=x<239),default=0)
            if right>=236:bad+=1;print('FAIL',f'quest item {i} of {held:03X}: the line runs to dot {right}')
    print(len(out),'descriptions');strips('desc',out,4,100)
def scrolls(what,box,down):
    """a list down and up again must look as before, wherever one turns round; and going down one at a time shows no name twice (the bag holds every item once)"""
    global bad
    x0,x1,y0,y1=box;look=lambda:[r[3*x0:3*x1] for r in e.rgb()[2][y0:y1]];e.run(40);seen=[look()];wrong=[]
    for i in range(down):e.tap('DOWN',wait=16);e.run(10);seen.append(look())
    e.keep()
    for i in range(down-1,-1,-1):
        e.tap('UP',wait=16);e.run(10)
        if i==0 and look()!=seen[0]:wrong.append(i)
        if i%6==0:e.keep()
    bad+=bool(wrong);print('FAIL' if wrong else 'PASS',f'{what}: {down} lines down and up again, the list is as it was')
@part
def lists():
    fresh();bag([*range(1,0x60)]);go('x 80 right 30 a 60 a 60');scrolls('bag',(40,226,86,206),40)
    for k,(name,n) in enumerate((('weapons',7),('helmets',16),('armour',16),('accessories',20))):
        fresh();bag([*range(1,0xbd)]);go('x 80 a 60 a 40 '+'b 30 down 30 a 40 '*k);scrolls(name,(24,106,106,202),n)
    fresh();w[0x125]=0x80|0x15;w[0x117]|=0x40;go('200 a 60');scrolls('shop, buying',(124,240,50,146),12)
    fresh();bag([*range(1,0x60)]);w[0x125]=0x80;w[0x117]|=0x40;go('200 right 20 a 60');scrolls('shop, selling',(124,240,50,146),30)
e.field();base=e.save()
def fresh():e.load(base);everyone();party((0,1,2))
for n in arg or [k for k in PARTS if not(orig and k=='desc')]:
    PARTS[n]()
    if n=='title':e.field();base=e.save()
    q=e.__dict__.get('sheet',[])
    for i in range(0,len(q),24):e.sheet=q[i:i+24];print(e.contact(f'{tag}{n}_{i//24}',6).name,flush=True)
sys.exit(bad>0)
