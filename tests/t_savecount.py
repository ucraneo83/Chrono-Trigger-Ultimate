"""Personal Data shows how often the file was saved: save twice on the world map, look at the page after each; the save screen's own number is beside it (work/shots/savecount.png).
Then the line "In bag" of all twelve quest items, had and not had, and the three per cents, rounded as in the DS's lists."""
import sys,ctypes as C;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
sv=bytearray((ROOT/'work'/'seed08.srm').read_bytes());sv[0x1fe2]=0xff;f=ROOT/'work'/'t_savecount.srm';f.write_bytes(sv)                  # the Extras open once a game was finished
e=Emu(ROOT/'build'/'rooms.sfc',f);w=e.w;m=(C.c_ubyte*8192).from_address(e.D.retro_get_memory_data(0));bad=0;pics=[];HAD=0b111100100101                                   # quest items had: not all, not none
def play():
    e.run(410);e.tap('START');e.run(170);e.tap('A');e.run(185)
    for _ in range(7):
        if e.room()==0x1f3:break
        e.tap('START');e.run(95);e.tap('A');e.run(80)
    assert e.room()==0x1f3;w[0x101b0]=HAD&255;w[0x101b1]=HAD>>8;w[0x101e1]=12;w[0x2400]=4;w[0x2500]=7;e.run(60)      # things of the Lost Sanctum; twelve things for the Arena's training; seven swords, which stood on the page of the Sturdy Vines
def page():
    e.run(410);e.tap('START');e.run(170);e.tap('X',wait=150);e.tap('UP',wait=24);e.tap('A',wait=40);assert w[0]==0x14,'Personal Data did not open';e.keep();pics.append(b''.join(e.rgb()[2]))
page()
for n in (2,3):
    e.D.retro_reset();play();e.tap('X',wait=120)
    for _ in range(5):e.tap('RIGHT',wait=20)
    e.tap('A',wait=90);e.tap('A',wait=90);e.tap('A',wait=150);e.keep();got=m[0x59c]|m[0x59d]<<8;ok=got==n;bad+=not ok;print('PASS' if ok else 'FAIL',f'the file counts {got} saves, expected {n}')
    e.D.retro_reset();page();ok=pics[-1]!=pics[-2];bad+=not ok;print('PASS' if ok else 'FAIL','the page has changed')
V=(C.c_ubyte*0x10000).from_address(e.D.retro_get_memory_data(3));e.tap('B',wait=30)
S=(C.c_ubyte*0x20000).from_address(e.D.retro_get_memory_data(0));S[0x1fe00+0x78]=0xff;S[0x1fe00+0x79]=0x0f;S[0x1fe00+0x7a]=1                          # these two were seen: their pages are open (extras.asm, !mQuest)
sys.path.insert(0,str(ROOT/'src'/'dsport'));from pages import Page
rom=(ROOT/'build'/'rooms.sfc').read_bytes();at={Page(rom,0x1236+k).row(4).strip():k for k in range(259)}
QUEST=('Golden Sand','Golden Hammer','Prismastone','Saintstone','Reptmark','Waystone','Godwood','Steel Ingot','Sturdy Vines','Hearty Lunch','Rusted Blade','Lumicite Shard')
for p,want in ((at['Slops'],None),*((at[n],str(HAD>>i&1)) for i,n in enumerate(QUEST)),(at['Slops'],'12')):                                              # the item pages' line "In bag"
    w[0]=0x0a;w[1]=0;w[0x12]=0;w[0x1c]=0;w[2]=(p-1)&255;w[3]=(p-1)>>8;e.tap('RIGHT',wait=40);got=''.join(chr(V[2*(0x7ef0+i)]) for i in range(2)).strip();e.keep()
    if want is None:continue                                                                      # the first jump only brings the viewer into the section: it still has the menu's number of pages
    ok=w[2]|w[3]<<8==p and got[:len(want)]==want;print('PASS' if ok else 'FAIL',f'item page {p:X}: in the bag {got!r}, expected {want}');bad+=not ok
# ---- the per cents: enemies up, things and techs down but 1 at least, 100 only with everything; the picture for 60 per cent of the enemies
import encyclo,foes,extras,struct;from chips import overlay
o=overlay(9);FOE=[struct.unpack_from('<H',o,a-extras.OV9+20*k+4)[0] for a,n in extras.LISTS for k in range(n)];M=0x1fe00
def put(field,k):S[M+field+(k>>3)]|=1<<(k&7)
def marks(nf,ni,nt):
    for a in (*range(0x10,0x74),0x78,0x79,0x7a):S[M+a]=0
    had=set()
    for f in FOE:
        if sum(x in had for x in FOE)==nf:break
        had.add(f);put(0x40,f)
    assert sum(x in had for x in FOE)==nf,nf
    for c in encyclo.order()[::-1][:ni]:put(*((0x78,c-0x5019) if c>=0x5019 else (0x7a,c-0x4014) if 0x4014<=c<0x401c else (0x20,foes.item(c))))
    for t in range(nt):put(0x10,t)
for nf,ni,nt,pic in ((1,1,1,0),(72,100,50,0),(145,258,115,0),(146,30,60,1),(245,2,3,1),(246,259,116,1)):
    marks(nf,ni,nt);e.D.retro_reset();page();got=[''.join(chr(V[2*(0x7c00+32*y+25+i)]) for i in range(3)).strip(' \0') for y in(8,11,14)]
    want=['100' if nf==246 else str(min(99,-(-nf*100//246))),str(max(1,ni*100//259)),str(max(1,nt*100//116))];ok=got==want and S[M+0x71]>>4&1==pic
    print('PASS' if ok else 'FAIL',f'{nf} enemies, {ni} things, {nt} techs: {got}, the DS {want}; picture 0C {S[M+0x71]>>4&1}');bad+=not ok
e.contact('savecount',6);sys.exit(bad>0)
