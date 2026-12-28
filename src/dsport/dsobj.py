"""The DS's sprite files (NCGR tiles, NCER frames, NANR animations, NCLR colours) as plain data."""
import struct
from functools import lru_cache
from roms import ds,FILES
_names={k.lower():k for k in FILES}
def lz10(b):
    if b[:1]!=b'\x10':return b
    n=int.from_bytes(b[1:4],'little');o=bytearray();p=4
    while len(o)<n:
        f=b[p];p+=1
        for j in range(8):
            if len(o)>=n:break
            if f<<j&128:
                a,c=b[p],b[p+1];p+=2;d=((a&15)<<8|c)+1
                for _ in range((a>>4)+3):o.append(o[-d])
            else:o.append(b[p]);p+=1
    return bytes(o)
def there(name):return name.lower() in _names
@lru_cache(None)
def data(name):return lz10(ds(_names[name.lower()]))
def _block(b,tag):
    p=16
    while p<len(b):
        n=struct.unpack_from('<I',b,p+4)[0]
        if b[p:p+4]==tag:return b[p+8:p+n]
        p+=n
    raise KeyError(tag)
SIZE=(((8,8),(16,16),(32,32),(64,64)),((16,8),(32,8),(32,16),(64,32)),((8,16),(8,32),(16,32),(32,64)))
@lru_cache(None)
def colours(name):
    q=_block(data(name),b'TTLP');n,at=struct.unpack_from('<II',q,8);return struct.unpack_from(f'<{(len(q)-at)//2}H',q,at)
@lru_cache(None)
def tiles(name):
    """(bytes of the tiles, bytes per step of a sprite's tile number, 8 bits a pixel?, laid out as a picture?)"""
    q=_block(data(name),b'RAHC');h,w,fmt,mode,lin,size,at=struct.unpack_from('<HHIIIII',q)
    return q[at:at+size],{0:32,0x10:32,0x100010:64,0x200010:128,0x300010:256}.get(mode,32),fmt==4,bool(lin&255),w,h
@lru_cache(None)
def frames(name):
    """[ [ (x, y, width, height, (tile number, first tile of the frame), flip x, flip y, palette, priority) ] ]"""
    q=_block(data(name),b'KBEC');n,ext,at,_,move=struct.unpack_from('<HHIII',q);step=16 if ext&1 else 8;base=at+n*step;o=[]
    if move:table=move+struct.unpack_from('<I',q,move+4)[0]                                   # each frame's tiles are copied from elsewhere in the file
    for k in range(n):
        start=struct.unpack_from('<I',q,table+8*k)[0]//32 if move else 0
        c,_,p=struct.unpack_from('<HHI',q,at+k*step);l=[]
        for j in range(c):
            a,b,t=struct.unpack_from('<HHH',q,base+p+6*j);w,h=SIZE[a>>14][b>>14];y=a&255;x=b&511
            if a&0x300==0x200:continue
            l.append((x-512 if x>255 else x,y-256 if y>127 else y,w,h,(t&1023,start),b>>12&1 if not a&256 else 0,b>>13&1 if not a&256 else 0,t>>12,t>>10&3))
        o.append(l)
    return o
@lru_cache(None)
def moves(name):
    """[ (loop kind, [ (frame, ticks, dx, dy) ]) ]"""
    q=_block(data(name),b'KNBA');n,_,s,f,d=struct.unpack_from('<HHIII',q);o=[]
    for k in range(n):
        c,first,kind,mode,at=struct.unpack_from('<HHIII',q,s+16*k);l=[]
        for j in range(c):
            p,t,_=struct.unpack_from('<IHH',q,f+at+8*j);e=kind&0xffff;v=struct.unpack_from('<H',q,d+p)[0];x=y=0
            if e==1:x,y=struct.unpack_from('<hh',q,d+p+12)
            elif e==2:x,y=struct.unpack_from('<hh',q,d+p+4)
            l.append((v,t,x,y))
        o.append((mode,l))
    return o
def picture(tiles_,frame,size=128,at=(64,96)):
    """{(x,y): colour number, 16 a palette} of one frame, the first sprite on top"""
    b,step,deep,flat,w0,_=tiles_;o={}
    for x,y,w,h,(t,start),fx,fy,pal,_p in reversed(frame):
        for j in range(h):
            for i in range(w):
                a,c=(w-1-i if fx else i),(h-1-j if fy else j);k=(c//8*(w//8)+a//8)*64+(c%8)*8+a%8
                if deep:v=b[start*32+t*step+k] if start*32+t*step+k<len(b) else 0
                else:
                    q=start*32+t*step+k//2;v=b[q]>>4*(k&1)&15 if q<len(b) else 0
                if v:o[x+i,y+j]=v+(0 if deep else 16*pal)
    return o
