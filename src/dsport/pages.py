"""The finished pages of the Extras (layout: 28 rows of 32 letters on the 8 x 8 font, colours): read, written on, packed again and put into free places of the ROM.
A page has six bytes at $410000 + 6 * (number - 1100h): address of the layout, address of its picture. A layout: size of the picture, its first cell, width and height, then the packed
colours (256), low bytes and high bytes of the tile map (1024 each); copies may reach into the dictionary at $420000 (src/zpack.asm). pack() here writes the same stream as src/zpack.cjs,
a little longer, without node."""
import sys,re,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import zpack
DICT,DICTLEN=0x420000,0x900;ROWS=28
TABLEEND=0x413000                                    # the pages' pointers lie at 410000-412FFF: FF there is no free space (whoever looks for free space begins here)
f=lambda a:a-0xc00000 if a>=0xc00000 else a
def bits(v):
    """gamma code of v as a list of bits: 0 and a bit of v for each place below the first, then 1"""
    return [x for c in bin(v)[3:] for x in(0,int(c))]+[1]
def cost(v):return 2*v.bit_length()-1
def pack(data,dictionary):
    """best way through by cost in bits (all matches by chains of three equal bytes; states: behind letters or behind a copy)"""
    b=dictionary+data;s=len(dictionary);n=len(b);nxt={};prev=[-1]*n;inf=1<<30
    for i in range(n-2):k=b[i:i+3];prev[i]=nxt.get(k,-1);nxt[k]=i
    # best[i]: (cost, kind, length, distance, last distance) of the cheapest way to have written b[s:i]
    best=[(inf,)]*(n+1);best[s]=(0,'',0,0,1)
    lit=[None]*(n+1)                                          # cheapest way that ends in letters: (cost, start of the run, last distance)
    for i in range(s,n):
        c=best[i]
        if c[0]<inf and c[1]!='l':                               # begin a run of letters here
            for m in(1,2,3,4,6,8,12,16,24,32,48,64):
                if i+m>n:break
                v=c[0]+1*(c[1]!='')+cost(m)+8*m
                if v<best[i+m][0]:best[i+m]=(v,'l',m,0,c[4],i)
        if c[0]>=inf:continue
        if c[1]=='l':                                              # or let the run that ends here go on
            a=c[5];m0=c[2];w=best[a][0]+1*(best[a][1]!='')
            for m in(m0+1,m0+2,m0+8,m0+64):
                if a+m>n:break
                v=w+cost(m)+8*m
                if v<best[a+m][0]:best[a+m]=(v,'l',m,0,c[4],a)
        # the last distance again: only behind letters
        if c[1]=='l' and i-c[4]>=0:
            d=c[4];m=0
            while i+m<n and b[i+m]==b[i+m-d]:m+=1
            for q in {m,*(x for x in(1,2,3,4,8) if x<m)} if m else ():
                v=c[0]+1+cost(q)
                if v<best[i+q][0]:best[i+q]=(v,'r',q,d,d,i)
        if i+2<n:
            j=prev[i];seen=0;longest=2
            while j>=0 and seen<48:
                d=i-j;m=3
                if m>longest or b[i:i+longest+1]==b[j:j+longest+1]:
                    while i+m<n and b[i+m]==b[j+m]:m+=1
                    if m>longest or seen==0:
                        longest=max(longest,m)
                        for q in {m,min(m,3),min(m,4),min(m,6),min(m,10)}:
                            v=c[0]+1+cost((d-1>>7)+1)+8+cost(q-1)-1
                            if v<best[i+q][0]:best[i+q]=(v,'n',q,d,d,i)
                j=prev[j];seen+=1
        if i+1<n and i>=1:                                         # runs of one byte
            pass
    way=[];i=n
    while i>s:way.append((best[i][5],best[i]));i=best[i][5]
    way.reverse();out=bytearray();mask=[0,0]                      # place of the open byte of bits, bits left in it
    def bit(x):
        if not mask[1]:mask[0]=len(out);out.append(0);mask[1]=8
        mask[1]-=1;out[mask[0]]|=x<<mask[1]
    def new(d,q):
        for x in bits((d-1>>7)+1):bit(x)
        g=bits(q-1);out.append((127-(d-1&127))<<1|g[0])
        for x in g[1:]:bit(x)
    assert way and way[0][1][1]=='l'
    kind=''
    for i,(_,k,q,d,*_) in way:
        if k=='l':
            if kind:bit(0)                                        # behind a copy: letters
            for x in bits(q):bit(x)
            out+=b[i:i+q]
        elif k=='r':
            bit(0)
            for x in bits(q):bit(x)
        else:bit(1);new(d,q)
        kind=k
    bit(1)
    for x in bits(256):bit(x)
    return bytes(out)
class Page:
    """a layout that can be written on"""
    def __init__(s,rom,n):
        s.n=n;x=0x410000+6*(n-0x1100);s.at=int.from_bytes(rom[x:x+3],'little');s.image=int.from_bytes(rom[x+3:x+6],'little');p=f(s.at);s.head=bytes(rom[p:p+6])
        o,s.end=zpack.unpack(rom,p+6,bytes(rom[DICT:DICT+DICTLEN]));s.colours=o[:256];s.low=bytearray(o[256:1280]);s.high=bytearray(o[1280:2304]);assert len(o)==2304
    def row(s,y):return ''.join(chr(c) if 32<=c<127 else ' ' for c in s.low[32*y:32*y+32])
    def clear(s,y0,y1,x0=1,x1=31):
        for y in range(y0,y1+1):s.low[32*y+x0:32*y+x1]=s.high[32*y+x0:32*y+x1]=bytes(x1-x0)
    def put(s,x,y,t,colour=0):
        assert 0<=y<ROWS and x+len(t)<=32,(hex(s.n),x,y,t)
        for i,c in enumerate(t):assert 32<=ord(c)<127,(t,c);s.low[32*y+x+i]=ord(c);s.high[32*y+x+i]=colour
        return x+len(t)
    def data(s):return bytes(s.colours+s.low+s.high)
def wrap(t,width,first=None):
    """lines of at most width letters; first: width of the first one"""
    out=[''];w=first or width
    for q in t.split():
        if out[-1] and len(out[-1])+1+len(q)>w:out.append('');w=width
        out[-1]+=(' ' if out[-1] else '')+q
    return out
if __name__=='__main__':
    import time,random
    rom=(Path(__file__).resolve().parents[2]/'build'/'rooms.sfc').read_bytes();D=rom[DICT:DICT+DICTLEN];t=time.time();a=c=0
    for n in random.Random(2).sample(range(0x1140,0x13c1),40):
        p=Page(rom,n);z=pack(p.data(),D);assert zpack.unpack(z,0,D)==(p.data(),len(z)),hex(n);a+=p.end-f(p.at)-6;c+=len(z)
    print('40 pages: zpack.cjs',a,'bytes, here',c,'| %.1f s'%(time.time()-t))
