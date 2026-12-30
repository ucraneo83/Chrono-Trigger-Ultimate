"""The DS's smaller texts in place of the original's: descriptions of items and techs, enemy messages, battle results, places, chapters, eras.
Each SNES window shows one line; the lines too wide for it are shortened by hand (TRIM: DS file and number -> text; see wording.py)."""
import sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;import foes,dialog,snestext as s
from wording import wording
TRIM=wording('TRIM')
ELEMENTS=b'\x53\x58\x5d\x5e'                # the DS's little pictures of the elements: the SNES letters have none
_x=next(k for k,v in dialog.CODES.items() if v=='x')
def coded(t):
    """plain text with {xx} for control codes"""
    return b''.join(bytes([int(p[1:3],16)]) if p[0]=='{' else foes.encode(p) for p in re.findall(r'\{..\}|[^{]+',t))
def line(name,i,_raw={}):
    """a DS text as one SNES line, not yet packed"""
    if (name,i) in TRIM:return coded(TRIM[name,i])
    if name not in _raw:_raw[name]=dialog.raw(name)
    z=bytes(_x if c==0x72 else c for c in _raw[name][i]);heart=0x6b in z;out=b'';q=bytearray();k=0
    while k<len(z):                          # drop the pictures, but not the second byte of a two-byte code
        if z[k] in(0xC2,0xC5,0xC6):q+=z[k:k+2];k+=2;continue
        if z[k] not in ELEMENTS:q.append(0x62 if z[k]==0x6b else z[k])
        k+=1
    for t in dialog.items(bytes(q)):
        if t=='title':continue
        out+=t[1] if isinstance(t,tuple) else b'\xef'
    out=re.sub(b'\xef+',b'\xef',out).strip(b'\xef');return out.replace(b'\xee',b'\xf0') if heart else out
def item_index():
    """SNES item number -> number in the DS's item files"""
    N=foes.msgs('item');base={0:0,1:111,2:161,3:200,4:259,5:302};size={0:111,1:50,2:39,3:59,4:43,5:45};out={}
    for t in range(6):
        for k in range(size[t]):
            n=foes.item(t<<12|k)
            if n is None or n in out or base[t]+k>=len(N):continue
            q=re.sub(r'\{..\}','',N[base[t]+k]).strip()
            if q and q.upper()!='DUMMY':out[n]=base[t]+k
    return out
def item_line(i):return line('item_mes',i) or line('item_mes2',i)
RESULTS=wording('RESULTS')
def result(r):return coded(r) if isinstance(r,str) else b''.join(p if isinstance(p,bytes) else foes.encode(p) for p in r)
def shops():
    """the DS's 28 shops as SNES item numbers: 0-23 are the original's, 24 is the Arena's (training items), 25-27 are new (rooms 583, 585)"""
    from chips import overlay
    z=overlay(12);a=z.index(bytes.fromhex('02000400')+bytes(36)+bytes.fromhex('0200200002100220'));out=[]
    for k in range(28):
        q=[int.from_bytes(z[a+40*k+i:a+40*k+i+2],'little') for i in range(0,40,2)];q=[v for v in q if v];out.append(q if k==24 else [foes.item(v) for v in q])
    w=lambda p:SNES[p]|SNES[p+1]<<8
    for k in range(24):
        p=0xc0000|w(0xc2c6d+2*k);assert out[k]==list(SNES[p:SNES.index(0,p)]),k
    return out
class Pool:
    def __init__(s,rom,ranges):s.rom=rom;s.r=[list(q) for q in ranges];s.seen={}
    def put(s,z):
        if z in s.seen:return s.seen[z]
        q=min((q for q in s.r if q[1]-q[0]>=len(z)),key=lambda q:q[1]-q[0],default=None);assert q,'no room left in bank CC for the DS descriptions'
        a=q[0];s.rom[a:a+len(z)]=z;q[0]+=len(z);s.seen[z]=a;return a
    def left(s):return sum(b-a for a,b in s.r)
def width(b):return dialog.width(b)
SETTINGS=wording('SETTINGS')
def labels(rom):
    """fixed words of the menus and of battle: the DS's, where they fit in the same cells"""
    E=lambda t:bytes(0xff if c=='_' else foes.encode(c)[0] for c in t)
    for a,old,new in ((0x3fc503,'PWR.','STR.'),(0x3fc50e,'HIT','ACC'),(0x3fc86b,'Skill Pts','TP needed'),(0x3fc875,'Need','____'),(0x3fc880,'Can be used','Usable_____'),(0x3fd015,'Can be used by','Usable by_____'),(0x2a3c4,'__Helmet__','___Helm___')):                                   # "Combo" is a letter too wide for its window
        assert rom[a:a+len(old)]==E(old).replace(b'\xef',b'\xef'),(hex(a),old,rom[a:a+len(old)].hex());rom[a:a+len(old)]=E(new)
    a=0x3fb4fc;assert rom[a:a+7]==E('HELMET')+b'\0';rom[a:a+7]=E('HELM')+bytes(3)
    # the settings' names: strings from FFD463 with pointers at FFD3FE
    w=lambda p:SNES[p]|SNES[p+1]<<8;n=50;T=[s.read(0x3f0000|w(0x3fd3fe+2*k)) for k in range(n)];T[:12]=[dialog.pack(foes.encode(t)) for t in SETTINGS];z=bytearray();at={}
    for k,q in enumerate(T):
        if q not in at:at[q]=0xd463+len(z);z+=q+b'\0'
        rom[0x3fd3fe+2*k:0x3fd400+2*k]=at[q].to_bytes(2,'little')
    assert len(z)<=0x3fd560-0x3fd463,len(z);rom[0x3fd463:0x3fd463+len(z)]=z
SONGS,TUNED,DRUMS,COUNT=0x418000,0x418200,0x418e00,0x70ae9     # the songs' tables since v0.36: addresses, 32 bytes of instruments, 36 of drums; how many there are
def calm(rom,put):
    """The DS's song 83 is its song 47 without the heartbeats at the start (rooms 601, 663, 664). The SNES's 47 has two sets of voice starts in its head, and the
    second one leaves out just these: the two voices of the heartbeat are silent, the others begin behind the rests. So: a copy that begins with the second set, as song 87"""
    at=lambda a:int.from_bytes(rom[a:a+3],'little');n=rom[COUNT];assert n==87 and all(b==0xff for b in rom[SONGS+3*n:SONGS+3*n+3]+rom[TUNED+32*n:TUNED+32*n+32]+rom[DRUMS+36*n:DRUMS+36*n+36])
    a=at(SONGS+3*47)&0x3fffff;size=int.from_bytes(rom[a:a+2],'little')+2;z=bytearray(rom[a:a+size]);assert z[6:8]==b'\x34\x43' and z[22:24]==b'\x38\x43' and z[34:38]==b'\x96\x47'*2
    z[6:22]=z[22:38];q=put(bytes(z));rom[SONGS+3*n:SONGS+3*n+3]=(q if q>=0x400000 else q|0xc00000).to_bytes(3,'little')
    for t,k in((TUNED,32),(DRUMS,36)):rom[t+k*n:t+k*n+k]=rom[t+k*47:t+k*48]
    rom[COUNT]=n+1;return n
GAUGE=0x38000;ERAS=0x3ee13                       # the Epoch's time gauge: its pictures (packed) and the sprites of "12000 BC Dark Ages"
def gauge(rom,put_block):
    """The names of three eras on the Epoch's time gauge as the DS has them (Prehistory, Antiquity, Cataclysm; until build 5 the original's Prehistoric, Dark Ages, Apocalypse).
    They are pictures of eight dots a piece; the letters are taken from the words that are there, only the C is new."""
    from pack import pack
    u=bytearray(unlz(GAUGE))
    def strip(L):
        o=[]
        for y in range(8):o.append([sum(((u[32*t+(b&2)*8+2*y+(b&1)]>>(7-x))&1)<<b for b in range(4)) for t in L for x in range(8)])
        return o
    def put(L,s):
        for i,t in enumerate(L):
            u[32*t:32*t+32]=bytes(32)
            for y in range(8):
                for x in range(8):
                    c=s[y][8*i+x] if 8*i+x<len(s[y]) else 0
                    for b in range(4):u[32*t+(b&2)*8+2*y+(b&1)]|=(c>>b&1)<<(7-x)
    A,P,E,F,T=strip(range(0x6d,0x72)),strip((0x55,0x60,0x61,0x62,0x63)),strip((0x67,0x68)),strip((0x5d,0x5e,0x5f)),strip((0x69,0x6a,0x6b,0x6c))
    cut=lambda s,a,b,top=0:[[(c if x<b-1 or c==11 else 0) if y>=top else 0 for x,c in enumerate(r[a:b],a)] for y,r in enumerate(s)]      # the last column holds only the shadow (colour 11)
    own=lambda t:[[int(c,16) if c!='.' else 0 for c in r] for r in t.split()]
    let={'A':cut(A,0,5),'p':cut(A,5,9),'c':cut(A,13,17),'a':cut(A,17,22),'l':cut(A,22,24),'y':cut(A,24,28),'s':cut(P,19,23,2),'t':cut(P,23,26),'i':cut(P,17,19),'n':cut(E,5,9),'u':cut(F,5,9),'m':cut(T,16,22),
         'C':own('9779. 7ab7b 7b.bb 7b... 7b... 7ab7. 9779b .bbbb')};let['q']=[[r[2],r[1],r[0],11 if 1<y<7 and r[0] in(7,8) else 0] for y,r in enumerate(let['p'])]
    write=lambda t:[sum((let[c][y] for c in t),[]) for y in range(8)]
    put((0x64,0x65,0x66,0x40),write('Antiquity'));put(range(0x6d,0x72),write('Cataclysm'));put((0x63,),[r[32:34]+y for r,y in zip(P,let['y'])])
    e=ERAS+1+4*(17-5);assert rom[ERAS]==17 and [rom[e+4*i+2] for i in range(5)]==[0x64,0x65,0x66,0x5c,0x56];rom[e+12:e+20]=bytes([52,15,0x40,0])*2            # four pictures are enough: the fifth lies on the fourth
    a=put_block(pack(bytes(u)));assert rom[0x2738b:0x2738d]==b'\xa9\xc3' and rom[0x27220:0x27224]==bytes.fromhex('00800090')      # a little longer than the old one: it moves; address in a table, bank in the code
    rom[0x27220:0x27222]=(a&0xffff).to_bytes(2,'little');rom[0x2738c]=a>>16 if a>=0x400000 else a>>16|0xc0                # the lower half of the ROM is read at banks C0-FF
def install(rom,foe_messages,items_at,foe_ptr):
    """foe_messages: DS message number -> SNES number, for the DS rooms. items_at: where the item descriptions go. Returns asar defines"""
    w=lambda a:SNES[a]|SNES[a+1]<<8;end=lambda p,n:max(0xc0000|w(p+2*i) for i in range(n))
    def stop(a):return a+len(s.read(a))+1
    old=[(0xc2eb1,stop(end(0xc2eb1,0xf2))),(0xc3b0d,stop(end(0xc3a09,121))),(0xccd90,stop(end(0xccbc9,227))),(0xc6500,0xc6500+11*251)]
    for a,b in old:
        assert rom[a:b]==SNES[a:b] or a==0xc6500 or a==0xc2eb1,hex(a);rom[a:b]=b'\xff'*(b-a)
    P=Pool(rom,old);J=Pool(rom,[items_at]);D={};wide=[]
    def one(z,limit,what,P=P):
        if width(z)>limit:ward=(what,width(z),s.show(z));wide.append(ward)
        return P.put(dialog.pack(z)+b'\0')&0xffff
    ptr=lambda L:b''.join(v.to_bytes(2,'little') for v in L)
    X=item_index();tab=J.put(bytes(2)+b'item'+bytes(506));no=J.put(b'\0')&0xffff;none=P.put(b'\0')&0xffff                    # 256 items, more than the original's table has room for
    rom[tab:tab+512]=ptr([one(item_line(X[n]),212,f'item {n:02X}',J) if n in X else no for n in range(256)]);D['itemdesc']=tab
    tech=[line('tec_mes',i) for i in range(117)]+[line('battle',46)]+[line('battle',k) for k in(5,6,7)]
    rom[0xc3a09:0xc3a09+242]=ptr([one(z,212 if i<117 else 232,f'tech {i}') for i,z in enumerate(tech)])
    # enemy messages: a table for the original rooms, one for the DS rooms, where free numbers stand for the DS's own messages
    a=[one(line('mon_tec',i),232,f'message {i}') for i in range(227)];a[0]=a[1];rom[0xccbc9:0xccbc9+454]=ptr(a)
    b=a+[none]*29
    for d,(n,_) in foe_messages.items():b[n]=one(line('mon_tec',d),232,f'message {d}')
    t=P.put(b'\xfe'+bytes(511));rom[t:t+512]=ptr(b);D['dsmessages']=0xc00000|t
    t=P.put(b'\xfd'+bytes(27));rom[t:t+28]=ptr([one(result(r),232,'result') for r in RESULTS]);D['results']=0xc00000|t
    t=P.put(b'\xfc'+bytes(2*112-1));rom[t:t+224]=ptr([one(line('w_map',i),200,f'place {i}') for i in range(112)]);D['places']=0xc00000|t
    # chapters (centred with spaces like the original's) and eras, in the menu's own bank
    n=26;z=bytearray();assert w(0x3fd03e)==0xd074 and w(0x3fd03e+52)==0xd284
    for i in range(n):
        q=line('ev_title',i);t0=_plain(0x3f0000|w(0x3fd03e+2*i));k=len(t0)-len(t0.lstrip(b'\xef'));centre=k*dialog.SPACE+width(t0.strip(b'\xef'))/2
        pad=max(0,round((centre-width(q)/2)/dialog.SPACE));rom[0x3fd03e+2*i:0x3fd040+2*i]=(0xd074+len(z)).to_bytes(2,'little');z+=dialog.pack(b'\xef'*pad+q)+b'\0'
    assert 0x3fd074+len(z)<=0x3fd284,len(z);rom[0x3fd074:0x3fd074+len(z)]=z
    # eras on the save screen, centred in twelve cells like the original's
    z=bytearray();assert w(0x3fd398)==0xd3af
    for k,(i,name) in enumerate(((191,2),(190,0),(193,3),(188,1),(189,2),(None,0),(None,0))):
        q=line('menu',i) if i else foes.encode(('Black Omen','End of Time')[k-5]);rom[0x3fd398+2*k:0x3fd39a+2*k]=(0xd3af+len(z)).to_bytes(2,'little');z+=b'\xef'*name+q+b'\0'
    assert len(z)<=0x4f;rom[0x3fd3af:0x3fd3af+len(z)]=z
    labels(rom)
    # the messages of treasure chests, at the end of bank DE
    z=b'';q=[]
    for t in ('Obtained {1f}!','Obtained {0e} G!',"It's empty!"):
        k=coded(t);q.append(0xff0a+len(z));z+=b'\x05'+dialog.pack(b'\xef'*round((240-width(k)-20)/2/dialog.SPACE)+k if '{0e}' in t else dialog.middle(k))+b'\0'            # the amount of money: about 20 dots
    z=ptr(q+[0xff0a+len(z)-1]*2)+z;assert len(z)<=0x100;rom[0x1eff00:0x1eff00+len(z)]=z
    # shops: the original's table ends at 23
    S=shops();t=P.put(b'\xfb'+bytes(55));rom[t:t+56]=ptr([P.put(bytes(l if k!=24 else [])+b'\0')&0xffff for k,l in enumerate(S)]);D['shops']=0xc00000|t
    assert not wide,wide                                          # 212 dots: the frame begins three dots further on
    corrected(rom,P,foe_ptr)
    print('DS descriptions, messages and places in; room left in bank CC',P.left(),'and for items',J.left(),'| too wide',wide);return D
CORRECTED=[80,97,127,169,244,246]        # Mad Bat, Schist, Red Mudbeast, Heckran, the "Monster", Son of the Sun
def corrected(rom,P,foe_ptr):
    """Six enemies of the original behave differently on the DS: broken scripts mended, two bosses with one action more (docs/PLAY.md, 00124).
    Their DS scripts, for the original's rooms (pointers CC8B08) and for the DS rooms (foe_ptr)."""
    import battle;L=[]
    for e in range(251):
        z=b''.join(battle.narrow(k,c) for k,c in battle.ds_script(e));a=battle.snes_at(e)
        if SNES[a:a+len(z)]==z:continue
        L.append(e);p=(P.put(z)&0xffff).to_bytes(2,'little');old=SNES[0xc8b08+2*e:0xc8b0a+2*e];rom[0xc8b08+2*e:0xc8b0a+2*e]=p
        if foe_ptr[2*e:2*e+2]==old:foe_ptr[2*e:2*e+2]=p
    assert L==CORRECTED,L;print('enemies with the DS\'s corrected behaviour',L,'room left in bank CC',P.left())
def _plain(a):
    o=b''
    for c in s.read(a):o+=s.WORDS[c-0x21] if 0x21<=c<=0x9f else bytes([c])
    return o
