"""Schala in the last fight (DS enemy 259, room 592): a figure the SNES never had. Her record on the DS still names Lavos' picture set, which drew
a blue flower and scraps in her place. Pictures from the DS's file 263 + 259, the order of the animations from the DS's own table.
SNES figures of size class 1: 32 tile numbers (the upper halves of eight 16 x 16 blocks, then the lower halves), then eight places x, y. Checked on ten enemies against
the DS's pictures of them, dot for dot; see smidge.py for the small ones."""
import struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *
import dsobj
from arenafx import snes4
ENEMY=259;FILE='Chara/Chara_%04d'%(263+ENEMY);S,ANIM=0xE8,0xCB      # numbers no figure of the original or of ours uses (checked below; the picture set's number is looked for)
TABLE=ds('PS_BIN/SlotAddress.bin');ROWS=TABLE[0x7880:0x78d0];assert TABLE[0x7880:0x79c0]==4*ROWS                            # animation n begins at 4 * n, FF ends it; the DS has it four times, for each direction the same
def frame(p):
    """up to eight 16 x 16 blocks that cover a picture {(x, y): colour}: [(x, y, 4 tiles)]"""
    xs=[x for x,y in p];ys=[y for x,y in p];out=[];y=max(ys)+1
    while y>min(ys):
        y-=16;row=[x for x,b in p if y<=b<y+16]
        if row:
            x=min(row)
            while x<=max(row):
                if any((x+i,y+j) in p for i in range(16) for j in range(16)):out.append((x,y,snes4([[p.get((x+i,y+j),0)&15 for i in range(16)] for j in range(16)])))
                x+=16
    assert 0<len(out)<=8,len(out);return out
def pictures(file,most):
    """(tiles, frames of `most` blocks each: 4 or 8)"""
    if isinstance(file,str):T=dsobj.tiles(file+'.NCGR');F=[dsobj.picture(T,f) for f in dsobj.frames(file+'.NCER')]
    else:F=file                                                                 # pictures already drawn
    tiles={bytes(32):0};out=[bytes(32)];asm=b''
    for p in F:
        assert max(v&15 for v in p.values())<=12;B=frame(p);no=[];assert len(B)<=most,(file,len(B))
        for x,y,z in B+[(0,-16,bytes(128))]*(most-len(B)):
            l=[]
            for k in range(4):
                c=z[32*k:32*k+32]
                if c not in tiles:tiles[c]=len(out);out.append(c)
                l.append(tiles[c])
            no.append((x,y,l))
        w=[n for _,_,l in no for n in l[:2]]+[n for _,_,l in no for n in l[2:]]
        asm+=struct.pack(f'<{4*most}H',*w)+struct.pack(f'{2*most}b',*(v for x,y,_ in no for v in (x,y)))
    return b''.join(out),asm
def build():
    g,asm=pictures(FILE,8);t=bytearray(bytes([5,0,0,0])*20)
    for at,l in ((1,[16]*6),(3,[16]*6),(9,[10,30,30,40]),(11,[16]*4),(13,[16]*4),(15,[40]*3),(16,[10]*2),(17,[10,10,10,10,40])):t[4*at:4*at+len(l)]=l   # as in the DS's file
    return g,asm,ROWS,bytes(t)
FREE=((0x24B550,0x24B600),(0x24B0FC,0x24B200),(0x24E7D3,0x24E900),(0x24DD2C,0x24DE00),(0x24DA10,0x24DB00))
def room(rom,m):
    """a place for m bytes in the bank of the animations. Only what is known to be free: behind the grid's table (24B500-24B54F), the badges' code (to 24B0FB), the item order
    (24E6CB-24E7D6, 268 entries: the last twelve must stay 0, the viewer asks them for the quest items; the first four bytes from 24E7D3 are only looked at) and the portraits. Zeros alone prove nothing: 24B400-24B4FF is a table of the food with many of them"""
    for a,e in FREE:
        while a+m+4<=e and any(rom[a:a+m+4]):a+=4
        if a+m+4<=e:return a+4
    raise AssertionError(f'no room for {m} bytes in bank E4')
def row(rom,anim,at,times):
    """one row for all four directions: the engine takes a quarter of the way to the next pointer as the step between them, so both pointers name the same place"""
    for t in (0x242600,0x242800):assert rom[t+2*anim:t+2*anim+4]==bytes(4),(hex(t),hex(anim))
    rom[0x242600+2*anim:0x242604+2*anim]=2*(at&0xffff).to_bytes(2,'little');rom[0x242800+2*anim:0x242802+2*anim]=(times&0xffff).to_bytes(2,'little')
def shades(rom,act,numbers):
    """the three Shades (252-254) move as Crono, Marle and Lucca do, always facing front: rows new on the DS (C5-C7 there). Without them their moves were read from address 0.
    The Crimson Shade takes Lucca's own row: it differs only in running (6), and there is no gap for a third copy"""
    p=lambda a:rom[a]|rom[a+1]<<8;out=[]
    for h,(e,at,n) in enumerate(((252,0x79c0,0x128),(253,0x7e60,0xf8),(254,0x8240,0x11c))):
        z=TABLE[at:at+n];assert TABLE[at:at+4*n]==4*z and p(0x242602+2*h)-p(0x242600+2*h)==4*n;hero=0x240000+p(0x242600+2*h)+n;d={i//4 for i in range(n) if z[i]!=rom[hero+i]};assert d<={6,7,14,15},d
        a=hero
        if h<2:a=room(rom,n);rom[a:a+n]=z
        k=numbers[e];assert act[10*k+3]==0xC5+h;act[10*k+3]=0xC5+2*h;out.append(hex(a));row(rom,0xC5+2*h,a,p(0x242800+2*h))
    return out
def free_set(rom,act):
    """a picture set's number that no person, enemy or hero uses"""
    taken={rom[at+step*k] for at,step,c in ((0x24f000,5,301),(0x24f600,10,256),(0x30f600,10,256)) for k in range(c)}|{act[10*k] for k in range(256)}|{0xCC,0x4A}      # and the smidges'
    return next(k for k in range(0xF7,0,-1) if k not in taken)
def far(p):
    """the address the engine needs for a place in the ROM: below 400000 the banks C0-FF, for 00-3F hold no ROM in their lower halves"""
    return (p|0xc00000 if p<0x400000 else p).to_bytes(3,'little')
def put(rom,store,G,S,g,a):
    assert rom[0x242300+3*S:0x242303+3*S]==bytes(3);p=store(g);rom[0x242000+3*G:0x242003+3*G]=far(p);rom[0x242300+3*S:0x242303+3*S]=far(store.raw(a))
def person(rom,store,act,n,S,anim,colours,most,pics,rows,times,G=None):
    """a new person, number n in the scripts: the engine reads his record at 24F023 + 5 * n (the seven heroes stand before the persons), his colours from set `colours` of 24 bytes.
    G: a picture set that is already in and holds his pictures too"""
    at=0x24f023+5*n;assert rom[at:at+5]==SNES[at:at+5];g,a,pal=pics;assert len(pal)==24;own=G is None;G=free_set(rom,act) if own else G
    c=0x240000+24*colours;assert rom[c:c+24]==bytes(24) and all(rom[b+step*k]!=colours for b,step,m in ((0x24f002,5,301),(0x24f602,10,256),(0x30f602,10,256)) for k in range(m)) and all(act[10*k+2]!=colours for k in range(256))
    if own:put(rom,store,G,S,g,a)
    else:assert rom[0x242300+3*S:0x242303+3*S]==bytes(3);rom[0x242300+3*S:0x242303+3*S]=far(store.raw(a))
    q=room(rom,len(rows)+len(times));rom[q:q+len(rows)+len(times)]=rows+times;row(rom,anim,q,q+len(rows))
    rom[c:c+24]=pal;rom[at:at+5]=bytes([G,S,colours,anim,{4:0,8:1}[most]]);return hex(n),'picture set',hex(G),hex(q),len(g)//32,'tiles'
def sweep_pictures():
    """the sweep of Magus's scythe (DS enemy 297), six pictures in a row (animation C2 there)"""
    g,a=pictures('Chara/Chara_%04d'%(263+297),4);return g,a,b''.join((y&0x7fff).to_bytes(2,'little') for y in dsobj.colours('Chara/ObjPlt_0299.NCLR')[1:13])
def statue_pictures():
    """the stone statues of the seven heroes (DS enemies 298-304), one picture each. The DS gives each its own twelve greys; here they share one row of colours, so that all of them and the heroes fit:
    the twelve greys that lie nearest to theirs, by the number of dots"""
    import collections
    light=lambda y:sum((y&31,y>>5&31,y>>10&31));P=[];many=collections.Counter()
    for k in range(7):
        f='Chara/Chara_%04d'%(263+298+k);c=dsobj.colours(f'Chara/ObjPlt_{301+k:04d}.NCLR');F=dsobj.frames(f+'.NCER');assert len(F)==1
        p={q:c[v&15]&0x7fff for q,v in dsobj.picture(dsobj.tiles(f+'.NCGR'),F[0]).items()};P.append(p);many.update(p.values())
    G=sorted(many,key=light)                                                    # neighbours in brightness are joined where it costs least
    L=[[y] for y in G];mean=lambda l:sum(light(y)*many[y] for y in l)/sum(many[y] for y in l);cost=lambda l:sum(many[y]*(light(y)-mean(l))**2 for y in l)
    while len(L)>12:
        i=min(range(len(L)-1),key=lambda i:cost(L[i]+L[i+1])-cost(L[i])-cost(L[i+1]));L[i:i+2]=[L[i]+L[i+1]]
    pal=[max(l,key=lambda y:(many[y],y)) for l in L];to={y:i+1 for i,l in enumerate(L) for y in l}
    g,a=pictures([{q:to[y] for q,y in p.items()} for p in P],8);return g,a,b''.join(y.to_bytes(2,'little') for y in pal)
def behind(first,asm,most):
    """pictures whose tiles stand behind `first` others in the same set"""
    k=10*most;return b''.join(struct.pack(f'<{4*most}H',*(w+first for w in struct.unpack(f'<{4*most}H',asm[i:i+8*most])))+asm[i+8*most:i+k] for i in range(0,len(asm),k))
def persons(rom,store,act,schala):
    """schala: her picture set and how many tiles in it are hers. The sweep appears in her room (592), so its pictures stand behind hers; free numbers for sets are all but used up"""
    from convert import SWEEP,STATUE
    z=TABLE[0x7800:0x7808];assert TABLE[0x7800:0x7820]==4*z and z==b'\0\1\2\3\4\5\xff\0'
    g,a,pal=sweep_pictures();return person(rom,store,act,SWEEP,0xE9,0xCD,0xFE,4,(g,behind(schala[1],a,4),pal),z,bytes([5]*6+[0,0]),schala[0]),person(rom,store,act,STATUE,0xEA,0xCF,0xFD,8,statue_pictures(),b'\0\xff\0\0',bytes([16,0,0,0]))
def crystal(rom,store,act,numbers,G=0x41,S=0xEB):
    """the small crystal of rooms 535, 584 and 586 (DS enemy 330), drawn anew for the DS. Its five tiles go behind the five of the set it shares with the original's stones (persons 67 and A2),
    which keep their pictures"""
    n=numbers[330];assert act[10*n]==G and rom[0x242300+3*S:0x242303+3*S]==bytes(3) and all(act[10*k+1]!=S for k in range(256))
    p=int.from_bytes(rom[0x242000+3*G:0x242003+3*G],'little');old=unlz(p-0xc00000 if p>=0xc00000 else p,rom);g,a=pictures('Chara/Chara_%04d'%(263+330),4);assert len(a)==40 and len(old)%32==0
    rom[0x242000+3*G:0x242003+3*G]=far(store(bytes(old)+g));rom[0x242300+3*S:0x242303+3*S]=far(store.raw(behind(len(old)//32,a,4)));act[10*n+1]=S;return hex(n),len(old)//32,'+',len(g)//32,'tiles'
def install(rom,store,own,numbers):
    """changes her record: the tables smidge.install() gave back"""
    act=bytearray(own['actors']);n=numbers[ENEMY];assert ROWS[4:11]==b'\0\1\2\3\4\5\xff' and act[10*n:10*n+2]==b'\xa3\x9b',(act[10*n:10*n+10].hex(' '))
    G=free_set(rom,act);assert all(act[10*k+3]!=ANIM and act[10*k+1]!=S for k in range(256)) and rom[0x242300+3*S:0x242303+3*S]==bytes(3)
    g,a,rows,times=build();put(rom,store,G,S,g+sweep_pictures()[0],a)
    was=shades(rom,act,numbers);new=persons(rom,store,act,(G,len(g)//32));m=len(rows)+len(times);at=room(rom,m);rom[at:at+m]=rows+times;row(rom,ANIM,at,at+len(rows))
    act[10*n],act[10*n+1],act[10*n+3]=G,S,ANIM;assert act[10*n+4]&3==1;stone=crystal(rom,store,act,numbers)
    return dict(own,actors=bytes(act)),('picture set',hex(G),'enemy',hex(n),hex(at),len(g)//32,'tiles',len(a),'bytes of frames','| the Shades animations at',was,'| persons',new,'| crystal',stone)
if __name__=='__main__':g,a,r,t=build();print(len(g)//32,'tiles',len(a)//80,'frames',len(r),len(t))
