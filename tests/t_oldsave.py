"""A save made with an older build goes on in this one: t_oldsave.py [make]
make: saves by hand on the world map in the older builds kept in work/build2.sfc .. build6.sfc, with a bag, money, flags and the DS's places filled in, and lets the old
build itself load the file again (that is the reference). Then, or alone from the files in work/oldsaves: this build loads each file; party, heroes, bag, money and the
event memory must be the same, the menu, a room and the Extras must open, and a save made here must come back too. Pictures: work/shots/oldsave.png."""
import sys,json,ctypes as C;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
D=ROOT/'work'/'oldsaves';D.mkdir(exist_ok=True);NEW=ROOT/'build'/'rooms.sfc';e=None;bad=0
PARTS=dict(party=(0x2980,0x2989),heroes=(0x2600,0x2600+7*0x50),bag=(0x2400,0x2600),money=(0x2c53,0x2c56),events=(0x10000,0x10200))
def boot(rom,srm):
    global e
    if e is None:e=Emu(rom,srm)
    else:e.reload(rom,srm)
def go():
    """from the title to the world map with the first file"""
    e.run(410);e.tap('START');e.run(170);e.tap('A');e.run(185)
    for _ in range(7):
        if e.room()==0x1f3:break
        e.tap('START');e.run(95);e.tap('A');e.run(80)
    assert e.room()==0x1f3,hex(e.room());e.run(60)
def write():
    """save on the map; the whole save memory"""
    e.tap('X',wait=120)
    for _ in range(5):e.tap('RIGHT',wait=20)
    e.tap('A',wait=90);e.tap('A',wait=90);e.tap('A',wait=150);e.keep();n=e.D.retro_get_memory_size(0);return bytes((C.c_ubyte*n).from_address(e.D.retro_get_memory_data(0)))
def state():return {k:bytes(e.w[a:b]).hex() for k,(a,b) in PARTS.items()}
def ok(c,t):
    global bad;bad+=not c;print('PASS' if c else 'FAIL',t,flush=True)
if 'make' in sys.argv:
    for n in range(2,7):
        rom=ROOT/'work'/f'build{n}.sfc'
        if not rom.exists():continue
        seed=bytearray((ROOT/'work'/'seed08.srm').read_bytes()[:0x2000]);seed[0x1fe2:0x1fe7]=bytes([255,1,1,0,0xa5]);f=D/f'b{n}.srm';f.write_bytes(seed);boot(rom,f);go();w=e.w
        things=[i for i in range(1,0xf2) if i not in(0x5a,0x5b,0x7a,0x7b,0x93,0x94,0xb2,0xb3)][::3]                      # every third thing, old and new ones
        for k in range(256):w[0x2400+k]=things[k] if k<len(things) else 0;w[0x2500+k]=1+k%99 if k<len(things) else 0
        w[0x2c53:0x2c56]=(7654321).to_bytes(3,'little');w[0x101b0]=0xa5;w[0x101b1]=0x05;w[0x101e1]=12
        for i in range(0x100,0x130):w[0x10000+i]=(37*i+11)&255
        b=write();f.write_bytes(b);boot(rom,f);go();(D/f'b{n}.json').write_text(json.dumps(state()));print('made',f.name,len(b),'bytes; behind the original\'s 8 KB used:',sum(map(bool,b[0x2000:])))
files=sorted(D.glob('b*.srm'))
if not files:print('SKIP no older saves in work/oldsaves');sys.exit(0)
for f in files:
    want=json.loads(f.with_suffix('.json').read_text());boot(NEW,f);go();got=state();e.keep()
    for k in PARTS:
        a,b=bytes.fromhex(want[k]),bytes.fromhex(got[k]);d=[(hex(PARTS[k][0]+i),a[i],b[i]) for i in range(len(a)) if a[i]!=b[i]];ok(not d,f'{f.stem} {k}: {len(a)} bytes, different {d[:8]}')
    e.tap('X',wait=120);e.keep();e.tap('RIGHT',wait=30);e.keep();e.tap('B',wait=90);e.tap('B',wait=60)                      # the menu
    b=write();g=D/'again.tmp';g.write_bytes(b);boot(NEW,g);go();again=state();d=[k for k in PARTS if again[k]!=got[k]];ok(not d,f'{f.stem} saved here and loaded again, different parts {d}')
    e.run(10,'UP');e.tap('A');e.run(180);ok(e.room()<0x1f0,f'{f.stem} walks into a room, {e.room():X}');e.keep()
    boot(NEW,f);e.run(410);e.tap('START');e.run(170);e.keep();e.tap('X',wait=120);e.keep();m=set()
    for _ in range(10):m.add(e.w[2]);e.tap('RIGHT',wait=70)
    ok({0,1,2,6}<=m,f'{f.stem} the Extras open, entries {sorted(m)}')                                     # film, gallery, music, endings: a finished game
(D/'again.tmp').unlink(missing_ok=True);e.contact('oldsave',7);sys.exit(bad>0)
