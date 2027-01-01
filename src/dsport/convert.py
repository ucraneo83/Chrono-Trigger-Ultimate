"""DS event command -> SNES event command. The tables are learned from the rooms both games share."""
import sys,collections,difflib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;from events import *
SWEEP,STATUE=0xEF,0xEE      # persons no script of the original or of the DS uses (their pictures: schala.py)
LOOSE={0xB8,0x48,0x49,0x4A,0x4B,0x4C,0x4D,0x4E,0x10,0x11,0xCA,0xCB,0xC9,0xD5,0xD7,0x2E,0x88}
def _key(c):return c[:1]+(c[1:2] if len(c)>1 and c[0] not in LOOSE else b'')
def align():
    seen=set()
    for r in ROOMS:
        e=event_id(r)
        if e in seen:continue
        seen.add(e);s,d=snes_event(r),ds_event(e)
        if s[0]!=d[0]:continue
        _,_,sc,sa=parse(s);_,_,dc,da=parse(d,ds_len)
        S=[sc[p:p+l] for p,l in sa.items()];D=[dc[p:p+l] for p,l in da.items()]
        m=difflib.SequenceMatcher(None,[_key(c) for c in S],[_key(c) for c in D],autojunk=False)
        yield r,S,D,m.get_opcodes()
class Need(Exception):pass
def flag_address(i):
    """The DS keeps 80 extra bytes of saved flags. They fit in event memory the SNES game never touches,
    all in its second page, which the ordinary flag commands reach."""
    if i<0x30:return 0x100+i
    if i<0x50:return 0x170+i-0x30
    raise Need(f'flag {i}')
ROOM_BYTE=0x16F      # which DS room the shared room number stands for (saved with the other flags)
PROXY=0x1C0          # a room number the SNES game leaves empty
def _pit(op,mode,*columns):
    """the original turns Ozzie's belts column by column (x1 y1 x2 y2 target). Its waits between two copies are too short: the engine has one place for a copy that waits for the next picture, and the
    second belt's turn was lost. Only directions (mode 30): all at once, by E4. Pictures too (71): E5, with a longer wait"""
    if mode==0x30:op=0xE4
    return (b'\xad\x02' if op==0xE5 else b'').join(bytes([op])+bytes.fromhex(q)+bytes([mode]) for q in columns)
_PITS={'00 00 10 09 19 0c':('2a142b1c190c','2d142e1d1e0c','3014311d210c','2d142e1d240c','3314341b270e'),'00 0b 10 14 19 0c':('3514361c190c','3814391d1e0c','3b143c1d210c','3814391d240c','3e143f1b270e'),
       '00 16 10 1f 19 0c':('1e2f1f37190c','212f22381e0c','212f2238210c','212f2238240c','272f2837270e')}
# Commands that copy a piece of the room's map to another place (E4 at once, E5 with the next picture). In these rooms the DS's map holds the pieces elsewhere than the original's,
# which our rooms use: the original's copies in the place of the DS's (found 2026-12-28: the rock that Frog splits was open one column too little). work/copysrc.py compares all rooms.
COPIES={0x50:{'e4 00 00 2f 12 00 13 34':'e4 00 00 2f 12 00 13 04','e4 00 30 2f 39 00 26 34':'e4 00 30 2f 39 00 26 04'},
        0x51:{'e4 00 18 2f 2e 00 00 34':'e4 00 18 2f 2e 00 00 04'},
        0x7B:{'e4 3e 09 3f 0a 0f 0c 41':'e4 3e 01 3f 02 0f 0c 41','e5 3e 09 3f 0a 0f 0c 41':'e5 3e 01 3f 02 0f 0c 41','e5 3f 03 3f 03 07 0c 41':'e5 38 00 38 00 07 0c 41','e5 3d 03 3d 03 07 0c 41':'e5 0f 05 0f 05 07 0c 41',
              'e5 3f 05 3f 05 07 0c 41':'e5 36 00 36 00 07 0c 41','e5 3e 07 3f 08 06 0c 41':'e5 3e 01 3f 02 06 0c 41','e5 3c 03 3d 04 06 0c 41':'e5 0f 05 10 06 06 0c 41'},
        0xA3:{'e5 1d 01 1f 06 07 03 41':'e5 1d 00 1f 06 07 02 41 e5 0c 09 0c 0d 09 04 41'},
        0xA7:{f'{o:02x} {k} {m:02x}':_pit(o,0x71 if k[3:5]=='16' else 0x30,*q).hex(' ') for k,q in _PITS.items() for o in(0xE4,0xE5) for m in(0x10,0x51,0x71)},
        0x12E:{'e5 37 3c 3a 3f 34 28 3b':'e5 37 3c 3a 3f 34 27 3b','e5 3f 3d 3f 3d 36 27 71':''},
        0x16F:{'e4 10 02 1f 0e 00 00 04':'e4 10 01 1f 0f 00 02 04'}}
class Tables:
    room=None                 # the room whose script is being converted, where that matters (COPIES)
    choice={};table=None      # (text table, number) -> first and last answer line in our text
    second={}                 # text table -> pointer of its numbers from 256 on
    enemy=item_rule=None      # set by the room builder: DS number -> SNES number, or None
    def __init__(self,pairs):
        area=collections.defaultdict(collections.Counter);dlg=collections.defaultdict(collections.Counter);item=collections.defaultdict(collections.Counter);pal=collections.defaultdict(collections.Counter)
        for a,b in pairs:
            o=a[0]
            if o in(0x48,0x49,0x4A,0x4B,0x4C,0x4D):area[b[1]][int.from_bytes(a[1:4],'little')-b[2]]+=1
            elif o==0x4E and a[4:]==b[3:]:area[b[1]][int.from_bytes(a[1:4],'little')-b[2]]+=1
            elif o==0xB8:dlg[b[1]][a[1:4]]+=1
            elif o in(0xC9,0xCA,0xCB,0xD7):item[int.from_bytes(b[1:3],'little')][a[1]]+=1
            elif o==0xD5:item[int.from_bytes(b[2:4],'little')][a[2]]+=1
            elif o==0x2E and a[1]>>4==8 and b[1]>>4==8 and a[2]==b[2]:pal[0x2E,b[3]][a[3:]]+=1
            elif o==0x88 and a[1]>>4==8 and b[1]==a[1]:pal[0x88,b[2]][a[2:]]+=1
        self.votes={'area':area,'dialogue':dlg,'item':item,'palette':pal}
        self.area,self.dlg,self.item,self.pal=({k:c.most_common(1)[0][0] for k,c in t.items()} for t in (area,dlg,item,pal))
    named=frozenset();ahead=()                                                      # texts with an item's name in them (build_rooms.texts); the commands after the present one (assemble.py)
    def names_it(self):
        """is the item given now named by the next message, without the script saying which it is?"""
        for c in self.ahead[:5]:
            if c[0]==0xCA or c[0]==0x4F and c[2]==0:return False
            if c[0] in(0xBB,0xC0,0xC1,0xC2,0xC3,0xC4):return (self.table,c[1]|c[2]<<8) in self.named
        return False
    def __call__(self,c):
        """SNES bytes for one DS command; b'' = lower-screen command that has no use here."""
        o=c[0];w=lambda i:int.from_bytes(c[i:i+2],'little')
        if o in(0xE4,0xE5):
            q=COPIES.get(self.room,{}).get(bytes(c).hex(' '));return c if q is None else bytes.fromhex(q)
        def get(t,k,what):
            if k not in t:
                n=self.item_rule(k) if what=='item' and self.item_rule else None
                if n is not None:return n
                raise Need(f'{what} {k}')
            return t[k]
        def low(v,what):
            if v>255:raise Need(f'{what} {v}')
            return bytes([v])
        adr=lambda:(get(self.area,c[1],'area')+c[2]).to_bytes(3,'little')
        if o==0x48 and c[1]==65:return bytes([0x4F,1,c[3]])                    # the language: 0 is Japanese, where the name of Lucca's mother is entered as L A L A (room 4); English L A R A
        if o==0x48 and c[1]==12:return bytes([0x4F,1,c[3]])                    # may the light columns of the End of Time be used: always (with 0 none of them works)
        if o==0x4A and c[1]==76:return b''                                     # a setting of the lower screen (room 87)
        if o in(0x48,0x49,0x4A,0x4B,0x4C,0x4D):return bytes([o])+adr()+c[3:]
        if o==0x4E:return bytes([o])+adr()+c[3:]
        if o==0x83 and w(1)==297:return bytes([0x82,SWEEP])                       # the sweep of Magus's scythe in the last scene: an enemy on the DS, a person of its own here
        if o==0x83 and 298<=w(1)<=304:self.statue=w(1)-298;return bytes([0x82,STATUE])      # stone statues of the heroes (room 652): one person with seven pictures
        if o==0xAC and c[1]==0 and getattr(self,'statue',None) is not None:n,self.statue=self.statue,None;return bytes([0xAC,n])      # the DS's statues have one picture each, number 0
        if o==0x83:
            n=self.enemy(w(1)) if self.enemy else w(1)
            if n is None:raise Need(f'enemy {w(1)}')
            return bytes([o])+low(n,'enemy')+c[3:]
        if o==0xB8:self.table=c[1]
        if o in(0xC0,0xC3,0xC4):
            q=self.choice.get((self.table,w(1)))              # our own text knows its answers' lines
            if q:                                             # scripts compare the answer's line with the DS's lines: how far ours lie lower goes into the free upper bits (arena.asm, ChoiceLine)
                assert c[3]<16;d=q[0]-(c[3]>>2);self.moved=getattr(self,'moved',[]);self.moved+=[(self.table,w(1),d)] if d else []
                if q[1]-q[0]!=(c[3]&3)-(c[3]>>2):raise Need(f'answers of text {self.table}:{w(1)} (ours {q}, DS {c[3]>>2}-{c[3]&3})')
                c=c[:3]+bytes([(d&15)<<4|q[0]<<2|q[1]])
        if o in(0x21,0x22,0x79) and c[1]&1:c=c[:1]+bytes([c[1]-1])+c[2:]                 # object and hero numbers are doubled; the DS halves them, so its scripts get away with 13 for 12 (rooms 605, 645-647: the scene after each Shade waited for ever)
        if o==0xB8:return bytes([o])+get(self.dlg,c[1],'dialogue table')
        if o in(0xBB,0xC0,0xC1,0xC2,0xC3,0xC4):
            if w(1)>255 and self.second:                       # only table 27 is that long: switch, speak, switch back
                return b'\xb8'+self.second[27]+bytes([o,w(1)-256])+c[3:]+b'\xb8'+self.dlg[27]
            return bytes([o])+low(w(1),'text')+c[3:]
        if o==0xCA and 0x4014<=w(1)<=0x401B:return bytes([0xFD,0x10+w(1)-0x4014])   # training items are counted by the Arena
        if o==0xFD:return c
        if o==0xEA or o==0xEC and c[1] in(0x10,0x11,0x14,0x15):                 # songs: the DS's 53 is 47 without heartbeats (misc.calm), its 55 the file of 2A once more, for its second player. Our own 53-56 are the Arena's four pieces, which no script asks for
            i=1 if o==0xEA else 2;n={0x53:0x57,0x55:0x2A}.get(c[i],c[i]);assert n<0x53 or n in(0x57,0xFF),f'song {n:02X}';return c[:i]+bytes([n])+c[i+1:]
        if o in(0xC9,0xCA,0xCB) and 0x5019<=w(1)<=0x5024:                       # quest items are bits at $7F01B0 (quest.asm)
            i=w(1)-0x5019;a,b=0xB0+i//8,i%8;return bytes([0x16,a,1<<b,0x86,c[3]]) if o==0xC9 else bytes([0x65 if o==0xCA else 0x66,0x80|b,a])+(bytes([0xFD,0x30+i]) if o==0xCA and self.names_it() else b'')
        if o==0xCA and self.names_it():n=get(self.item,w(1),'item');return bytes([0x4F,n,0,0xCA,n])         # the DS's command also notes the item for the message after it; here variable 0 holds it
        if o in(0xC9,0xCA,0xCB,0xD7):return bytes([o,get(self.item,w(1),'item')])+c[3:]
        if o==0xD5:return bytes([o,c[1],get(self.item,w(2),'item')])
        if 0xDC<=o<=0xE1:
            pre=b''
            if w(1)>=0x200:
                if w(1)>=669:raise Need(f'room {w(1)}')
                pre=bytes([0x56,w(1)-0x200])+ROOM_BYTE.to_bytes(2,'little');c=c[:1]+PROXY.to_bytes(2,'little')+c[3:]
            f=c[3]&63|(c[3]&128)>>1                                 # the top flag sits one bit higher on the DS
            return pre+bytes([o])+(int.from_bytes(c[1:3],'little')|f<<9).to_bytes(2,'little')+c[4:]
        if c==b'\x2e\x80\x40\x0f':                                             # room 1D8: the SNES has these colours inside its script
            s=snes_event(0x1d8);i=s.index(b'\x4e\x80\x20\x7e\x22\0');return s[i:i+36]
        if o==0x2E and c[1]>>4==8:return c[:3]+get(self.pal,(0x2E,c[3]),'palette')
        if o==0x88 and c[1]>>4==8:
            if (0x88,c[2]) not in self.pal:                                     # colours only the DS's rooms use
                z=ds('PS_BIN/AtelObjPalette.bin')[32*c[2]:32*c[2]+30];n=max(i+1 for i in range(30) if z[i])+1&~1;return c[:2]+(n+2).to_bytes(2,'little')+z[:n]
            return c[:2]+self.pal[0x88,c[2]]
        # ---- commands only the DS has; meanings read from its handlers (table at $0213EE30, overlay 4)
        if o in(0xA2,0xBE,0xA3):return b''                                     # draw on the lower screen
        if o==0xFB:return b'\x4F\x6B\x64'                                       # only in room 81: a check of the DS cartridge (handler 02127694) that writes 6B into variable 64; the organ opens the hidden door only then. The SNES has no such check
        if o in(0xFC,0xBF,0x86):return b''                                # DS timing and fade helpers; the same rooms do without on the SNES
        if o==0xA5:return bytes([0x30,c[1]])                                   # dash check that knows the DS's auto-run option
        if o==0xA4:return bytes([0x10,c[1]])                                   # tests a DS-only state that is never set here
        if o==0x70:return bytes([0x48,0x80+c[1],0x29,0x7E,c[2]])               # who is in party slot n
        if o==0x79:                                                             # is object n inside x..x+w, y..y+h? else jump. $70/$71: script memory no DS room with it uses
            _,n,x,y,b,h,j=c;return bytes([0x21,n,0x70,0x71, 0x12,0x70,x,4,18, 0x12,0x70,x+b,5,13, 0x12,0x71,y,4,8, 0x12,0x71,y+h,5,3, 0x10,3, 0x10,j])
        if o==0x93:return bytes([0x4C,1,0,0,c[1],0x94,0])                       # follow the object numbered in memory: writes it into the next command (assemble.py)
        if o==0x9B:return bytes([0x4C,1,0,0,c[1],0x4C,1,0,0,c[2],0xE7,0,0])      # the same for a camera target
        if o==0x85:                                                             # the camera at once, screen dark, its middle on a place (E7 and 9B name the corner): left = x - 8, top = y - 7 (DS handler 02136B40), and the DS's top lies one row lower than ours (its E7 adds 1)
            assert not c[3]&0x80;return bytes([0xE7,max(0,c[1]-8),max(0,c[2]-8)])
        if o in(0x3A,0x3D,0x3E,0x45,0x46,0x6E,0x74,0x78):
            f=lambda i:flag_address(i)
            if o==0x3A:return bytes([0x56,c[1]])+f(c[2]).to_bytes(2,'little')
            if o==0x3D:return bytes([0x58,c[1]])+f(c[2]).to_bytes(2,'little')
            if o==0x3E:return bytes([0x53])+f(c[1]).to_bytes(2,'little')+c[2:3]
            if o==0x74:return bytes([0x54])+f(c[1]).to_bytes(2,'little')+c[2:3]
            if o==0x78:return bytes([0x59,c[1]])+f(c[2]).to_bytes(2,'little')
            if o==0x6E:return bytes([0x16,f(c[1])&255,c[2],c[3]|128,c[4]])
            return bytes([0x65 if o==0x45 else 0x66,(c[1]&15)|128,f(c[2])&255])
        if o in DS_NEW:raise Need(f'command {o:02X}')
        return c
if __name__=='__main__':
    A=list(align());pairs=[(a,b) for r,S,D,ops in A for t,i,j,k,l in ops if t=='equal' for a,b in zip(S[i:j],D[k:l])]
    T=Tables(pairs)
    for n,t in T.votes.items():
        tot=sum(sum(c.values()) for c in t.values());win=sum(c.most_common(1)[0][1] for c in t.values());print(f'{n:9} {len(t):4} entries, votes agreeing {win}/{tot}')
    same=diff=0;need=collections.Counter();d=collections.Counter();ex={};skip=JUMPS
    for a,b in pairs:
        try:x=T(b)
        except Need as e:need[str(e).split()[0]]+=1;continue
        if a[0] in skip:ok=x[:-1]==a[:-1]           # distances are rebuilt when the room is assembled
        else:ok=x==a
        if ok:same+=1
        else:diff+=1;d[a[0]]+=1;ex.setdefault(a[0],[]).append((a.hex(' ')[:40],x.hex(' ')[:40]))
    total=sum(len(S) for _,S,_,_ in A)
    print(f'original SNES commands {total}; with a DS partner {len(pairs)}; converted byte-identical {same} ({100*same/total:.2f}% of all); different {diff}; needs a rule {sum(need.values())} {dict(need)}')
    for k,v in d.most_common(14):print(f'  {k:02X} x{v}',ex[k][:3])
