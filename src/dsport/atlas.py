"""The DS's Treasure Atlas for one screen and the pad: era, place, its rooms; marks on the picture where something lies, the names below it.
Everything is read from the DS program (overlay 9): 523 pictures (2148854: number, part, room), their treasures and ways to other pictures with places in dots (2141BB4), the places of ten world maps
with their first pictures (2148454). The room pictures themselves are v0.36's small ones of the same DS pictures."""
import sys,re,struct,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;from chips import overlay
from encyclo import msg,number,one,Writer,LABEL,PLAIN
import pages
from pages import Page,f
O=overlay(9);B=0x21216e0;h=lambda a,n:struct.unpack_from('<%dh'%n,O,a-B);LAST=0x17f                     # up to picture 383 an item is a line of the text file ex_item, above it is a DS item
PICTURE=[struct.unpack_from('<5H',O,0x2148854-B+10*k) for k in range(0x20b)]                              # (number here, file, part of the file, room, part of the room)
WORLD=(0,1,4,5,6,7,8,9)                                                                                      # the DS's ten world maps to its eight eras (Antiquity has three maps with the same places)
def spots():
    """per picture: (kind, era, width, height, size), treasures (kind, what, x, y), ways (kind, picture, x, y, x there, y there)"""
    p=0x2141bb4;out=[]
    for _ in PICTURE:
        head=h(p,5);n=h(p+10,1)[0];p+=12;T=[h(p+8*k,4) for k in range(n)];p+=8*n;W=[]
        for _ in range(2):n=h(p,1)[0];p+=2;W+=[h(p+12*k,6) for k in range(n)];p+=12*n
        out.append((head,T,W))
    return out
SPOTS=spots()
def places(world):p,n=struct.unpack_from('<2I',O,0x2148454-B+8*world);return [struct.unpack_from('<2H',O,p-B+4*k) for k in range(n)]
def order():
    """[(era, name of the place, [pictures])] in the DS's order; every picture belongs to the place from which the fewest ways lead to it"""
    own={};G=[]
    for era,w in enumerate(WORLD):
        for name,first in places(w):G.append((era,one(msg('map',name)),[]));own.setdefault(first,len(G)-1)
    todo=collections.deque(own)
    while todo:
        k=todo.popleft();G[own[k]][2].append(k)
        for w in SPOTS[k][2]:
            if 0<w[1]<len(PICTURE) and w[1] not in own:own[w[1]]=own[k];todo.append(w[1])
    return G,own
def treasure(k,t):
    """the name the DS shows (213C7F4 to 213C894, 213C978): money stands in the list as a tenth of what the player gets (a chest holds the half), above 9999 it is a line of its own;
    two codes that no item has are the gifts of more than one thing: "2 of Each Capsule", "5 Megalixirs"."""
    v=t[1]&0xffff
    if t[0]==3:return one(msg('ex_item',0xfc)) if v>9999 else f'{10*v} G'
    return one(msg('ex_item',v if k<=LAST else {0x4021:0xf8,0x4022:0xf9}[v]) if k<=LAST or v in(0x4021,0x4022) else msg('item',number(v)))
def tiles(img,w,hh):
    """rows of colour numbers of a picture of w x hh tiles, 4 bits a dot"""
    P=[bytearray(8*w) for _ in range(8*hh)]
    for n in range(w*hh):
        z=img[32*n:32*n+32]
        for y in range(8):
            for x in range(8):P[8*(n//w)+y][8*(n%w)+x]=sum((z[(b&1)+2*y+16*(b>>1)]>>7-x&1)<<b for b in range(4))
    return P
def untile(P,w,hh):
    o=bytearray()
    for n in range(w*hh):
        z=bytearray(32)
        for y in range(8):
            for x in range(8):
                v=P[8*(n//w)+y][8*(n%w)+x]
                for b in range(4):z[(b&1)+2*y+16*(b>>1)]|=(v>>b&1)<<7-x
        o+=z
    return bytes(o)
def whole(k,w,hh):
    """width and height in dots of the DS's whole picture k: ours shows all of it, the DS's own numbers (SPOTS) only the part that can be seen (the rest is black)"""
    _,pic,part,_,_=PICTURE[k];W,H=SPOTS[k][0][2:4];n=f'menu/Extra/treasure/{pic:03d}_{part}_ncg.bin' if part else f'menu/Extra/treasure/{pic:03d}_ncg.bin'
    if n in FILES:
        z=ds(n);N=int.from_bytes(z[1:4],'little')-8;c=[(a,N//a) for a in range(128,1025,128) if a+8>W and N%a==0 and N//a+8>H]
        if c:return min(c,key=lambda t:abs(t[0]/t[1]-w/hh))
    a=(W+127)//128*128;return a,max(H,round(a*hh/w))
def spot(p,k):
    """picture k on page p: its first cell (in the middle of rows 4 to 16 when something lies there) and the marks, x and y on the screen of the sprites' upper left corners"""
    T=SPOTS[k][1] if k>=0 else [];w,hh=p.head[4],p.head[5];col=(p.head[2]|p.head[3]<<8)%32;top=4+(13-hh)//2 if T else (p.head[2]|p.head[3]<<8)//32
    if not T:return col+32*top,[]
    W,H=whole(k,w,hh);return col+32*top,[(8*col+min(8*w-1,max(0,t[2]*8*w//W))-2,8*top+min(8*hh-1,max(0,t[3]*8*hh//H))-2) for t in T]
def shown(name):
    """the five long names (Lost Sanctum - ..., Dimensional Vortex - ...) without their first word: the number stands in the same line"""
    return name if len(name)<25 else name.split(' ',1)[1]
def room(p,k,name,n,of):
    """page of picture k (below 0: one the DS's list does not have): title and contents. Gives the lines that found no room"""
    T=SPOTS[k][1] if k>=0 else [];p.clear(1,1);t=f'{n}/{of}';assert len(shown(name))+len(t)<30,name;p.put(1,1,shown(name),LABEL);p.put(31-len(t),1,t);p.clear(26,26);p.put(2,26,'< > Room   L R Place   B Back',12)
    cell,_=spot(p,k);p.head=p.head[:2]+cell.to_bytes(2,'little')+p.head[4:];p.clear(18,24)
    if not T:return 0
    N=collections.Counter(treasure(k,t) for t in T);L=', '.join(a+(f' x{c}' if c>1 else '') for a,c in N.items())
    for y in(18,17):
        p.clear(17,24);wr=Writer(p,y,24);wr.line('Treasure:',L)
        if not wr.over:break
    return wr.over
if __name__=='__main__':
    rom=(ROOT/'build'/'rooms.sfc').read_bytes();G,own=order();title={}
    for q in range(518):
        t=Page(rom,0x1414+q).row(1)[1:12].split()[1];a,_,b=t.partition('-');title[int(a),int(b or 0)]=q
    file={k:title.get((r[1],r[2])) for k,r in enumerate(PICTURE)};print('pictures',len(PICTURE),'| without a page of ours',[k for k,q in file.items() if q is None],'| pages without a place in the DS list',sorted(set(range(518))-set(file.values()))[:20])
    print('places',len(G),'| pictures given to a place',len(own),'| not reached',[k for k in range(1,523) if k not in own])
    for e,n,L in G:print(e,n,len(L),end='; ')
    print()
