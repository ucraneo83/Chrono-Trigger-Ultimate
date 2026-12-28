"""How map pieces (16x16) are built from 8x8 tiles, in both editions. DS: one ChipTable file per room, 3 bytes a tile; SNES: one table per tile set, 2 bytes."""
import sys,struct
from pathlib import Path
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).parent))
from roms import *
def to_snes(b):
    """DS: tile, pppp vhcc, priority -> SNES vhopppcc word. Room tiles start at 0 on the DS and at $100 on the SNES."""
    t,a,o=b;n=(t|(a&3)<<8)+0x100;assert n<0x400 and a>>4<8,(hex(n),b.hex());return bytes([n&255,(a&8)<<4|(a&4)<<4|(o&1)<<5|(a>>4)<<2|n>>8])
def chip_file(room):return int.from_bytes(ds_room(room)[2:4],'little')
@lru_cache(None)
def _pairs():
    """(original set, DS tile entry) -> how often each SNES entry stands for it, piece by piece in the tables both games share"""
    import collections
    D=collections.defaultdict(collections.Counter);seen=set()
    for r in range(0x1f0):
        s=SNES[0x360001+14*r];f=chip_file(r)
        if s==255 or (s,f) in seen or f'PS_BIN/ChipTable/ChipTable_{f:04d}.dat' not in FILES:continue
        seen.add((s,f));z=ds(f'PS_BIN/ChipTable/ChipTable_{f:04d}.dat');S=snes_pieces(s)
        for i in range(min(512,len(S))):
            for k in range(4):D[s,z[12*i+3*k:12*i+3*k+3]][S[i][2*k:2*k+2]]+=1
    return D
def _plain(b):
    try:return to_snes(b)
    except AssertionError:return None
@lru_cache(None)
def learned():
    """the entries that differ: the DS's copies of animated tiles (from $300) and its colour rows 8-10 find the SNES's animated tiles and rows"""
    return {k:c.most_common(1)[0][0] for k,c in _pairs().items() if _plain(k[1]) not in c}
@lru_cache(None)
def animated():
    import json
    return {int(k,16):set(v) for k,v in json.loads(Path(__file__).with_name('animated.json').read_text()).items()}          # tests/animated_places.py
def clash(room,b,n):
    """a still tile on a place that only the SNES animates: the DS moved that animation up to its own tiles from $300 and shows the still one here"""
    s=ds_room(room)[10];return n in animated().get(s,()) and n in _moved_up().get(s,()) and (s,b) not in _pairs()
@lru_cache(None)
def _moved_up():
    out={}
    for (s,b),e in learned().items():
        if b[0]|(b[1]&3)<<8>=0x2fc:out.setdefault(s,set()).add((e[0]|(e[1]&3)<<8)-0x100)
    return out
@lru_cache(None)
def learned_rows():
    """(original set, DS colour row 8-10) -> the SNES row it stands for most often"""
    import collections
    R=collections.defaultdict(collections.Counter)
    for (s,b),e in learned().items():
        if b[1]>>4>7:R[s,b[1]>>4][e[1]>>2&7]+=1
    return {k:c.most_common(1)[0][0] for k,c in R.items()}
@lru_cache(None)
def rows(room):
    """the DS's colour rows 8-10 in a room: ({row: SNES row}, {SNES row: DS row whose colours go there}). First choice the row learned from
    the shared tables, then one with the same colours for the pixels in question, then a row the room does not use."""
    d=ds_room(room);z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');need={};busy=set()
    for x in used(room):
        for k in range(4):
            b=z[12*x+3*k:][:3];t=tile(d[1],b[0]|(b[1]&3)<<8);q=learned().get((d[10],b))
            if t==BLANK:continue
            if q:busy.add(q[1]>>2&7)
            elif b[1]>>4>7:need.setdefault(b[1]>>4,set()).update(t)
            else:busy.add(b[1]>>4)
    p=ds(f'Map/Bg/BgPlt_{d[5]:04d}_ncl.bin')[8:];c=lambda q,i:int.from_bytes(p[32*q+2*i:32*q+2*i+2],'little')&0x7fff;out={};new={}
    for h,px in sorted(need.items()):
        q=learned_rows().get((d[10],h)) or next((q for q in range(1,8) if all(c(q,i)==c(h,i) for i in px if i)),None)
        if q is None:
            q=next((q for q in range(1,8) if q not in busy),None)
            if q:new[q]=h;busy.add(q)
            elif len(px-{0})>1:                                  # every row is taken: the one with the nearest colours
                far=lambda q:sum(abs((c(q,i)>>s&31)-(c(h,i)>>s&31)) for i in px if i for s in (0,5,10))/3/len(px-{0});q=min(range(1,8),key=far);print(f'room {room}: colour row {h} shown with row {q}, {far(q):.1f} of 31 steps off on average')
        out[h]=q
    return out,new
@lru_cache(None)
def solid(room,h,i):
    """(tile, row) of a one-colour tile of the room's set nearest to colour i of row h"""
    d=ds_room(room);z=ds(f'Map/Bg/BgPlt_{d[5]:04d}_ncl.bin')[8:];c=lambda q,i:int.from_bytes(z[32*q+2*i:32*q+2*i+2],'little')&0x7fff
    far=lambda a,b:sum(abs((a>>s&31)-(b>>s&31)) for s in (0,5,10));w=c(h,i)
    return min((far(c(q,tile(d[1],n)[0]),w),n,q) for n in range(0x2fc) if there(d[1],n+0x100) and len(set(tile(d[1],n)))==1 and tile(d[1],n)[0] for q in range(1,8))
def used(room):
    """numbers (0-511) of the pieces the room's map shows. Bit 0 of a cell's first property byte puts layer 1's piece in the upper half
    of the table, bit 1 layer 2's (the engine: C07627, C07672 and their twins)."""
    from restore import decode,dmap
    _,dims,L,C=decode(dmap(int.from_bytes(ds_room(room)[8:10],'little')));u={0,256}                 # scripts clear cells to piece 0
    for i in (0,1):
        w,h=dims[i]
        for p,x in enumerate(L[i]):
            q=p//w*dims[0][0]+p%w if p%w<dims[0][0] else -1
            if dims[i]==dims[0] and q<len(C):u.add(x+256*(C[q][0]>>i&1))
            else:u|={x,x+256}
    # scripts copy cells (E4, E5: x1 y1 x2 y2 to x y): a copied number may meet a cell with the other property bit
    from events import parse,ds_len
    _,_,c,at=parse(ds_event(int.from_bytes(ds_room(room)[12:14],'little')),ds_len)
    for p in at:
        if c[p] in(0xe4,0xe5):
            x1,y1,x2,y2=c[p+1:p+5]
            for i in (0,1):
                w,h=dims[i]
                for y in range(y1,y2+1):
                    for x in range(x1,x2+1):
                        if x<w and y<h:u|={L[i][y*w+x],L[i][y*w+x]+256}
    return u
@lru_cache(None)
def moved(room):
    """tiles the SNES has no room for (DS numbers from $2FC): ({DS number: place}, pack position, tiles of that pack with them put in).
    They go where this room uses nothing, all into one pack."""
    d=ds_room(room);s=d[1];z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');X=set();N=set()
    for x in used(room):
        for k in range(4):
            b=z[12*x+3*k:][:3];n=b[0]|(b[1]&3)<<8
            if tile(s,n)==BLANK:continue
            q=learned().get((d[10],b))
            if q:N.add((q[0]|(q[1]&3)<<8)-0x100)
            else:(X if n>=0x2fc or clash(room,b,n) else N).add(n)
    if not X:return {},None,None
    free=lambda k:[n for n in range(128*k+1,128*k+128) if n not in N and n not in animated().get(d[10],())]
    k=max((k for k in range(5) if packs(s)[k]!=255),key=lambda k:len(free(k)));at=dict(zip(sorted(X),free(k)));assert len(at)==len(X),(room,len(X))
    p=list(ds_pack(packs(s)[k]))+[BLANK]*(128-len(ds_pack(packs(s)[k])))
    for n,q in at.items():p[q-128*k]=tile(s,n)
    return at,k,tuple(p)
def piece_table(room):
    """the 4096-byte SNES table for a DS room, only with the pieces its map uses"""
    z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');s=ds_room(room)[1];mine=set(moved(room)[0].values());empty=next(n for n in range(0x100,0x3fc) if there(s,n) and tile(s,n-0x100)==BLANK and n-0x100 not in mine);out=bytearray(4096)
    base=ds_room(room)[10]
    for x in used(room):
        for k in range(4):
            b=z[12*x+3*k:][:3];n=b[0]|(b[1]&3)<<8;e=learned().get((base,b))
            if e is None:
                if tile(s,n)==BLANK:e=bytes([empty&255,empty>>8])          # one that is there and blank: tile 0 and missing packs hold leftovers
                else:
                    if b[1]>>4>7:
                        h=b[1]>>4;q=rows(room)[0][h]
                        if q is None:                                                            # one solid tile in 605: black, from another tile and row
                            px=set(tile(s,n));assert len(px)==1,(room,h);far,n,q=solid(room,h,*px);assert far<=4,(room,far);b=bytes([n&255,n>>8,b[2]])
                        b=bytes([b[0],b[1]&15|q<<4,b[2]])
                    o=b[0]|(b[1]&3)<<8;n=moved(room)[0].get(o) if o>=0x2fc or clash(room,z[12*x+3*k:][:3],o) else None
                    if n:b=bytes([n&255,b[1]&0xfc|n>>8,b[2]])
                    e=to_snes(b)
            out[8*x+2*k:8*x+2*k+2]=e
    return bytes(out)
@lru_cache(None)
def ds_pieces(room):
    """512 pieces (256 of layer 1, 256 of layer 2) as 8-byte SNES entries"""
    z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');assert len(z)==6144
    out=[]
    for i in range(512):
        try:out.append(b''.join(to_snes(z[12*i+3*k:12*i+3*k+3]) for k in range(4)))
        except AssertionError:out.append(None)
    return out
@lru_cache(None)
def snes_pieces(s):
    p=0x362100+3*s;z=unlz(int.from_bytes(SNES[p:p+3],'little')&0x3fffff);return [z[8*i:8*i+8] for i in range(len(z)//8)]
def lz10(z):
    assert z[0]==0x10;n=int.from_bytes(z[1:4],'little');o=bytearray();p=4
    while len(o)<n:
        f=z[p];p+=1
        for k in range(8):
            if len(o)>=n:break
            if f&128>>k:
                a,b=z[p],z[p+1];p+=2;d=((a&15)<<8|b)+1
                for _ in range((a>>4)+3):o.append(o[-d])
            else:o.append(z[p]);p+=1
    return bytes(o[:n])
@lru_cache(None)
def ds_pack(i):
    """tiles of a DS graphics pack, 64 colour numbers each"""
    b=lz10(ds(f'Map/Bg/Bg_{i:04d}_ncg.bin'))[8:];return [bytes(x for y in b[32*t:32*t+32] for x in (y&15,y>>4)) for t in range(len(b)//32)]
@lru_cache(None)
def overlay(n):
    from roms import _blz
    ov=struct.unpack_from('<I',NDS,80)[0];fat=struct.unpack_from('<I',NDS,72)[0];f=struct.unpack('<8I',NDS[ov+32*n:ov+32*n+32]);a,b=struct.unpack_from('<II',NDS,fat+8*f[6]);return _blz(NDS[a:b])
def _ov4():return overlay(4)
def packs(s):return _ov4()[0x1ef4c+8*s:0x1ef54+8*s]                 # the DS's list of 8 packs for tile set s; the first seven are the SNES's
def planar(t):
    """64 colour numbers -> SNES 4-bit tile"""
    o=bytearray(32)
    for y in range(8):
        for x in range(8):
            for k in range(4):
                if t[8*y+x]>>k&1:o[2*y+(k&1)+16*(k>>1)]|=128>>x
    return bytes(o)
BLANK=bytes(64)
@lru_cache(None)
def tile(s,n):
    """n counts from the DS's 0 (SNES number - $100)"""
    k,i=divmod(n,128);p=packs(s)[k] if k<8 else 255
    if k==6 and p==255:p=packs(s)[7]                         # no seventh pack: the eighth takes its place
    if p==255:return BLANK
    q=ds_pack(p);return q[i] if i<len(q) else BLANK
@lru_cache(None)
def look(s,b):
    """what a tile entry shows: (pixels after flips, palette row, priority); empty tiles are all alike"""
    n=b[0]|(b[1]&3)<<8;t=tile(s,n-0x100) if n>=0x100 else BLANK
    if t==BLANK:return 0
    if b[1]&0x40:t=b''.join(t[8*y:8*y+8][::-1] for y in range(8))
    if b[1]&0x80:t=b''.join(t[8*y:8*y+8] for y in range(7,-1,-1))
    return t,b[1]>>2&7,b[1]>>5&1
@lru_cache(None)
def pattern(room=647):
    """Room 647: its third layer is a 16-colour pattern of four tiles. (2-bit pack with them as tiles 1-4, {DS tile: tile}, the three colours).
    The colours are the best three for the pattern's own colours, weighted by use."""
    import collections,itertools
    from restore import decode,dmap
    d=ds_room(room);L=decode(dmap(int.from_bytes(d[8:10],'little')))[2];z=ds(f'PS_BIN/ChipTable/ChipTableBg3_{chip_file(room):04d}.dat')
    used=sorted({z[12*x+3*k] for x in set(L[2]) for k in range(4)}-{0});g=ds_pack(d[4]);p=ds(f'Map/Bg/BgPlt_{d[5]:04d}_ncl.bin')[8:]
    c=[int.from_bytes(p[224+2*i:226+2*i],'little')&0x7fff for i in range(16)];n=collections.Counter(v for t in used for v in g[t]);far=lambda a,b:sum(((a>>s&31)-(b>>s&31))**2 for s in (0,5,10))
    best=min(itertools.combinations(sorted({c[v] for v in n if v}),3),key=lambda q:sum(m*min(far(c[v],x) for x in q) for v,m in n.items() if v));px=lambda v:0 if v==0 else 1+min(range(3),key=lambda i:far(c[v],best[i]))
    out=bytearray(4096)
    for i,t in enumerate(used,1):
        for y in range(8):
            for x in range(8):
                v=px(g[t][8*y+x])
                for k in (0,1):
                    if v>>k&1:out[16*i+2*y+k]|=128>>x
    return bytes(out),{t:i for i,t in enumerate(used,1)},best
def third_table(room):
    """2048-byte SNES table of the third layer's pieces: same tiles, colour rows and priority as on the DS; None without one"""
    n=f'PS_BIN/ChipTable/ChipTableBg3_{chip_file(room):04d}.dat';d=ds_room(room)
    if d[4]==255 or n not in FILES:return None
    from restore import decode,dmap
    L=decode(dmap(int.from_bytes(d[8:10],'little')))[2]
    if len(L)<3:return None
    z=ds(n);out=bytearray(2048)
    for i in [4*x+k for x in set(L[2]) for k in range(4)]:
        t,a,o=z[3*i:3*i+3]
        if room==647:t=pattern()[1].get(t,0)
        if t or a&3:assert not a&3 and a>>4<8,(room,i);out[2*i:2*i+2]=bytes([t,(a&8)<<4|(a&4)<<4|(o&1)<<5|(a>>4)<<2])
    return bytes(out)
def there(s,n):
    k,i=divmod(n-0x100,128);return packs(s)[k]!=255 and i<len(ds_pack(packs(s)[k]))
def looks(s,piece):return tuple(look(s,piece[2*k:2*k+2]) for k in range(4))
if __name__=='__main__':
    import collections;from restore import decode,dmap;import restore,maps
    have=[r for r in range(669) if f'PS_BIN/ChipTable/ChipTable_{r:04d}.dat' in FILES];print('rooms with a table',len(have),'below 512',sum(r<512 for r in have))
    # proof of the format: shared rooms, original tables
    same=tot=0
    for r in have:
        if r>=0x1f0:continue
        s=SNES[0x360001+14*r]
        if s==255:continue
        a,b=ds_pieces(r),snes_pieces(s);n=min(len(a),len(b));same+=sum(x==y for x,y in zip(a,b));tot+=n
    print('shared rooms: pieces equal at the same number',same,'of',tot)
    ok=bad=0;W=collections.Counter();none=0;pri=0;ex={}
    for r in range(532,669):
        d=ds_room(r)
        if d[1]!=d[10] or r not in have:print(r,'own set or no table',r in have);continue
        h,dims,L,C=decode(dmap(int.from_bytes(d[8:10],'little')));z=restore.restore(r)[0];_,_,l,_=maps.decode(z);A,B=ds_pieces(r),snes_pieces(d[10])
        for i in (0,1):
            for p,(x,y) in enumerate(zip(L[i],l[i])):
                q=A[256*i+x];w=B[256*i+y]
                if q is None:none+=1;W[r]+=1;ex.setdefault(r,(i,p%dims[i][0],p//dims[i][0],x,y));continue
                u,v=looks(d[1],q),looks(d[10],w)
                if u==v:ok+=1
                elif [k and k[:2] for k in u]==[k and k[:2] for k in v]:pri+=1
                else:bad+=1;W[r]+=1;ex.setdefault(r,(i,p%dims[i][0],p//dims[i][0],x,y))
    print('cells right',ok,'only the priority differs',pri,'wrong',bad,'using tiles above the SNES range',none,'rooms',len(W),W.most_common(45));print('first wrong cell (layer, x, y, DS piece, ours)',list(ex.items())[:25])
