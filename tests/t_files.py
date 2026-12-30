"""The very first start, with nothing saved (an emulator or cartridge may hold anything then: 60, FF, 00, noise), and each of the three files: saved, loaded, the others untouched.
t_files.py [rom]. Pictures: work/shots/files.png"""
import sys,random,ctypes as C;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
ROM_=ROOT/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc');random.seed(4);bad=0
def check(ok,what,*more):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',what,*more,flush=True)
e=Emu(ROM_);w=e.w;n=e.D.retro_get_memory_size(0);S=(C.c_ubyte*n).from_address(e.D.retro_get_memory_data(0));first=None
def picture():return b''.join(e.rgb()[2])
for name,fill in (('00',bytes(n)),('60',b'\x60'*n),('FF',b'\xff'*n),('noise',random.randbytes(n))):
    S[:]=fill;e.D.retro_reset();e.run(410);e.tap('START');e.run(170);e.keep();p=picture();first=first or p
    check(p==first,f'save memory full of {name}: the first page is the same as with empty memory')
    check(S[0x1fe2]==0,f'{name}: no finished game',hex(S[0x1fe2]))
    e.tap('X',wait=90);e.tap('Y',wait=90);e.keep();check(picture()==first and not w[0x100]|w[0x101],f'{name}: X and Y open nothing yet')
    e.tap('A',wait=200)                                                                                # New Game: settings, the name, the first scene
    seen=set()
    for _ in range(60):
        seen.add(e.room());e.tap('START',wait=30);e.tap('A',wait=30)
        if 0<e.room()<0x1f0:break
    e.keep();check(0<e.room()<0x1f0,f'{name}: a New Game begins',hex(e.room()))
# ---- the three files. The save of the other tests stands in file 1; it is saved into 3 and 2 as well
ROWS=dict(load=(26,56,88,120),save=(32,64,96))                                                         # where the lines of the two screens stand
def to(screen,line):
    """moves the hand to a line; the hand skips files without data and starts at the file used last, so look which line is lit"""
    for _ in range(5):
        p=e.rgb()[2];lit=[sum(sum(p[y+d][3*215:3*235]) for d in(-6,0,6)) for y in ROWS[screen]]
        if lit.index(max(lit))==line and lit.count(max(lit))==1:return
        e.tap('DOWN',wait=20)
    raise SystemExit(f'FAIL the {screen} screen: line {line} cannot be reached, {lit}')
def boot():e.D.retro_reset();e.run(410);e.tap('START');e.run(170)
def into(k):
    to('load',k+1);e.keep();e.tap('A');e.run(185)
    for _ in range(7):
        if e.room()==0x1f3:break
        e.tap('START');e.run(95);e.tap('A');e.run(80)
    assert e.room()==0x1f3,hex(e.room());e.run(60)
seed=(ROOT/'work'/'seed08.srm').read_bytes()[:0x2000];S[:]=seed+b'\x60'*(n-len(seed));boot();into(0)
gold=lambda:w[0x2c53]|w[0x2c54]<<8|w[0x2c55]<<16
money={0:gold()};slot=lambda k,b:b[0xa00*k:0xa00*k+0xa00]
for k,g in ((2,333333),(1,222222)):
    w[0x2c53:0x2c56]=g.to_bytes(3,'little');old=bytes(S);e.tap('X',wait=120)
    for _ in range(5):e.tap('RIGHT',wait=20)
    e.tap('A',wait=90)
    to('save',k);e.keep();e.tap('A',wait=90);e.tap('A',wait=150);e.keep();new=bytes(S);money[k]=g
    ch=[q for q in range(3) if slot(q,new)!=slot(q,old)];check(ch==[k],f'saving into file {k+1} writes that file only',[q+1 for q in ch])
    e.tap('B',wait=60);e.tap('B',wait=60);e.tap('B',wait=60)
for k,g in money.items():boot();into(k);check(gold()==g,f'file {k+1} comes back with its own money',gold())
e.contact('files',6);sys.exit(bad>0)
