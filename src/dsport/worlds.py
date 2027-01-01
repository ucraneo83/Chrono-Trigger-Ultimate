"""The world maps: exits, triggers and scripts of both editions. SNES: descriptors in bank C6; DS: WorldMap/*.dat."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;from chips import lz10
def dsfile(kind,n):
    z=ds(f'WorldMap/{kind}_{n:04d}.dat');return lz10(z) if z[:1]==b'\x10' and int.from_bytes(z[1:4],'little')<0x10000 else z
def descriptor(n):return 0x60000+word(0x6fd00+2*n)
def snes_part(n,slot,table):
    i=SNES[descriptor(n)+slot]
    if i&0x80:return None
    p=table+3*i;return unlz(int.from_bytes(SNES[p:p+3],'little')&0x3fffff)
exits_blob=lambda n:snes_part(n,0x15,0x6ffc0)
script_blob=lambda n:snes_part(n,0x16,0x6ffe0)
def tables(z,w):
    """(exits, triggers A, triggers B, script pointers) with exit records of w bytes"""
    p=0;out=[]
    for size in (w,3,3):
        n=z[p];p+=1;out.append([z[p+size*i:p+size*i+size] for i in range(n)]);p+=size*n
    return out+[z[p:]]
# ---- the world scripts: the menu engine's window language (table at C20F91). Lengths as its handlers return them.
LEN={0:1,1:2,2:2,3:10,4:6,5:5,7:5,8:4,9:4,0xa:2,0xb:2,0xc:2,0xd:3,0xe:3,0xf:3,0x10:3,0x11:3,0x12:3,0x13:4,0x14:4,0x15:4,0x16:4,0x17:4,0x18:3,0x19:5,0x1b:3,0x1c:3,0x1d:3,
     0x1e:4,0x1f:4,0x20:4,0x21:4,0x22:4,0x23:4,0x24:5,0x25:5,0x26:5,0x27:5,0x28:2,0x29:2,0x2a:3,0x2b:3,0x2c:5,0x2d:2,0x2e:5,0x2f:5,0x30:2,0x31:2,0x32:2,0x33:8,0x34:3,0x35:3,
     0x38:2,0x39:2,0x3a:3,0x3b:3,0x3c:3,0x3e:2,0x3f:5,0x40:5,0x42:3,0x43:4,0x44:3,0x45:3,0x46:3,0x47:3,0x48:4,0x49:4,0x4a:2,0x4b:5,0x4c:5,0x4d:5,0x3d:2,0x4e:4,0x4f:9,0x53:3,0x50:5,0x51:3,0x52:1,0x54:5}
def flow(z,starts,ds=False):
    """({position: length} of all commands that can run, [what could not be read])"""
    seen={};st=list(starts);bad=[]
    while st:
        p=st.pop()
        while 0<=p<len(z) and p not in seen:
            c=z[p];w=z[p+1]|z[p+2]<<8 if p+2<len(z) else 0
            if c in(6,0x37,0x41):seen[p]=1;break
            if c==0x1a:seen[p]=3;st.append(w+1-0x400);break                      # jump: operand + 1
            if c==0x36:seen[p]=3;st.append(w-0x400);p+=3;continue                # call
            if c not in LEN:bad.append((p,z[p:p+6].hex(' ')));break
            n=seen[p]=LEN[c]+(ds and c==5)                                  # enter a place: the DS has a byte more
            if c in(8,9,0x43) and z[p+3]==0x7f:st.append(w-0x400)                # start another script (43 was forgotten until 2026-12-28: two scenes on the map of 1000 A.D. stood still)
            if 0x1b<=c<=0x27 or c in(0x3d,0x4c,0x4d):t=z[p+n-1];st.append(p+(t-256 if t>127 else t))          # counted from the command itself
            p+=n
    return seen,bad
STAND=SPARE[1:]  # spare room numbers of the original stand for the DS rooms the world maps lead to (dsrooms.asm, DsRecord)
def alias(room,used):
    if room not in used:used.append(room)
    assert len(used)<=len(STAND);return STAND[used.index(room)]
def stand_table(used):
    """for 1C0-1CF: which DS room (less 512) the number stands for; FF: a room of the original's own"""
    t=bytearray(b'\xff'*16)
    for n,r in zip(STAND,used):t[n-0x1c0]=r-512
    return bytes(t)
def script(n,used):
    """the DS's world script as SNES bytes: every command keeps its place, what does not fit there goes behind the script.
    52 is no filler: it means "stay here for ever" (handler C21C81). Until 2026-12-28 the map on the monitor of 2300 A.D. stopped there, black, and ten movements in 12,000 B.C."""
    jump=lambda to:bytes([0x1a])+(to-1+0x400).to_bytes(2,'little')
    z=dsfile('Event',n);f,bad=flow(z,starts(n,False),True);assert not bad,(n,bad[:3]);o=bytearray(z)
    p=0                                                                           # parts nothing leads to (dead in the original, too): converted as well where they read cleanly
    while p<len(z):
        if p in f:p+=f[p];continue
        g,bad=flow(z,[p],True);g={q:l for q,l in g.items() if q not in f}
        if bad or not g:p+=1
        else:f.update(g)
    for p in f:
        c=z[p]
        if c in(0x34,0x35):
            q=z[p+1]|z[p+2]<<8
            if q>=0x6354:o[p+1:p+3]=(q+172).to_bytes(2,'little')                      # animation data: 172 bytes were taken out before it on the DS
        elif c==0x53:o[p:p+3]=jump(len(o));o+=bytes([0x31,z[p+1]])+jump(p+3)              # move on for so many steps: 31 in the original (0xD1A of map 6), a byte shorter
        elif c==0x54:o[p:p+5]=jump(p+5)+b'\x52'*2                                      # once, in 2300 A.D. (the map on the monitor); no counterpart: on to the next command
        elif c==5:
            r=z[p+1]|z[p+2]<<8;r=alias(r,used) if 0x200<=r<0x3f0 else r&0x1ff;o[p:p+6]=bytes([5,r&255,r>>8|z[p+3]<<1,z[p+4],z[p+5],0x52])
    return bytes(o)
def classic(n,x):
    """script x of map n with the original's numbers wherever a command stands in both and only its numbers differ: where the era's name stands (2C 08 00 C0 00; the DS has it 24 dots higher, its screen is lower), pauses, speeds.
    What the DS added stays"""
    import difflib
    s=script_blob(n);f,g=flow(s,starts(n,True))[0],flow(x,starts(n,False))[0];S,X=sorted(f),sorted(g);o=bytearray(x);moved=[];near=lambda c:0x1b<=c<=0x27 or c in(0x3d,0x4c,0x4d);far=(0x1a,0x36,8,9,0x43,0x34,0x35,5)
    key=lambda z:z[:-1] if near(z[0]) else z[:1] if z[0] in far else z
    for t,i,j,k,l in difflib.SequenceMatcher(None,[key(s[p:p+f[p]]) for p in S],[key(x[p:p+g[p]]) for p in X],autojunk=False).get_opcodes():
        if t!='replace' or j-i!=l-k:continue
        for a,b in zip(S[i:j],X[k:l]):
            if s[a]==x[b] and f[a]==g[b] and not near(s[a]) and s[a] not in far:o[b:b+g[b]]=s[a:a+f[a]];moved.append(f'{x[b:b+g[b]].hex(" ")} -> {s[a:a+f[a]].hex(" ")}')
    for b in X:
        if x[b:b+5]==b'\x2c\x08\x00\xa8\x00':o[b+3]=0xc0                                    # in the DS's new scenes, too
    print(f'world map {n}: the original\'s numbers again:',', '.join(moved));return bytes(o)
def exits(n,used):
    """the DS's exits and triggers in the SNES's format"""
    z=dsfile('EventTable',n);E,A,B,P=tables(z,8);o=bytearray([len(E)])
    for x in E:
        r=x[3]|x[4]<<8;r=alias(r,used) if 0x200<=r<0x3f0 else r&0x1ff;o+=bytes([x[0],x[1],x[2],r&255,r>>8|x[5],x[6],x[7]])
    for q in (A,B):o+=bytes([len(q)])+b''.join(q)
    return bytes(o)+P
def world_map(n):
    i=SNES[descriptor(n)+0x11];return i,dsfile('Map',i)
PLACES=((0xaa,0xac,0xae,0x166,0x16c,0x16e),(0xe6,0xe8,0xea,0x166,0x16c,0x16e))      # empty 16 x 16 places among the maps' sprites: worlds 0-3, world 6
def swirls(rom,store,p24):
    """The swirls over the ways into the Dimensional Vortex (light) and the Lost Sanctum (dark): the DS's map animations A6 and A7, six
    pictures in a loop. The scripts go to the end of bank C3, where the DS has them too; names.asm finds them and copies the pictures in
    when a map loads (their DS place is where the SNES draws the names of places). Returns the addresses of the two picture sets."""
    from chips import lz10
    def planar(t):
        x=[v for y in t for v in (y&15,y>>4)];return b''.join(bytes(sum((x[8*y+c]>>k+q&1)<<(7-c) for c in range(8)) for q in (0,1)) for k in (0,2) for y in range(8))
    at=b''
    for q in ('0007','0107'):
        z=ds(f'WorldMap/WorldObj_{q}.NCGR');z=lz10(z) if z[0]==0x10 else z;d=z[z.index(b'RAHC')+32:]
        if q=='0107':d=d[:32*96]+bytes((v&15 and (v&15)+8)|((v>>4 and (v>>4)+8)<<4) for v in d[32*96:32*120])         # the green one uses colours 1-7: moved to 9-15, the free half
        at+=p24(store(b''.join(planar(d[32*k:32*k+32]) for k in range(96,120))))
    import dsobj
    at+=b''.join(v.to_bytes(2,'little') for v in dsobj.colours('WorldMap/WorldObjPlt_0008.NCLR')[:16])                   # their colours: 1-7 the green one, 8-15 the violet one
    d=ds('PS_BIN/shapeSeqTbl.bin')[0x1efe:0x1f50];o=bytearray();frames=0xff0a+5*26
    # places among the sprites and colour row by map: 6 on the maps 0-2, 3 on map 3 (there row 6 belongs to a Dactyl), map 6 has its own places
    looks=((PLACES[0],6),(PLACES[0],3),(PLACES[1],6))
    for a,v in ((0,0),(26,0),(0,1),(26,1),(26,2)):                                   # animations A6 and A7 (names.asm, MapAnimation): each step is 04, picture, how long
        q=bytearray(d[a:a+26]);assert q[24:]==b'\x03\xe8'
        for k in range(6):assert q[4*k]==4;q[4*k+1:4*k+3]=(frames+30*v+5*k).to_bytes(2,'little')
        o+=q
    for p,row in looks:
        for k in range(6):f=d[52+5*k:57+5*k];assert f[0]==1 and f[4]==0x21;o+=f[:3]+bytes([p[k]&255,0x20|row<<1|p[k]>>8])
    assert 0xff0a+len(o)<=0x10000
    assert not any(rom[0x3ff0a:0x3ff0a+len(o)]);rom[0x3ff0a:0x3ff0a+len(o)]=o
    z=unlz(int.from_bytes(SNES[0x6fdf0+21:0x6fdf0+24],'little')&0x3fffff);return at,z[32*0x6c:32*0x70]+z[32*0x7c:32*0x80]      # and the two ovals the longer names cover
def install(rom,store,p24,free):
    """puts the seven world maps' exits, scripts and maps in; returns the DS rooms the spare numbers stand for"""
    used=[];done=[];work=[]
    for n in range(7):
        way,act,land=exits(n,used),classic(n,script(n,used)),world_map(n)[1]
        if way==exits_blob(n):act=script_blob(n);assert land==snes_part(n,0x11,0x6ff20)      # the DS added nothing to the maps 4 and 5
        for slot,table,z in ((0x15,0x6ffc0,way),(0x16,0x6ffe0,act),(0x11,0x6ff20,land)):
            i=SNES[descriptor(n)+slot];old=snes_part(n,slot,table)
            if old==z or (slot,i) in done:continue
            a=int.from_bytes(SNES[table+3*i:table+3*i+3],'little')&0x3fffff;assert rom[a:a+16]==SNES[a:a+16];free(a);done.append((slot,i));work.append((table+3*i,z))
    for at,z in sorted(work,key=lambda x:-len(x[1])):rom[at:at+3]=p24(store(z))
    print('world maps: the DS rooms they lead to',used);return used,swirls(rom,store,p24)
def starts(n,snes):
    z=exits_blob(n) if snes else dsfile('EventTable',n);t=tables(z,7 if snes else 8)[3];return [0]+[t[i]+256*t[i+1]-0x400 for i in range(0,len(t)-1,2) if t[i]+256*t[i+1]>=0x400]
if __name__=='__main__':
    for n in range(8):
        if n==7:break
        a=exits_blob(n);b=dsfile('EventTable',n)
        if a is None:print(n,'SNES none; DS',len(b));continue
        A=tables(a,7);B=tables(b,8);print(f'world {n}: exits {len(A[0])}->{len(B[0])}, triggers {len(A[1])}->{len(B[1])}, {len(A[2])}->{len(B[2])}, pointers {len(A[3])//2}->{len(B[3])//2}; scripts {len(script_blob(n) or b"")}->{len(dsfile("Event",n))}')
        if n==0:print('  SNES',[x.hex(' ') for x in A[0][:4]],'\n  DS  ',[x.hex(' ') for x in B[0][:4]])
