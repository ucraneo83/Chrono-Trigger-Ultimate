"""The smidge, the one field sprite of the Arena that the SNES never had, from the DS's picture file.
SNES field sprites: graphics (packed) at the pointers $E42000, frames at $E42300, animations at $E42600 and their
times at $E42800. A frame of the small size: 16 tile numbers (the upper halves of four 16 x 16 blocks, then the lower
halves), then four places x, y. Animations: a row each for up, down, left, right, four frames an animation, FF = end."""
import struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *
import dsobj
from arenafx import snes4
# The smidge uses seven colours. Two of them share one row of twelve: the first of a pair takes numbers 1-6, the second 7-11, outline and edge are common.
PAIRS=({1:1,2:2,5:3,6:4,7:5,8:6,12:12},{1:1,2:7,5:8,6:9,7:10,8:11,12:12})
DS=(0x145,0x146,0x147,0x148);FILE='Chara/Chara_%04d'%(263+DS[0]);ANIM=0xC3
def colours(first,second):
    a,b=(dsobj.colours('chara/ObjPlt_%04d.NCLR'%n) for n in (first,second));o=[0]*13
    for c,m in ((b,PAIRS[1]),(a,PAIRS[0])):
        for k,v in m.items():o[v]=c[k]&0x7fff
    return struct.pack('<12H',*o[1:])
def build(which=0):
    t,F,M=dsobj.tiles(FILE+'.NCGR'),dsobj.frames(FILE+'.NCER'),dsobj.moves(FILE+'.NANR');tiles={bytes(32):0};out=[bytes(32)];asm=b''
    for f in F[:12]:
        p=dsobj.picture(t,f);xs=[x for x,y in p];ys=[y for x,y in p];x0,y1=(min(xs)+max(xs)+1)//2-16,max(ys)+1;assert min(xs)>=x0 and max(xs)<x0+32 and min(ys)>=y1-32
        q=[[PAIRS[which].get(p.get((x0+x,y1-32+y),0)&15,0) for x in range(32)] for y in range(32)];no=[]
        for by,bx in ((16,0),(16,16),(0,0),(0,16)):                    # as the original's: lower blocks first
            z=snes4([r[bx:bx+16] for r in q[by:by+16]]);l=[]
            for k in range(4):
                c=z[32*k:32*k+32]
                if c not in tiles:tiles[c]=len(out);out.append(c)
                l.append(tiles[c])
            no.append(l)
        w=[n for l in no for n in l[:2]]+[n for l in no for n in l[2:]];asm+=struct.pack('<16H',*w)+struct.pack('8b',*(v for by,bx in ((16,0),(16,16),(0,0),(0,16)) for v in (x0+bx,y1-32+by)))
    ticks=[max(1,min(v[1],250)) for v in M[1][1]]
    rows=b''.join(bytes([3*d+1,255,0,0])+bytes([v[0] for v in M[d][1]])*7 for d in range(4));times=bytes([5,0,0,0])+bytes(ticks)*7
    assert len(rows)==128 and all(len(M[d][1])==4 for d in range(4));return b''.join(out),asm,rows,times
def install(rom,store,F,numbers):
    """changes the records of the four smidges: (table of sprite records, table of colours, table of colour pointers), note"""
    act,pal,ptr=bytearray(F['actors']),bytearray(F['pal']),bytearray(F['pal_ptr']);S=0xE7;G=(0xCC,0x4A)      # graphics numbers in the original's table which no person, enemy or character uses; F8 and up mean "none"
    for at,step,n in ((0x24f000,5,301),(0x24f600,10,256),(0x30f600,10,256)):assert all(rom[at+step*k] not in G for k in range(n))
    assert rom[0x242300+3*S:0x242303+3*S]==bytes(3) and all(act[10*k] not in G for k in range(256))
    a=rows=None
    for w in (0,1):
        g,b,rows,times=build(w);p=store(g);rom[0x242000+3*G[w]:0x242003+3*G[w]]=(p|0xc00000 if p<0x400000 else p).to_bytes(3,'little');assert a in(None,b);a=b
    q=store.raw(a);rom[0x242300+3*S:0x242303+3*S]=(q|0xc00000 if q<0x400000 else q).to_bytes(3,'little')
    n=len(rows)+len(times);at=next(i for i in range(0x24a000,0x24f000) if rom[i:i+n+16]==b'\xff'*(n+16) or rom[i:i+n+16]==bytes(n+16))+8;rom[at:at+n]=rows+times
    assert rom[0x242600+2*ANIM:0x242604+2*ANIM] in(bytes(4),b'\xff'*4);rom[0x242600+2*ANIM:0x242604+2*ANIM]=(at&0xffff).to_bytes(2,'little')+(at+len(rows)&0xffff).to_bytes(2,'little');rom[0x242800+2*ANIM:0x242802+2*ANIM]=(at+len(rows)&0xffff).to_bytes(2,'little')
    w=lambda t,k:t[2*k]|t[2*k+1]<<8;N=[numbers[e] for e in DS]
    for i,k in enumerate(N):
        assert act[10*k+3]==ANIM and sum(w(ptr,q)==w(ptr,k) for q in range(256))==1+(i%2 and 0);act[10*k],act[10*k+1]=G[i%2],S
    for i in (0,2):
        o=w(ptr,N[i])-0xE000;pal[o:o+24]=colours(334+i,335+i);ptr[2*N[i+1]:2*N[i+1]+2]=ptr[2*N[i]:2*N[i]+2]
    return dict(actors=bytes(act),pal=bytes(pal),pal_ptr=bytes(ptr)),(G,S,hex(at),len(g)//32)
if __name__=='__main__':g,a,r,t=build();print(len(g)//32,'tiles',len(a),r.hex(' '),t.hex(' '))
