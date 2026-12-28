"""Small versions of the beasts for the Arena's hall. The SNES unpacks all sprite graphics of a room into 32 KB (7F8000-7FFFFF);
the DS's hall has more. There the beasts only stand and walk (animations 0 and 1), so the hall gets its own tables of graphics
and frames ($AF, $B2 of the field engine, set by command FD 00) in which their packets hold nothing but those frames."""
import struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *
import slots,dsobj
GFX,FRAMES,ROWS=0x242000,0x242300,0x242600
def beasts():
    """{(graphics, frames, animation): size class} of every enemy the hall can load, the smidges (small already) left out"""
    ev=ds_event(int.from_bytes(ds_room(667)[12:14],'little'));A=arm9();o={}
    for _,_,e,_,_,_ in slots.loads(ev):
        d=A[0x58D48+12*e:0x58D48+12*e+12]
        if e in range(0x145,0x149) or d[0]==0xc7:continue
        o[d[0],d[1],d[4]]=d[6]&3
    return o
def at(p):v=int.from_bytes(p,'little');return v-0xc00000 if v>=0xc00000 else v
def dots(z,nt,raw):
    """what a frame shows: {(x, y)}"""
    n=nt//4;w=struct.unpack(f'<{nt}H',z[:2*nt]);c=struct.unpack(f'{2*n}b',z[2*nt:2*nt+2*n]);o=set()
    for b in range(n):
        for k in range(4):                                               # the upper halves of all blocks, then the lower halves
            g=2*b+(k&1)+(nt//2 if k>1 else 0);v=w[g];t=raw[32*(v&0x3ff):32*(v&0x3ff)+32].ljust(32,b'\0')
            for y in range(8):
                m=t[2*y]|t[2*y+1]|t[16+2*y]|t[17+2*y];yy=7-y if v&0x8000 else y
                for x in range(8):
                    if m>>(7-x)&1:o.add((c[2*b]+8*(k&1)+(7-x if v&0x4000 else x),c[2*b+1]+8*(k>>1)+yy))
    return o
STILL={0x48:0x14b}                      # the DS shows these with a picture of its own: one pose, standing on the floor
def pose(rom,s,g,c,fs,e):
    """(frame of the SNES that is the DS's still picture, how far it goes down)"""
    b='Chara/Chara_%04d'%(263+e);D=set(dsobj.picture(dsobj.tiles(b+'.NCGR'),dsobj.frames(b+'.NCER')[0]));raw=unlz(at(rom[GFX+3*g:GFX+3*g+3]),rom);p=at(rom[FRAMES+3*s:FRAMES+3*s+3]);size=40*(1+c);best=None
    for f in range(24):
        z=rom[p+size*f:p+size*f+size];q=dots(z,16*(1+c),raw)
        if not q:continue
        for dy in range(0,64):
            for dx in range(-6,7):
                m=len({(x+dx,y+dy) for x,y in q}&D)/max(1,len(q|D) if 0 else max(len(q),len(D)))
                if best is None or m>best[0]:best=(m,f,dx,dy)
    return best
def build(rom):
    """({graphics number: tiles}, {frame table number: frames})"""
    B=beasts();use={};frames={};data={}
    for (g,s,a),c in B.items():
        t,u=(int.from_bytes(rom[ROWS+2*k:ROWS+2*k+2],'little') for k in (a,a+1));n=(u-t)//4;assert n>=8,(a,n)
        f=set()
        for d in range(4):
            r=rom[0x240000+t+d*n:0x240000+t+d*n+8]
            for k in (0,4):
                for v in r[k:k+4]:
                    if v==255:break
                    f.add(v)
        frames.setdefault(s,(c,set()))[1].update(f);assert frames[s][0]==c;data.setdefault(g,set()).add(s)
    T={};S={};sizes={}
    group=[]                                                              # graphics and frame tables that belong together
    for g,ss in data.items():
        m=[q for q in group if q[1]&ss];q=({g},set(ss))
        for x in m:q=(q[0]|x[0],q[1]|x[1]);group.remove(x)
        group.append(q)
    for gs,ss in group:
        no={0:0};F={}
        for s in ss:
            c,fs=frames[s];size=40*(1+c);p=at(rom[FRAMES+3*s:FRAMES+3*s+3]);nt=16*(1+c);one=pose(rom,s,min(gs),c,fs,STILL[s]) if s in STILL else None
            if one:print('still pose',hex(s),one)
            for f in sorted(fs):
                k=one[1] if one else f;z=rom[p+size*k:p+size*k+size];y=z[2*nt:];y=bytes((v+(one[2] if i%2==0 else one[3]))&255 for i,v in enumerate(y)) if one else y;F[s,f]=(list(struct.unpack(f'<{nt}H',z[:2*nt])),y)
                for v in F[s,f][0]:no.setdefault(v&0x3ff,len(no))
        for s in ss:
            c,fs=frames[s];still=min(fs);o=b''
            for f in range(max(fs)+1):
                w,z=F[s,f if f in fs else still];o+=struct.pack(f'<{len(w)}H',*((v&0xfc00)|no[v&0x3ff] for v in w))+z
            S[s]=o
        for g in gs:
            raw=unlz(at(rom[GFX+3*g:GFX+3*g+3]),rom);t=bytearray(32*len(no))
            for a,b in no.items():
                if 32*a+32<=len(raw):t[32*b:32*b+32]=raw[32*a:32*a+32]
            T[g]=bytes(t);sizes[g]=(len(raw),len(t))
    return T,S,sizes
def install(rom,store):
    """(address of the hall's two tables: 256 x 3 bytes graphics, 256 x 3 frames; sizes)"""
    T,S,sizes=build(rom);G,A=bytearray(rom[GFX:GFX+768]),bytearray(rom[FRAMES:FRAMES+768]);p24=lambda a:(a|0xc00000 if a<0x400000 else a).to_bytes(3,'little')
    for g,z in T.items():G[3*g:3*g+3]=p24(store(z))
    for s,z in S.items():A[3*s:3*s+3]=p24(store.raw(z))
    return store.raw(bytes(G+A)),sizes
if __name__=='__main__':
    r=(ROOT/'build'/'rooms.sfc').read_bytes();T,S,z=build(r);print({hex(k):v for k,v in z.items()},'frames',{hex(k):len(v) for k,v in S.items()})
