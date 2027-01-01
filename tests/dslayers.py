"""The two picture layers as they lie in the SNES's video memory, against the DS's own files, tile by tile: colour numbers, not colours, so haze, light, shadow, figures and windows change nothing.
compare(room, ram, vram, ppu) -> per layer (cells of 8x8 that agree, cells compared, the cells that do not); ppu = {'map':(BG1, BG2), 'tiles':(BG1, BG2), 'wide':..., 'h':..., 'v':...} from bg(state)"""
import sys,re,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'/'dsport'))
import dsdraw,chips
from functools import lru_cache
from chips import ds,ds_room,chip_file;from restore import decode,dmap
def sections(d):
    """a saved state of Snes9x taken apart: {name: bytes}"""
    i=14;o={}
    while i<len(d):
        m=re.match(rb'([A-Z0-9]{3}):(\d{6}|-+):',d[i:i+11])
        if not m:break
        n=int(m[2]);o[m[1].decode()]=d[i+11:i+11+n];i+=11+n
    return o
def bg(p):
    """BG1 and BG2 from the section PPU: map, scroll down, scroll right, tiles, size (words of video memory)"""
    o=[];i=14                                                                       # behind the eight values of the video memory port
    for _ in range(2):
        v=lambda k:p[i+k]<<8|p[i+k+1]
        o.append(dict(map=v(0),v=v(2),h=v(4),big=p[i+6],tiles=v(7),size=v(9)));i+=11
    return o
FIELD=[dict(map=0x6000,tiles=0x1000,size=1),dict(map=0x6800,tiles=0x1000,size=1)]      # where the field engine keeps the two layers; the registers may stand for a text window at the end of a picture
def number(v,b,cell,x,y):
    """colour number of a dot of a map entry (0 = nothing), palette * 16 + colour"""
    if cell&0x4000:x=7-x
    if cell&0x8000:y=7-y
    t=(b['tiles']*2+(cell&0x3ff)*32+2*y)&0xffff;s=7-x;c=v[t]>>s&1|(v[t+1]>>s&1)<<1|(v[t+16]>>s&1)<<2|(v[t+17]>>s&1)<<3
    return c and (cell>>10&7)*16+c
def shape(c):
    """the drawing of a cell without its colour numbers: each number by its first appearance, 0 stays 0"""
    m={0:0};return bytes(m.setdefault(q,len(m)) for q in c)
def cells_snes(v,b):
    """{(column, line) in the map of a layer: 64 colour numbers}, 64 or 32 wide and high"""
    wide=64 if b['size']&1 else 32;high=64 if b['size']&2 else 32;o={};seen={}
    for my in range(high):
        for mx in range(wide):
            a=(b['map']*2+2*((my%32)*32+mx%32)+(0x800 if mx>31 else 0)+((0x1000 if wide==64 else 0x800) if my>31 else 0))&0xffff;e=v[a]|v[a+1]<<8;e&=0xdfff      # the priority is not looked at here
            if e not in seen:seen[e]=tuple(number(v,b,e,x,y) for y in range(8) for x in range(8))
            o[mx,my]=seen[e]
    return o,wide,high
def cells_ds(layer,cx,cy):
    """the cells of a DS layer the screen shows with the camera at (cx, cy)"""
    W,H,P,_=layer;W//=8;H//=8;return {(x%W,y%H):tuple(P[8*(y%H)+j][8*(x%W)+i] for j in range(8) for i in range(8)) for y in range(cy,cy+28) for x in range(cx,cx+32)},W,H
def compare(room,w,v,B):
    """per layer (cells that agree, cells compared, those that do not, colour numbers DS -> SNES, shift, votes). The place of a layer in its map is found by the drawings: of the shifts with the most cells alike, and the other layer's, the one where most cells agree"""
    cx,cy=w[0x1d0a],w[0x1d0e];at=[(tx,ty) for ty in range(1,27) for tx in range(1,31)];data=[]
    for n,b in enumerate(B):
        S,wide,high=cells_snes(v,b);D,W,H=cells_ds(dsdraw.layers(room)[n],cx,cy);fs={k:shape(c) for k,c in S.items()};fd={k:shape(c) for k,c in D.items()};votes=collections.Counter();where=collections.defaultdict(list)
        for k,c in fs.items():where[c].append(k)
        for tx,ty in at:
            l=where.get(fd[(cx+tx)%W,(cy+ty)%H],())
            if len(l)<=40:                                                          # a cell seen everywhere says nothing about the place
                for mx,my in l:votes[(mx-cx-tx)%wide,(my-cy-ty)%high]+=1
        data.append((S,wide,high,D,W,H,votes))
    def at_shift(q,dx,dy):
        S,wide,high,D,W,H,_=q;C=collections.defaultdict(collections.Counter);pairs=[]
        for tx,ty in at:
            q=D[(cx+tx)%W,(cy+ty)%H];s=S[(cx+tx+dx)%wide,(cy+ty+dy)%high];pairs.append((tx,ty,q,s))
            if shape(q)==shape(s):                                                  # only from cells with the same drawing: a belt caught in another moment would teach wrong pairs
                for a,z in zip(q,s):C[a][z]+=1
        M={a:c.most_common(1)[0][0] for a,c in C.items()};return len(pairs),[(tx,ty) for tx,ty,q,s in pairs if any(M.get(a)!=z for a,z in zip(q,s))],M,(dx,dy)
    out=[];first=[k for q in data for k,_ in q[6].most_common(1)]
    for q in data:
        c=[k for k,_ in q[6].most_common(6)];t,bad,M,k=min((at_shift(q,*k) for k in dict.fromkeys(c+first or [(0,0)])),key=lambda r:len(r[1]));out.append((t-len(bad),t,bad,M,k,[n for _,n in q[6].most_common(2)]))
    return out
def entry(v,b,w,at,cell):
    """(address in video memory, the map entry) of a cell of the screen"""
    wide=64 if b['size']&1 else 32;high=64 if b['size']&2 else 32;mx,my=(w[0x1d0a]+cell[0]+at[0])%wide,(w[0x1d0e]+cell[1]+at[1])%high
    a=(b['map']*2+2*((my%32)*32+mx%32)+(0x800 if mx>31 else 0)+((0x1000 if wide==64 else 0x800) if my>31 else 0))&0xffff;return a,v[a]|v[a+1]<<8
def alike(room,n,w,v,b,at,M,cell):
    """does a cell show the DS's drawing in this video memory? (for tiles the game redraws)"""
    W,H,P,_=dsdraw.layers(room)[n];X,Y=8*(w[0x1d0a]+cell[0]),8*(w[0x1d0e]+cell[1]);e=entry(v,b,w,at,cell)[1]&0xdfff
    return all(M.get(P[(Y+y)%H][(X+x)%W])==number(v,b,e,x,y) for y in range(8) for x in range(8))
@lru_cache(None)
def room_data(r):d=ds_room(r);_,dims,L,C=decode(dmap(int.from_bytes(d[8:10],'little')));return dims,L,C,ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(r):04d}.dat')
def ds_tile(r,i,X,Y):
    """tile number of a DS cell of 8x8 (X, Y in cells of the room)"""
    dims,L,C,z=room_data(r);w,h=dims[i];x8,y8=X%(2*w),Y%(2*h);cx,cy=x8//2,y8//2;q=(cy%dims[0][1])*dims[0][0]+cx%dims[0][0];x=L[i][cy*w+cx]+256*(C[q][0]>>i&1);b=z[12*x+3*((x8&1)+2*(y8&1)):][:2];return b[0]|(b[1]&3)<<8
def same_slot(r,n,w,v,b,at,cell):
    """a tile the game redraws (chips.animated, measured in play) at the same place as on the DS: the DS's files hold one of its drawings only. The SNES keeps the tiles of a room 100 places further on than the DS"""
    q=ds_tile(r,n,w[0x1d0a]+cell[0],w[0x1d0e]+cell[1]);return q in chips.animated().get(ds_room(r)[10],()) and entry(v,b,w,at,cell)[1]&0x3ff==q+0x100
def recoloured(r,n,w,v,b,at,cell,steps=2):
    """a piece in a colour row the SNES has no room for (DS rows 8-10) is drawn in the nearest row it has (chips.py says so while building): every dot at most two of 31 steps off, up to eight dots of a cell at most six"""
    far=0
    z=ds_palette(r);W,H,P,_=dsdraw.layers(r)[n];X,Y=8*(w[0x1d0a]+cell[0]),8*(w[0x1d0e]+cell[1]);e=entry(v,b,w,at,cell)[1]&0xdfff
    for y in range(8):
        for x in range(8):
            a=P[(Y+y)%H][(X+x)%W];c=number(v,b,e,x,y)
            if not a or not c:
                if a or c:return False
                continue
            if a>>4<8:return False
            p,q=z[2*a]|z[2*a+1]<<8,w[0x2200+2*c]|w[0x2201+2*c]<<8
            m=max(abs((p>>s&31)-(q>>s&31)) for s in (0,5,10));far+=m>steps
            if m>6:return False
    return far<=8
@lru_cache(None)
def ds_palette(r):return ds(f'Map/Bg/BgPlt_{ds_room(r)[5]:04d}_ncl.bin')[8:]
if __name__=='__main__':
    for f in sys.argv[1:]:
        o=sections(Path(f).read_bytes());w=o['RAM'];v=o['VRA'];r=w[0x100]|(w[0x101]&1)<<8;r=512+w[0x1016f] if r==0x1c0 else r
        if not 531<r<700:continue
        for n,(g,t,bad,M,at,votes) in enumerate(compare(r,w,v,FIELD)):
            rest=[c for c in bad if not same_slot(r,n,w,v,FIELD[n],at,c) and not recoloured(r,n,w,v,FIELD[n],at,c)];print(Path(f).name,'room',r,'layer',n+1,f'{g} of {t} agree,',len(bad)-len(rest),'redrawn at the same place or recoloured, others',len(rest),rest[:8])
