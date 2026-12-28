"""The DS's names in every window that shows one: equipment, techs, shops, battle, messages. Pictures to be looked at, and a check that a
name on the screen is the right one: its drawing in video memory must be the one names.py makes. t_names.py [part ...]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import ctypes as C,names,narrow,foes
e=Emu(ROOT/'build'/'rooms.sfc',ROOT/'work'/'seed08.srm');e.field();w=e.w;bad=0
e.D.retro_get_memory_data.restype=C.c_void_p;V=(C.c_ubyte*65536).from_address(e.D.retro_get_memory_data(3))
I,Q=names.items();T=[names.clean(t) for t in foes.msgs('tech')];A,B=names.enemies()
def check(ok,t):
    global bad;bad+=not ok;print('PASS' if ok else 'FAIL',t,flush=True)
def drawing(t,item):
    f=names.slim(t,item);row=[[0]*104 for _ in range(8)];x=0
    for c in t:
        if c==' ':x+=2 if f else 3;continue
        a,g=narrow.glyph('slim '+c if f and c in names.SLIM else c)
        for y in range(8):
            for i in range(a):row[y][x+i]|=g[y][i]
        x+=a
    return [bytes(v for y in range(8) for v in (sum((row[y][8*k+i]&1)<<(7-i) for i in range(8)),sum((row[y][8*k+i]>>1)<<(7-i) for i in range(8)))) for k in range(11)]
PIECES=[(0x198,11,0),(0x1a3,11,0),(0x1ae,11,0),(0x1b9,11,0),(0x1c4,11,0),(0x1cf,11,0),(1,11,0),(0xc,11,0),(0x40,11,0),(0x4b,11,0),(0x80,11,0),(0x8b,11,0),(0x96,10,0x17),(0x1da,6,0x56)]+[(0x180+11*i,11,0) for i in range(10)]
def text(v):
    k,n=v>>8,v&255;return I.get(n,'') if k==1 else T[n] if k==2 else Q[n] if k==3 else A.get(n,'') if k==4 else B.get(n,'')
def cache(where):
    """every name the menu believes to have in video memory is really there"""
    n=0;wrong=[]
    for s in range(24):
        v=w[0x6c00+2*s]|w[0x6c01+2*s]<<8
        if not v:continue
        a,k,b=PIECES[s];tiles=[a+i for i in range(k)]+[b+i for i in range(11-k)];n+=1
        z=[bytes(V[32*t:32*t+16]) for t in tiles] if s<14 else [bytes(V[0xe000+16*t:0xe010+16*t]) for t in tiles]
        if z!=drawing(text(v),v>>8 in(1,3)) or s<14 and any(any(V[32*t+16:32*t+32]) for t in tiles):wrong.append(text(v))
    check(not wrong and n,f'{where}: {n} names drawn right {wrong}')
bag=[0x56,0x57,0x58,0x59,0x1b,0x1c,0x2a,0x2b,0x3a,0x49,0x4a,0x1d,0x1e,0x5a,0xe8,0xe9,0xea,0xeb,0x2c,0x2d,0xec,0xed,0x94,0xf2,0xf3,0xee,0xef,0xf0,0xf1,0x7b,0xbc,0x4b,0x4c,0x4d,0x4e,0x4f,0x50,0xbe,0xbf,0xc0,0xc1,0xc2,0xc3,0xc5]
for i in range(256):w[0x2400+i]=bag[i] if i<len(bag) else 0;w[0x2500+i]=1+(i*7)%99 if i<len(bag) else 0
w[0x2c53]=0x40;w[0x2c54]=0x42;w[0x2c55]=0x0f
b=e.save();parts=sys.argv[1:] or ['equip','items','techs','shops','battle']
if 'equip' in parts:
    e.tap('X',wait=80);e.keep();cache('status page');e.tap('A',wait=60);e.tap('A',wait=40);e.keep();cache('weapon list')
    for k in range(3):
        e.tap('B',wait=30);e.tap('DOWN',wait=12);e.tap('A',wait=40);e.keep();cache(('helmet','armour','accessory')[k]+' list')
    for _ in range(8):e.tap('DOWN',wait=8)
    e.run(20);e.keep();cache('accessories, scrolled down');e.contact('names_equip',3)
if 'items' in parts:
    e.load(b);e.tap('X',wait=80);e.tap('RIGHT',wait=40);e.tap('A',wait=60);e.keep();cache('bag')
    for q in range(5):
        for _ in range(9):e.tap('DOWN',wait=5)
        e.run(10);cache(f'bag, page {q+2}')
    e.keep()
    for _ in range(14):e.tap('UP',wait=5)
    e.run(10);e.keep();cache('bag, back up');e.contact('names_items',3)
if 'techs' in parts:
    e.load(b)
    for c in range(8):w[0x2830+c]=0xff if c<7 else 0
    for c in range(7,0x20):w[0x2830+c]=0xff
    e.tap('X',wait=80);e.tap('RIGHT',wait=30);e.tap('RIGHT',wait=30);e.tap('A',wait=60);e.keep();e.tap('A',wait=40);e.keep();cache('techs')
    for k in (2,3):
        e.tap('B',wait=30);e.tap('RIGHT',wait=40);e.keep();e.tap('A',wait=40);e.keep();cache(f'techs of {k}')
        for _ in range(11):e.tap('DOWN',wait=6)
        e.run(12);e.keep();cache(f'techs of {k}, scrolled')
    e.contact('names_techs',4)
if 'shops' in parts:
    for s in (0,5,0xd,8):
        e.load(b);w[0x125]=0x80|s;w[0x117]|=0x40;e.run(200);e.tap('A',wait=30);e.keep();cache(f'shop {s}, buy');e.tap('A',wait=30);e.keep()
        e.tap('B',wait=20);e.tap('B',wait=20);e.tap('RIGHT',wait=20);e.tap('A',wait=40);e.keep();cache(f'shop {s}, second')
    e.contact('names_shops',6)
def battle_cache(where):
    CELLS=[[0x50+i for i in range(11)],[0x80+i for i in range(11)],[0x8b+i for i in range(11)]];n=0;wrong=[]
    import ctypes;S=(ctypes.c_ubyte*0x20000).from_address(e.D.retro_get_memory_data(0))                 # what the three places hold: save memory $3A6348 (names.asm, !bids)
    for s in range(3):
        v=S[0x14348+2*s]|S[0x14349+2*s]<<8
        if not v:continue
        n+=1
        if [bytes(V[0xb000+16*t:0xb010+16*t]) for t in CELLS[s]]!=drawing(text(v),v>>8 in(1,3)):wrong.append(text(v))
    check(not wrong and n,f'{where}: {n} names drawn right {wrong}')
if 'battle' in parts:
    e.load(b);W=lambda a:w[a]|w[a+1]<<8;w[0x2c53]=w[0x2c54]=w[0x2c55]=0                 # the thief of this room takes Potions or 500 G and leaves
    for i in range(256):w[0x2400+i]=0;w[0x2500+i]=0
    for i,n in enumerate([0xbe,0xc3,0xc5,0xc6,0xc7,0xc8,0x58,0xca]):w[0x2400+i]=n;w[0x2500+i]=11*i+1
    for c in range(3):w[0x2830+c]=8;w[0x2837+c]=0xff
    for c in range(0x283e,0x2852):w[c]=0xff
    fighting=lambda:0<W(0x5e30)<=999 and 0<W(0x5eb0)<=999 and 0<W(0x5f30)<=999
    e.warp(629,5,62,170)
    for k in ['UP']*6+['RIGHT']*5+['UP']*30:
        e.run(18,k,'B')
        if fighting():break
    check(fighting(),'a fight')
    def alive():
        for q in range(3):w[0x5e30+0x80*q:0x5e34+0x80*q]=(999).to_bytes(2,'little')*2;w[0x5e34+0x80*q]=99
    for i in range(16):alive();e.run(12)
    e.keep();battle_cache('enemies')
    e.tap('DOWN',wait=8);e.tap('DOWN',wait=8);e.tap('A',wait=30);e.keep();battle_cache('items')
    for i in range(5):e.tap('DOWN',wait=14);battle_cache(f'items, {i+2}')
    e.keep()
    for i in range(3):e.tap('UP',wait=14)
    battle_cache('items, back up');e.keep();e.tap('B',wait=30);alive();e.tap('UP',wait=8);e.tap('A',wait=30);e.keep();battle_cache('techs')
    for i in range(5):e.tap('DOWN',wait=14)
    e.keep();battle_cache('techs, scrolled');e.tap('B',wait=30);alive();e.keep();battle_cache('enemies again')
    e.tap('UP',wait=8);e.tap('A',wait=20);e.keep();e.tap('A',wait=20);e.run(40);e.keep()
    e.contact('names_battle',5)
sys.exit(bad)
