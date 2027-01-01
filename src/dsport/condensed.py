"""Two condensed sets of the game's own text letters, so that the DS's longer descriptions and enemy messages stand in the SNES's one-line windows unshortened.
Set 0 is the game's letters with one dot less between the strokes, made from the original's pictures; set 1 has slimmer small letters, drawn here. Height, strokes and shadow are the game's.
A line that is too wide for its window in the usual letters takes the first set in which it fits."""
import re
from roms import SNES
import dialog
def ink(c):
    """an original letter as rows of # and ., without shadow"""
    a=0x3f2060+24*c;b=0x3f3860+24*(c>>1);o=[]
    for y in range(12):
        v=[(SNES[a+2*y]>>(7-x)&1)+2*(SNES[a+2*y+1]>>(7-x)&1) for x in range(8)];p,q=SNES[b+2*y],SNES[b+2*y+1]
        if c&1:p,q=p<<4&255,q<<4&255
        v+=[(p>>(7-x)&1)+2*(q>>(7-x)&1) for x in range(4)];o.append(''.join('#' if k==3 else '.' for k in v))
    w=max((len(r.rstrip('.')) for r in o),default=0);return [r[:w] for r in o]
def own(t,top):
    """a letter drawn here: rows from row <top> on, "3*##.#" for three alike"""
    r=[]
    for p in t.split():
        n,_,q=p.rpartition('*');r+=[q]*int(n or 1)
    w=len(r[0]);assert all(len(q)==w for q in r) and top+len(r)<=12,t;return ['.'*w]*top+r+['.'*w]*(12-top-len(r))
CUT='abdeghnopquvxyABCDGHOPQRUVXJ0689'              # two strokes with two dots between them: the second one goes
SET0={'j':own('.## .## ... 6*.## #.# ##.'.replace('... 6*.## #.# ##.','6*.## .## ##.'),0),'-':own('####',4),'z':own('##### ...## ..##. .##.. ##... #####',2),'Z':own('##### ...## ...## ..##. .##.. ##... ##... #####',0),'2':own('.###. #..## ...## ...## ..##. .##.. ##... #####',0),'3':own('##### ...## ..##. .###. ...## ...## #..## .###.',0),
 '5':own('##### ##... ##... ####. ...## ...## #..## .###.',0),'7':own('##### ...## ...## ...## ..##. ..##. .##.. .##..',0),'?':own('.###. #..## ...## ..##. .##.. .##.. ..... .##.. .##..',0),'k':own('2*##... 2*##.## 2*####. 2*##.##',0),
 'm':own('#######. 5*##.##.##',2),'w':own('5*##.##.## .######.',2),'W':own('7*##.##.## .######.',0),'M':own('##...## ###.### 2*####### ##.#.## 3*##...##',0),'N':own('##..## 2*###.## 2*###### 2*##.### ##..##',0),
 'c':own('.### ##.. ##.. ##.. ##.. .###',2),'f':own('.### ##.. #### 5*##..',0),'r':own('##.# ###. 4*##..',2),'s':own('.### ##.. ###. .### ..## ###.',2)}
SET1={'-':own('###',4),'r':own('### 5*##.',2),'a':own('###. ..## .### 2*#.## .###',2),'b':own('2*##.. ###. 4*##.# ###.',0),'c':own('.### 4*##.. .###',2),'d':own('2*..## .### 4*#.## .###',0),'e':own('.##. ##.# #### 2*##.. .###',2),'f':own('.## ##. ### 5*##.',0),
 'j':own('.## ... 7*.## ##.',0),'g':own('.### 4*#.## .### 2*..## ###.',2),'h':own('2*##.. ###. 5*##.#',0),'k':own('2*##.. 2*##.# 2*###. 2*##.#',0),'m':own('#####. 5*##.#.#',2),'n':own('###. 5*##.#',2),'o':own('.##. 4*##.# .##.',2),'p':own('###. 4*##.# ###. 2*##..',2),
 'q':own('.### 4*#.## .### 2*..##',2),'t':own('2*##. ### 4*##. .##',0),'u':own('5*##.# .###',2),'v':own('4*##.# ###. .#..',2),'w':own('4*##.#.# ###### .#.##.',2),'x':own('2*##.# 2*.##. 2*##.#',2),'y':own('5*#.## .### 2*..## ###.',2),'z':own('#### ..## .##. 2*##.. ####',2)}
SPACE,THIN=0xef,0xf3                               # THIN: a sign the original's texts do not use, here a space of two dots
def sets():
    """[{code: (width, rows of ink)}] for the two sets"""
    C=dialog.CHAR;out=[]
    for k in (0,1):
        g={}
        for ch,c in C.items():
            if not ch.isascii() or c==SPACE:continue
            r=SET1.get(ch) if k else None
            r=r or SET0.get(ch) or ([q[:3]+q[4:] for q in ink(c)] if ch in CUT else ink(c))
            w=len(r[0]);gap=dialog.WIDTH[c]-len(ink(c)[0])                                   # dots behind the letter as in the original: its shadow, sometimes one more
            g[c]=(w+min(gap,1),r)
        g[SPACE]=(3,['']*12);g[THIN]=(2,['']*12);out.append(g)
    return out
SETS=sets()
def colours(r):
    """rows of colour numbers, 12 wide: 3 letter, 1 shadow beside or below it, 2 at the corner"""
    on=lambda x,y:0<=y<12 and 0<=x<len(r[y]) and r[y][x]=='#'
    return [[3 if on(x,y) else 1 if on(x-1,y) or on(x,y-1) else 2 if on(x-1,y-1) else 0 for x in range(12)] for y in range(12)]
def width(z,k):return sum(NAMES if 0x13<=c<=0x20 else SETS[k][c][0] for c in z)
NAMES=5*max(SETS[0][c][0] for c in range(0xA0,0xD4))        # a hero's name, always in the first set
def fit(z,limit):
    """(set, line) for a line of the game's letter codes that is too wide in the usual ones"""
    for k,t in ((0,z),(1,z),(1,z.replace(bytes([SPACE]),bytes([THIN])))):
        if width(t,k)<=limit:return k,t
class Lines:
    """The lines drawn with condensed letters: letters, table and lines in one block of ROM. In a string they are codes 10 nn (names.asm, CondensedLine):
    line nn of the table, from E0 on a hero's name. No nn is 0, which would look like the end of a string."""
    SIZE=0x3800
    def __init__(s,at):assert at&0xffff<=0x10000-s.SIZE and 0x400000<=at<0x7e0000;s.at=at;s.of={};s.log=[]
    def put(s,z,limit,most=None):
        """the string for a line, without its end; most: dots it may have if nothing else helps"""
        q=fit(z,limit) or fit(z,most or limit);assert q,('too wide even so',width(z.replace(bytes([SPACE]),bytes([THIN])),1),limit,z.hex());k,t=q;s.log.append((k,width(t,k)));o=b''
        for p in re.findall(rb'[\x13-\x19]|[^\x13-\x19]+',t):o+=b'\x10'+bytes([0xE0+p[0]-0x13] if p[0]<0x20 else [s.of.setdefault((k,p),len(s.of)+1)])
        assert len(s.of)<0xDF;return o
    def block(s):
        """(bytes, asar defines)"""
        out=bytearray();D={'cbank':s.at>>16}
        for k,g in enumerate(SETS):
            D[f'cfont{k}']=(s.at+len(out)-24*0xA0)&0xffff;a=bytearray(24*96);b=bytearray(24*48);w=bytearray(96)
            for c,(n,r) in g.items():
                w[c-0xA0]=n
                for y,q in enumerate(colours(r)):
                    for x,v in enumerate(q):
                        for bit in (0,1):
                            if v>>bit&1:
                                if x<8:a[24*(c-0xA0)+2*y+bit]|=128>>x
                                else:b[24*(c-0xA0>>1)+2*y+bit]|=(8 if c&1 else 128)>>x-8        # dots 9 to 12: two letters share a byte
            out+=a;D[f'cmore{k}']=(s.at+len(out)-24*0x50)&0xffff;out+=b;D[f'cwide{k}']=s.at+len(out);out+=w
        D['cptr']=s.at+len(out);t=len(out);out+=bytes(2*len(s.of)+2)
        for k in (0,1):
            if k:D['csplit']=(s.at+len(out))&0xffff
            for (j,z),n in s.of.items():
                if j==k:out[t+2*n:t+2*n+2]=((s.at+len(out))&0xffff).to_bytes(2,'little');out+=bytes([len(z)])+z
        D['ccode']=s.at+len(out);assert len(out)+0x100<=s.SIZE,len(out);return bytes(out),D               # 256 bytes for the routines of names.asm
def read(rom,at,split,table,n):
    """line n of the block in a ROM: (set, letter codes), for the tests"""
    p=at&0xff0000|int.from_bytes(rom[table+2*n:table+2*n+2],'little');return int((p&0xffff)>=split),rom[p+1:p+1+rom[p]]
