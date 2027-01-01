"""DS dialogue -> SNES dialogue: same words, reflowed to the SNES box, packed with the game's own word table."""
import sys,re,struct,collections
from functools import lru_cache
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;import snestext as s;from text import raw,CODES
FILE={26:'exms0',27:'exms1',28:'exms2',29:'exms3',30:'ques0',32:'comu0'}
_w=int.from_bytes(SNES[0x25e29:0x25e2c],'little')&0x3fffff
WIDTH={0xA0+i:SNES[_w+i] for i in range(96)}
WIDTH[0xF2]=6;SPACE=WIDTH[0xEF];NAME=5*max(WIDTH[c] for c in range(0xA0,0xD4))
LINES=4
INDENT=12      # codes 06 and 0C start the line 12 pixels in, 05 and 0B do not
CHAR={v:k for k,v in s.G.items()};CHAR.update({'"':0xE1,'~':0xEB,';':0xE9,'_':0xEB,'`':0xE7,'#':0xEF})
STAR=('..#..','#.#.#','.###.','#.#.#','..#..')
def font(rom):
    """the asterisk, a sign the original's letters do not have (*sigh*), as sign F2; its shadow like the others': right and below"""
    a=0x3f2060+24*0xf2;b=0x3f3860+24*(0xf2>>1);assert rom[_w+0x52]==0;rom[_w+0x52]=WIDTH[0xF2];rom[a:a+24]=bytes(24);rom[b:b+24]=bytes(v&15 for v in rom[b:b+24])      # dots 9-12 of two signs share a byte: the even one has the upper half
    on=lambda x,y:0<=x<5 and 0<=y<5 and STAR[y][x]=='#'
    for y in range(6):
        for x in range(6):
            c=3 if on(x,y) else 1 if on(x-1,y) or on(x,y-1) else 2 if on(x-1,y-1) else 0
            rom[a+2*y]|=(c&1)<<(7-x);rom[a+2*y+1]|=(c>>1)<<(7-x)
PERSON={k:sum(WIDTH[CHAR[c]] for c in n) for k,n in {0x13:'Crono',0x14:'Marle',0x15:'Lucca',0x16:'Robo',0x17:'Frog',0x18:'Ayla',0x19:'Magus',0x1A:'Crono',0x1B:'Lucca',0x1C:'Lucca',0x1D:'Lucca',0x20:'Epoch'}.items()}
class Title(bytes):
    """a line that will stand in the middle, before the room at its left is reckoned out"""
def even(p,M):
    """a page's lines, so that no sentence ends with one word alone in a line of ours: words of the line before go down with it"""
    for i in range(1,len(p)):
        a,l=p[i-1],p[i]
        if type(a) is not type(l) or a[:1]==b'\xef' or l[:1]==b'\xef' or not a or a[-1] in ENDS or b'\xef' in l:continue      # answers, ends of sentences, more than one word
        if width(a)+SPACE+width(l)<=M:continue                                  # the DS broke the line here itself
        A,L=a.split(b'\xef'),[l]
        while len(A)>2 and width(b'\xef'.join(A[-1:]+L))<=width(b'\xef'.join(A[:-1])):L.insert(0,A.pop())
        if len(L)>1:p[i-1],p[i]=type(a)(b'\xef'.join(A)),type(l)(b'\xef'.join(L))
class Mid(bytes):
    """a line in the middle of the window"""
def middle(l):
    """the window's inside is 240 dots wide; where an item's name comes in, the game reckons it out itself (code 04)"""
    if b'\x1f' in l:return Mid(bytes([4,usual(l)])+l)
    return Mid(b'\xef'*max(0,min(round((240-usual(l))/2/SPACE),(240-width(l))//SPACE))+l)            # also with the widest name it must not run into the frame
def usual(l):
    """width with the names as they are at first (the player may change them); an item's name counts nothing"""
    return sum(PERSON.get(c,0) if 0x13<=c<=0x20 else WIDTH.get(c,0) for c in l)
def width(tok):return sum(NAME if 0x13<=c<=0x20 else WIDTH.get(c,0) for c in tok)
class Unknown(Exception):pass
number=[]
def items(b):
    """DS string -> list of tokens: ('w', bytes) word, 'sp', 'nl', 'page', 'title', 'opt'"""
    out=[];w=bytearray();quote=False;i=0
    def flush():
        nonlocal w
        if w:out.append(('w',bytes(w)));w=bytearray()
    while i<len(b):
        c=b[i]
        if c==2:pass
        elif c==17:flush();out.append('nl')
        elif c==0xC5:
            i+=1;d=b[i]
            if 0xB7<=d<=0xBD:w.append(0x13+d-0xB7)
            elif d==0xBE:w.append(0x20)
            elif d==0xBF:
                flush();out.append('page')
                if i+1<len(b) and b[i+1]==17:i+=1
            elif d==0xAF:w.append(number.pop(0) if number else 0x0D)      # a number; compose() is told which kind the original line has
            else:raise Unknown(f'c5 {d:02x}')
        elif c==0xC6:
            i+=1;d=b[i]
            if d==0x80:flush();out.append('title')
            elif d==0x81:w.append(0x1F)
            elif d in(0x82,0x83,0x84):w.append(0x1B+d-0x82)
            elif d in(0x92,0x93):                             # inside an answer: the DS's button shows it in two parts
                flush();out.append('sp')
            elif 0x8A<=d<=0x91:
                flush()
                if d%2==0:out.append('opt')
            elif d==0x95:                                   # pause: digits up to c6 96
                n='';i+=1
                while b[i]!=0xC6:n+=CODES[b[i]];i+=1
                i+=1;w+=bytes([3,int(n,16) if n else 0])                    # hexadecimal ("0b")
            elif d==0x98:w+=bytes([3,0])
            elif d==0x88:w.append(0x1A)                        # Crono's short name, as Ayla and the frightened Marle use it
            elif d==0x97:flush();out.append('clear')           # new box without waiting for a button
            elif 0x99<=d<=0x9C:w.append(CHAR['ABXY'[d-0x99]])
            else:raise Unknown(f'c6 {d:02x}')
        elif c==0x38:                                          # narrow space: at the start of a line it sets the line in, further on it parts two columns ("Laugh    A Button", Bekkler)
            flush();out.append('sp' if next((q for q in reversed(out) if q!='in'),'nl') not in('nl','page','title','opt','clear') else 'in')
        elif c==0x62:w.append(0xEE)                            # note
        elif c==0xC2:i+=1;flush();out.append('sp')
        elif c==0x56:                                          # dash
            n=b[i+1:i+3]+b'\2\2'
            if n[0] in(2,17) or CODES.get(n[0]) in('!','?') or n[0]==0xC5 and n[1]==0xBF or n[0]==0xC6 and 0x95<=n[1]<=0x98:w.append(0xEB)      # someone breaks off ("I'm not-!"): it belongs to the word
            else:flush();out+=['sp',('w',b'\xeb'),'sp']
        elif c in(0x70,0x75,0x76,0x7a,0x7e,0x7f):flush();out.append('sp')    # column spacing in the Arena's price list
        elif c in CODES:
            t=CODES[c]
            if t==' ':flush();out.append('sp')
            elif t=='+' and CODES.get(b[i+1] if i+1<len(b) else None)=='C':pass      # the DS's picture of the Control Pad before its name
            elif t=='"':w.append(0xE2 if quote else 0xE1);quote=not quote
            elif t in CHAR:w.append(CHAR[t])
            else:raise Unknown(f'sign {t!r}')
        else:raise Unknown(f'{c:02x}')
        i+=1
    flush();return out
MAX=232        # the original game's own lines stop here (9,752 of 9,924; the rest are effects)
DSMAX=300      # a DS line this wide was full; a shorter one that had room for the next word was ended on purpose
def limit():return MAX
ENDS=b'\xde\xdf\xe8\xf1\xe2\xe6\xe3\xf2'      # ! ? . ... " ) : * end a sentence
def who(l):
    """does the line begin with a speaker (Name: ...)?"""
    i=l.find(0xE3);return 0<i<14 and l[i+1:i+2] in(b'\xef',b'')
SLIPS={bytes(CHAR[c] for c in a):bytes(CHAR[c] for c in b) for a,b in (('SECUIRTY','SECURITY'),)}      # misprints of the DS's own script (room 622, five times); no other was found among its 1868 words
def compose(b):
    """SNES bytes, before word packing, without the end mark. A line of the DS that ends with its sentence keeps its end, unless the text needs fewer windows when it goes on in the same line"""
    import classic;b=classic.rename(b);z=_compose(b,False);c=compose.choice;n=lambda z:len(re.split(b'[\x09-\x0c]',z));y=_compose(b,True)
    if n(y)<n(z):return y
    compose.choice=c;return z
def _compose(b,dense):
    compose.choice=None                                       # (first, last) answer line of the last page
    M=limit();T=items(b);choice='opt' in T;pages=[[]];line=[];wide=0;title=False;pend=False;opts=0;soft=set()        # soft: pages that open without a button press
    def end():
        nonlocal line,wide,title,pend
        l=b''.join(line);pages[-1].append(Title(l) if title and line else l);line=[];wide=0;title=False;pend=False
    # the original's style: someone speaking ("Name: ...") has every following line indented, narration none
    head=bytearray()
    for t in T:
        if isinstance(t,tuple):head+=t[1]
        elif t in('nl','page','clear','opt','title'):break
    speaks=0xE3 in head and head.index(0xE3)<14
    if speaks:M-=INDENT
    T=[y for x in T for y in ([('w',z) for z in re.findall(b'[^\xeb]*\xeb|[^\xeb]+',x[1])] if isinstance(x,tuple) and width(x[1])>M else [x])]      # a word wider than the window may break after a hyphen (great-great-...-grandfather)
    T=[(x[0],SLIPS.get(x[1],x[1])) if isinstance(x,tuple) else x for x in T]
    n=len(T);dsw=0;cut=False                                    # cut: this DS line did not fit and goes on in a second line
    for k,t in enumerate(T):
        if t in('nl','page','clear','title'):done=dsw;dsw=0
        elif t=='sp':dsw+=SPACE
        elif isinstance(t,tuple):dsw+=width(t[1])
        if t in('page','clear'):
            if line:end()
            title=False
            if pages[-1]:pages.append([])
            if t=='clear':soft.add(len(pages)-1)
            if k+1<n and T[k+1]=='nl':T[k+1]=None
        elif t=='title':
            if line:end()
            title=True
            if k+1<n and T[k+1]=='nl':T[k+1]=None
        elif t=='opt':
            if line:end()
            line=[b'\xef\xef\xef'];wide=3*SPACE;opts+=1
        elif t in('sp','in',None):pend=pend or t=='sp'
        elif t=='nl':
            nxt=next((x for x in T[k+1:] if isinstance(x,tuple)),None);last=line[-1][-1] if line and line[-1] else 0
            full=nxt and done+SPACE+width(nxt[1])>DSMAX
            small=nxt and nxt[1][:1]>=b'\xba' and nxt[1][:1]<=b'\xd3'             # a small letter: the sentence goes on
            goes=nxt and (last not in ENDS and (cut or small) or dense and last in ENDS and not who(nxt[1]+b'\xef'))      # in mid-sentence the next line follows at once: our window breaks elsewhere than the DS's
            if opts or title or not line or not(full or goes):keep=title;end() if line else None;title=keep        # opts: among the answers every line stands for itself; title: the DS centres every line up to the next page
            else:pend=True
            cut=False
        else:
            x=t[1];w=width(x)
            if line and wide+(SPACE if pend else 0)+w>M:keep=title;end();title=keep;cut=True
            if opts and not line:line=[b'\xef'*5];wide=5*SPACE;pend=False       # an answer goes on in the next line
            if line and pend and line[-1]!=b'\xef\xef\xef':line.append(b'\xef');wide+=SPACE
            line.append(x);wide+=w;pend=False
    if line:end()
    for p in pages:even(p,M);p[:]=[middle(l) if isinstance(l,Title) else l for l in p]
    if choice:
        p=pages[-1];first=next(i for i,l in enumerate(p) if l[:3]==b'\xef\xef\xef');ask,answers=p[:first],p[first:]
        room=LINES-len(answers)
        if len(ask)>room:                                     # question too long for the answers' page: break it after a sentence if possible
            cut=next((i for i in range(len(ask)-1,len(ask)-room-1,-1) if i>0 and ask[i-1][-1:] in(b'\xde',b'\xdf',b'\xe8',b'\xf1',b'\xe2')),len(ask)-room);pages[-1:]=[ask[:cut],ask[cut:]+answers];ask=ask[cut:]
        rows=[l[:3]==b'\xef\xef\xef' and l[3:4]!=b'\xef' for l in answers];assert len(answers)<=LINES and sum(rows)==opts and all(rows[:opts]),('answers of more than one line',b)
        compose.choice=(len(ask),len(ask)+opts-1)
    out=[];gentle=set()
    for q,p in enumerate(pages):
        if q in soft:gentle.add(len(out))
        while len(p)>LINES:
            cut=next((i for i in range(LINES,1,-1) if p[i-1][-1:] in(b'\xde',b'\xdf',b'\xe8',b'\xf1',b'\xe2')),LINES-1 if len(p)==LINES+1 else LINES);out.append(p[:cut]);p=p[cut:]      # never the last words of a sentence alone in a window
        if p:out.append(p)
    nl=b'\x06' if speaks else b'\x05';z=bytearray()
    for i,p in enumerate(out):
        first=speaks and not who(p[0]) and not isinstance(p[0],Mid)                            # another speaker inside the text begins at the margin, like the first
        if i:z+=(b'\x0a' if first else b'\x09') if i in gentle else b'\x0c' if first else b'\x0b'
        for j,l in enumerate(p):
            if isinstance(l,Mid):z+=b'\x05' if j else b''
            elif j:z+=b'\x06' if l[:3]==b'\xef\xef\xef' else b'\x05' if speaks and who(l) else nl             # answers always indented, as in the original: room for the hand
            elif l[:3]==b'\xef\xef\xef':z+=b'\xef\xef\xef'                  # an answer in the first line has no line break to indent it
            z+=l
    return bytes(z).replace(b'\xe8\xe8\xe8',b'\xf1')
BY=collections.defaultdict(list)
for _i,_x in enumerate(s.WORDS):
    if len(_x)>1:BY[_x[0]].append((_x,0x21+_i))
def pack(b):
    """fewest bytes with the word table (codes keep their operand)"""
    n=len(b);cost=[0]*(n+1);step=[None]*n;lock=set();i=0
    while i<n:
        if b[i] in s.ARGS:lock.add(i+1);i+=1
        i+=1
    for i in range(n-1,-1,-1):
        cost[i]=1+cost[i+1];step[i]=(1,None)
        if i in lock:continue
        for x,c in BY.get(b[i],()):
            if b.startswith(x,i) and 1+cost[i+len(x)]<cost[i]:cost[i]=1+cost[i+len(x)];step[i]=(len(x),c)
    o=bytearray();i=0
    while i<n:l,c=step[i];o+=b[i:i+1] if c is None else bytes([c]);i+=l
    return bytes(o)
if __name__=='__main__':
    print('space',SPACE,'name',NAME,'widest line',limit(),'widths',[WIDTH[c] for c in range(0xA0,0xC0)])
    bad=collections.Counter();tot=raww=0;big=[]
    for t,f in FILE.items():
        for i,b in enumerate(raw(f)):
            if not b:continue
            try:c=compose(b)
            except Unknown as x:bad[str(x)]+=1;continue
            z=pack(c);tot+=len(z)+3;raww+=len(c)
            for p in re.split(b'[\x09-\x0c]',c):
                q=re.split(b'[\x05\x06]',p)
                if len(q)>LINES or max(map(width,q))>limit():big.append((f,i,len(q),max(map(width,q))))
    print('packed',tot,'from',raww,'not converted',dict(bad),'too big',big[:8],len(big))
    for f,i in (('exms3',20),('exms3',60),('exms1',12),('exms1',140),('exms2',200),('exms0',1),('exms3',113)):print(f,i,'|',s.show(compose(raw(f)[i])).replace('{05}','\n          ').replace('{0c}','\n      --- '))
