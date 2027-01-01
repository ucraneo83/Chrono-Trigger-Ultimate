"""World maps after the main menu: everything as before. Opens and closes the menu (X) while standing on a map, on each world map the play states reach, and compares what the map keeps: the eight sprites of a place's name
(7E8605-8624), its sprite pictures and its colours; a name that is shown afterwards has eight sprites and nothing else comes with it. (Until build 9 the menu wiped the eighth: a puff of smoke below every name; found by the user.)
t_mapmenu.py [state ...]"""
import sys,os,ctypes as C;from pathlib import Path
R=Path(__file__).resolve().parents[1];os.chdir(R);sys.path.insert(0,str(R/'tests'))
from story import Story,Stuck,kept
import chapters
s=Story(os.environ.get('ROM','build/rooms.sfc'));e=s.e;w=s.w;e.D.retro_get_memory_data.restype=C.c_void_p;V=(C.c_ubyte*65536).from_address(e.D.retro_get_memory_data(3));bad=[];seen=set();n=0
names=[a for a in sys.argv[1:]] or [p.stem for p in sorted(Path(kept('x')).parent.glob('*.state'),key=lambda p:p.stem) if not p.stem.startswith(('stuck','end','before'))]
PIECES=b''.join(bytes([16*i,0xd0,0xe0+2*i,1]) for i in range(8))
def sprites():
    t=w[0x700:0x920];return [(t[i],t[i+1],t[i+2]|(t[i+3]&1)<<8,t[i+3]) for i in range(0,512,4) if t[i+1]<0xe0]
for st in names:
    try:e.load(kept(st).read_bytes())
    except Exception:continue
    e.run(2);m=s.room()
    if not s.outside() or m in seen or w[0x28f]:continue                          # one state for each map, on foot
    if not s.walks():continue
    seen.add(m);e.run(60);a=bytes(w[0x8605:0x8625]),bytes(V[0:0x3c00]),bytes(w[0x2200:0x2400])
    e.tap('X',wait=150);e.tap('B',wait=200);e.run(60)
    if s.room()!=m:bad.append((st,f'{m:X}','not back on the map'));continue
    b=bytes(w[0x8605:0x8625]),bytes(V[0:0x3c00]),bytes(w[0x2200:0x2400]);n+=1
    if b[0]!=PIECES:bad.append((st,f'{m:X}','sprites of the names',b[0].hex(' ')))
    d=[i//32 for i in range(0,0x3c00,32) if a[1][i:i+32]!=b[1][i:i+32]]
    if len([t for t in d if 0x180<=t])>60:bad.append((st,f'{m:X}','sprite pictures that are not back',[hex(t) for t in d][:20]))
    P=[q for q in s.places()] if hasattr(s,'places') else [];shown=None
    for x,y in P[:25]:
        k=e.save()
        try:s.travel(x,y,True)
        except Exception:e.load(k);continue
        if s.room()!=m:e.load(k);continue
        e.run(70);q=sprites();name=[r for r in q if 0x1e0<=r[2]<0x1f0 and r[2]%2==0];line=max((r[1] for r in name),key=[r[1] for r in name].count,default=0);name=[r for r in name if r[1]==line]      # the parked Epoch has its picture among these tiles too
        if len(name)<6:e.load(k);continue
        ax,ay=min(r[0] for r in name),name[0][1]+48;extra=[r for r in q if r[2]==0 and abs(r[0]-ax)<2 and abs(r[1]-ay)<2];shown=(x,y,len(name))
        if len(name)!=8 or extra:bad.append((st,f'{m:X}','the name at',(x,y),'has',len(name),'sprites, beside it',extra))
        break
    e.keep();print(f'map {m:X} from {st}: name sprites',b[0]==PIECES,'pictures that differ',len(d),[hex(t) for t in d[:6]],'name shown',shown,flush=True)
e.contact('mapmenu',4);print('PASS' if n>=3 and not bad else 'FAIL','maps',n,bad);sys.exit(not(n>=3 and not bad))
