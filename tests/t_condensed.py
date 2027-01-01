"""Every one-line text in the ROM (descriptions of items, quest items and techs, messages of enemies) word for word against the DS's, and narrow enough for its window. No emulator, seconds."""
import sys,os,re;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
import misc,dialog,foes,names,condensed as C,snestext as s
r=(R/os.environ.get('ROM','build/rooms.sfc')).read_bytes();off=lambda a:a&0x3fffff if a>=0xc00000 else a;bad=0
def check(ok,t):
    global bad;bad+=not ok;print('PASS' if ok else 'FAIL',t)
def one(pattern,what):
    m=set(re.findall(pattern,r,re.S));assert len(m)==1,(what,len(m));return m.pop()
n16=lambda b:int.from_bytes(b,'little')
ITEMS=[n16(a)|b[0]<<16 for a,b in [one(rb'\xc2\x20\xa9(..)\x8d\x0d\x02\xe2\x20\xa9(.)\x8d\x0f\x02\x6b','items')]][0]
QUEST=n16(one(rb'\x0a\x18\x69(..)\x8d\x0d\x02\xe2\x20\x68','quest items'));MESS=0xc0000|n16(one(rb'\xa2\xc9\xcb\x80\x03\xa2(..)\x8e\x0d\x02','messages of the DS rooms'))
new=r[0x25923:0x25925]!=b'\x14\x5b'                # a ROM before build 10 has no condensed letters
if new:
    p,b=one(rb'\x0a\xaa\xbf(...)\x85\x37\xe2\x20\xa9(.)\x85\x39\xa7\x37','lines');TABLE=n16(p);SPLIT=n16(one(rb'\xa6\x37\xe0(..)\x60\x18\x60','sets'))-1
def words(z):return b''.join(s.WORDS[c-0x21] if 0x21<=c<=0x9f else bytes([c]) for c in z)
def read(a):
    """(letter codes, dots)"""
    z=s.read(a,r);o=b'';dots=0;i=0
    while i<len(z):
        c=z[i];i+=1
        if c==0x10:
            n=z[i];i+=1
            if n>=0xe0:o+=bytes([n-0xe0+0x13]);dots+=C.NAMES
            else:k,t=C.read(r,TABLE,SPLIT,TABLE,n);o+=t.replace(bytes([C.THIN]),b'\xef');dots+=C.width(t,k)
        else:q=words(bytes([c]));o+=q;dots+=misc.width(q)
    return o,dots
def table(what,L,most):
    wrong=[];wide=[];slim=0
    for a,want in L:
        z,d=read(a);slim+=0x10 in s.read(a,r)
        if z!=want:wrong.append((s.show(z),s.show(want)))
        if d>most:wide.append((d,s.show(z)))
    check(not wrong,f'{what}: {len(L)} as they should be, {slim} of them in condensed letters {len(wrong)} {wrong[:3]}');check(not wide,f'{what}: at most {most} dots {len(wide)} {wide[:3]}')
at=lambda p:p&0xff0000|n16(r[off(p):off(p)+2]);X=misc.item_index();import classic                                      # classic things: the original's text (t_classic.py), the DS's for what it added
own=lambda a:words(classic.st.read(a))
table('items',[(off(at(ITEMS+2*n)),own(0xc0000|classic.word(0xc2eb1+2*n)) if n in classic.items() else misc.item_line(X[n])) for n in sorted(X)],215)
bank=next(b for b in range(0x40,0x80) if all((b<<16|QUEST)<=(at((b<<16|QUEST)+2*k))<(b<<16|QUEST)+0x400 for k in range(12)))
D=dialog.raw('item_mes2');table('quest items',[(at((bank<<16|QUEST)+2*k),re.sub(b'[\x05\x06\x0b\x0c]',b'\xef',dialog.compose(D[327+k]))) for k in range(12)],215)
table('techs',[(0xc0000|n16(r[0xc3a09+2*k:0xc3a0b+2*k]),own(0xc0000|classic.word(0xc3a09+2*k))) for k in range(117)],232)
table('messages of the original\'s rooms',[(0xc0000|n16(r[0xccbc9+2*k:0xccbcb+2*k]),own(0xc0000|classic.word(0xccbc9+2*k))) for k in range(227)],256)
table('messages of the DS\'s rooms',[(0xc0000|n16(r[MESS+2*n:MESS+2*n+2]),misc.line('mon_tec',d)) for d,(n,_) in foes.messages().items()],240)
RES=0xc0000|n16(r[0xd01b7:0xd01b9]);import wording
table('the result of a fight without a prize',[(0xc0000|n16(r[RES+26:RES+28]),own(0xe0000|classic.word(0xeef11+26)))],240)
sys.exit(bad)
