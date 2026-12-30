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
    A={int(k,16):set(v) for k,v in json.loads(Path(__file__).with_name('animated.json').read_text()).items()}          # tests/animated_places.py
    A[0x0b]={0x1a4,0x1a5,0x1a6,0x1a7};A[0x25]={0x1c,0x1d,0x1e,0x1f};return A                   # measured in 627 and 631: the list had a scene's change of tiles for these two
@lru_cache(None)
def _original_pack(n):
    p=0x362220+3*n;return unlz(int.from_bytes(SNES[p:p+3],'little')&0x3fffff)
@lru_cache(None)
def shown(s,m):
    """the 32 bytes that stand at place m of tile set s in our ROM: packs below D5 are the original's, the others the DS's; None where nothing is"""
    p=packs(s)[m>>7] if 0<=m<0x400 else 255
    if p==255:return None
    if p>=0xd5:q=ds_pack(p);return planar(q[m&127]) if m&127<len(q) else None
    z=_original_pack(p);i=32*(m&127);return z[i:i+32] if len(z)>=i+32 else None
@lru_cache(None)
def known(room,b):
    """the learned entry for a DS entry, where it is right: the tables also hold pieces no room of the original shows, with any tile in them.
    A tile that shows at its own place stays there, unless the DS row (8-10) is a copy of an animated one"""
    d=ds_room(room);e=learned().get((d[10],b))
    if e is None:return None
    s=d[1];n=b[0]|(b[1]&3)<<8;m=(e[0]|(e[1]&3)<<8)-0x100;want=planar(tile(s,n));A=animated().get(d[10],())
    if n<0x2fc and n not in A and shown(s,n)==want and b[1]>>4<8:return None
    return e if m in A or shown(s,m)==want else None
@lru_cache(None)
def homeless(room,b,n):
    """a DS tile that our ROM's tile set does not show at its own place"""
    d=ds_room(room);return n>=0x2fc or clash(room,b,n) or n not in animated().get(d[10],()) and shown(d[1],n)!=planar(tile(d[1],n))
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
TECHS={9,10,11,13,14,15}                 # places of colour row 1 that techs fill with the colours of their effects (third layer, rows 6 and 7), the original's too
@lru_cache(None)
def fights(room):
    from events import parse,ds_len
    _,_,c,at=parse(ds_event(int.from_bytes(ds_room(room)[12:14],'little')),ds_len);return any(c[p]==0xd8 for p in at)
RECOLOUR={}                              # (room, DS row) -> colour number of the DS -> of the SNES row, for a row without a place
@lru_cache(None)
def rows(room):
    """the DS's colour rows 8-10 in a room: ({row: SNES row}, {SNES row: DS row whose colours go there}). First choice the row learned from
    the shared tables, then one with the same colours for the pixels in question, then a row the room does not use."""
    d=ds_room(room);z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');need={};busy=set();keep=set();P=snes_pieces(d[10])
    for x in used(room):
        for k in range(4):
            b=z[12*x+3*k:][:3];t=tile(d[1],b[0]|(b[1]&3)<<8);q=known(room,b)
            if t==BLANK:continue
            if q:busy.add(q[1]>>2&7)
            elif b[1]>>4>7:
                need.setdefault(b[1]>>4,set()).update(t);m=(P[x][2*k]|(P[x][2*k+1]&3)<<8)-0x100
                if m>=0 and shown(d[10],m)==planar(t):keep.add(b[1]>>4)      # the original has the same tile in this piece: its row counts (its colours may move)
            else:busy.add(b[1]>>4)
    p=ds(f'Map/Bg/BgPlt_{d[5]:04d}_ncl.bin')[8:];c=lambda q,i:int.from_bytes(p[32*q+2*i:32*q+2*i+2],'little')&0x7fff;out={};new={}
    for h,px in sorted(need.items()):
        fit=[q for q in range(1,8) if q>1 or not (fights(room) and px&TECHS)]      # scenery there would change colour while a tech runs
        q=h in keep and learned_rows().get((d[10],h));q=q if q in fit else next((q for q in fit if all(c(q,i)==c(h,i) for i in px if i)),None)
        if q is not None and q not in busy and any(c(q,i)!=c(h,i) for i in px if i):new[q]=h;busy.add(q)      # nobody else uses that row here: it gets the DS's colours (an animated one is written over in play)
        if q is None:
            q=next((q for q in fit if q not in busy),None)
            if q:new[q]=h;busy.add(q)
            elif len(px-{0})>1:                                  # every row is taken: the one with the nearest colours
                step=lambda u,v:sum(abs((u>>s&31)-(v>>s&31)) for s in (0,5,10))/3;near=lambda q,i:min(range(1,16),key=lambda j:step(c(q,j),c(h,i)));far=lambda q:sum(step(c(q,near(q,i)),c(h,i)) for i in px if i)/len(px-{0})
                q=min(range(2 if fights(room) else 1,8),key=far);RECOLOUR[room,h]={0:0,**{i:near(q,i) for i in px if i}};print(f'room {room}: colour row {h} recoloured for row {q}, {far(q):.1f} of 31 steps off on average')      # its tiles are moved anyway (moved())
        out[h]=q
    return out,new
def pixels(room,h):
    """the colour numbers that the room's pieces use of DS colour row h"""
    z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');s=ds_room(room)[1];B=[z[12*x+3*k:][:3] for x in used(room) for k in range(4)]
    return {v for b in B if b[1]>>4==h for v in tile(s,b[0]|(b[1]&3)<<8)}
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
    return u|opened(room,L[0],C,*dims[0],[c[p+1:p+5] for p in at if c[p] in(0xe4,0xe5)])
# what the engine itself opens when somebody walks into it (C00D45) or takes what is in it (C0A787): number + 1 in these cells of layer 1, seen from the cell with the number
OPENS={0xe6:((0,0),(0,-1)),0xec:((0,0),(1,0),(1,-1),(0,-1)),0xee:((0,0),(-1,0),(-1,-1),(0,-1)),
 0xfa:tuple((i,-j) for j in range(3) for i in(0,1)),0xfc:tuple((-i,-j) for j in range(3) for i in(0,1)),0xfe:((0,0),),0xe0:((0,0),)}
def opened(room,L,C,w,h,copies=()):
    """the pieces of open doors and chests; until 2026-12-29 they were missing: an open door showed what the sprites had left in tile 0"""
    u=set()
    for p,n in enumerate(L):
        x,y=p%w,p//w;copied=any(a<=x<=c and b<=y<=d for a,b,c,d in copies)
        for i,j in OPENS.get(n,()):
            if 0<=x+i<w and 0<=y+j<h:
                q=p+i+j*w;m=(L[q]+1)&255;u|={m,m+256} if copied else {m+256*(C[q][0]&1)}
    return u
@lru_cache(None)
def moved(room):
    """tiles the SNES has no room for (DS numbers from $2FC): ({DS number: place}, pack position, tiles of that pack with them put in).
    They go where this room uses nothing, all into one pack."""
    d=ds_room(room);s=d[1];z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');X=set();N=set();H={};rows(room)
    for x in used(room):
        for k in range(4):
            b=z[12*x+3*k:][:3];n=b[0]|(b[1]&3)<<8
            if tile(s,n)==BLANK:continue
            q=known(room,b)
            if q:N.add((q[0]|(q[1]&3)<<8)-0x100)
            else:(X if homeless(room,b,n) or (room,b[1]>>4) in RECOLOUR else N).add(n);H.setdefault(n,set()).add(b[1]>>4)
    if not X:return {},None,None
    free=lambda k:[n for n in range(128*k+1,128*k+128) if n not in N and n not in animated().get(d[10],())]
    k=max((k for k in range(5) if packs(s)[k]!=255),key=lambda k:len(free(k)));at=dict(zip(sorted(X),free(k)));assert len(at)==len(X),(room,len(X))
    p=list(ds_pack(packs(s)[k]))+[BLANK]*(128-len(ds_pack(packs(s)[k])))
    for n,q in at.items():
        g=next((RECOLOUR[room,h] for h in H[n] if (room,h) in RECOLOUR),None);assert g is None or len(H[n])==1,(room,hex(n));p[q-128*k]=tuple(g[v] for v in tile(s,n)) if g else tile(s,n)
    return at,k,tuple(p)
def piece_table(room):
    """the 4096-byte SNES table for a DS room, only with the pieces its map uses"""
    z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');s=ds_room(room)[1];mine=set(moved(room)[0].values());A=animated().get(ds_room(room)[10],());empty=next(n for n in range(0x100,0x3fc) if there(s,n) and tile(s,n-0x100)==BLANK and n-0x100 not in mine and n-0x100 not in A);out=bytearray(4096)
    base=ds_room(room)[10]
    for x in used(room):
        for k in range(4):
            b=z[12*x+3*k:][:3];n=b[0]|(b[1]&3)<<8;e=known(room,b)
            if e is None:
                if tile(s,n)==BLANK and not (n in A and n<0x2fc and b[1]>>4<8 and not clash(room,b,n) and not any(shown(s,n) or b'')):e=bytes([empty&255,empty>>8])          # one that is there and blank: tile 0 and missing packs hold leftovers. Blank in the files but filled in play: foam (A)
                else:
                    if b[1]>>4>7:
                        h=b[1]>>4;q=rows(room)[0][h]
                        if q is None:                                                            # one solid tile in 605: black, from another tile and row
                            px=set(tile(s,n));assert len(px)==1,(room,h);far,n,q=solid(room,h,*px);assert far<=4,(room,far);b=bytes([n&255,n>>8,b[2]])
                        b=bytes([b[0],b[1]&15|q<<4,b[2]])
                    o=b[0]|(b[1]&3)<<8;n=moved(room)[0].get(o) if homeless(room,z[12*x+3*k:][:3],o) or (room,z[12*x+3*k+1]>>4) in RECOLOUR else None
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
    if k>5:p=packs(s)[7] if k==6 else 255                    # the DS shows the eighth pack at $300 (seen in its video memory); the seventh only feeds the animations, and nothing stands from $380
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
    z=ds(n);out=bytearray(2048);P=ds_pack(d[4])
    for i in [4*x+k for x in set(L[2]) for k in range(4)]:
        t,a,o=z[3*i:3*i+3]
        if room==647:t=pattern()[1].get(t,0);a=a&15|5<<4          # row 7 there is the techs' (TECHS): the pattern's colours stand at 21-23
        if room!=647 and (t>=len(P) or P[t]==BLANK):continue      # nothing there on the DS: 596 names a pack without the mist its map asks for, and the original's shorter pack left the room before showing through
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
