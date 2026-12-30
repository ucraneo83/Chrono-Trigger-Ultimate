"""Pages of the Extras, drawn by the game: t_extras.py record|compare rom [first step]
Asks the viewer for every step-th page by number and keeps a hash of the picture, video memory and loading time.
The viewer passes over pages that are not open and stays in its section (that is tested by t_marks.py); here a copy of the ROM without these two hooks shows any page."""
import sys,pickle,hashlib;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
mode,rom=sys.argv[1:3];first,step=(int(v) for v in (sys.argv[3:5] or (0,16)));F=ROOT/'work'/f'extras_{first}_{step}.pickle'
def free(b):
    """the ROM with the viewer's first way of leafing (hooks LeafHook and BrowseHook of extras.asm taken out)"""
    b=bytearray(b);j=b.index(bytes.fromhex('8502e2204c3df4'));start=(j&~0xffff)|0xf43d
    if b[start]==0x5c:b[start:start+6]=bytes.fromhex('a600c220a41c')
    k=b.rfind(bytes.fromhex('89204ad00c'),j-0x400,j)
    if k<0:
        k=next(k for k in range(j-1,j-0x400,-1) if b[k]==0x5c and b[k+4]==0xea and b[k+5:k+9]==AFTER);b[k:k+5]=bytes.fromhex('89204ad00c')
    return bytes(b)
AFTER=bytes.fromhex('98186502')                                                # what follows the place of LeafHook
name=ROOT/'work'/'t_extras.sfc';name.write_bytes(free((ROOT/rom).read_bytes()))
sv=bytearray((ROOT/'work'/'seed08.srm').read_bytes());sv[0x1fe2]=0xff;(ROOT/'work'/'t_extras.srm').write_bytes(sv)          # the Extras open once a game was finished
e=Emu(name,ROOT/'work'/'t_extras.srm');w=e.w;e.run(410);e.tap('START');e.run(170);e.tap('X',wait=60)
rd=lambda a:w[a]|w[a+1]<<8
def put(a,v):w[a]=v&255;w[a+1]=v>>8
base=e.D;src=(ROOT/rom).read_bytes();pg0=None
def dark():b,wd,h,p=e.pic;return not any(b[y*p+x] for y in range(20,h,24) for x in range(0,p,7))
def show(pg):
    """picture of the page with this number: the viewer adds the section's first page to its index"""
    global pg0
    put(0x00,2);put(0x12,0);put(0x1c,0);put(0x06,0xffff);put(0x02,(pg-pg0-1)&0xffff);e.run(2,'RIGHT');n=2
    while not dark() and n<30:e.run(1);n+=1
    while dark() and n<240:e.run(1);n+=1
    e.run(3);return n
i=src.index(bytes.fromhex('0204100c080a060e'));print('sections table at',hex(i))
# first page of section 2, read from the game's own table through one move
put(0x00,2);put(0x12,0);put(0x1c,0);put(0x06,0xffff);put(0x02,0);e.run(2,'RIGHT');e.run(60);pg0=rd(0x5c)-rd(0x02);print('first page of the section',hex(pg0))
P=[p for p in (*range(0x1100+first,0x1710,step),*range(0x1805,0x181a)) if src[0x410000+6*(p-0x1100):][:3]!=b'\xff'*3];out={}
for pg in P:
    t=show(pg);assert rd(0x5c)==pg,(hex(pg),hex(rd(0x5c)));q=e.rgb();out[pg]=(hashlib.md5(b''.join(map(bytes,q[2]))).hexdigest(),t)
    if mode=='show':e.keep()
if mode=='record':F.write_bytes(pickle.dumps(out));print('recorded',len(out))
elif mode=='compare':
    # since 2026-12-29 encyclopages.py makes films, endings, enemies, items, techs, songs, atlas and the first menu anew: t_encyclo.py looks after these. Here: the gallery, the large enemies, the Arena's messages stay as they were, and every page can be shown
    old=pickle.loads(F.read_bytes());anew=[p for p in out if 0x110a<=p<0x1114 or 0x1133<=p<0x1342 or 0x1349<=p<0x161a or 0x1805<=p<0x180d];bad=[hex(p) for p in out if p not in old or out[p][0]!=old[p][0] and p not in anew];same=[p for p in anew if out[p][0]==old[p][0]]
    T=[out[p][1] for p in out];O=[old[p][1] for p in out if p in old]
    print('pages made anew',len(anew),'| of them still as before (an old ROM?)',[hex(p) for p in same]);bad+=[hex(p) for p in same]
    print('PASS' if not bad else 'FAIL',len(out)-len(anew),'pages that must not change; wrong:',bad);print('frames to load: before',round(sum(O)/len(O),1),'longest',max(O),'| now',round(sum(T)/len(T),1),'longest',max(T));sys.exit(bool(bad))
else:e.contact('extras',6)
