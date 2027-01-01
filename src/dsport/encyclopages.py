"""Puts the pages of encyclo.py and atlas.py into the finished ROM, with the DS's names of the sections, the first menu with nine lines and the page Personal Data. Call: install(path), after extras.install."""
import sys,re,struct,hashlib,zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;import encyclo,atlas,pages,zpack
from chips import overlay
from extras import LISTS,OV9
from pages import Page,f,DICT,DICTLEN,TABLEEND
from encyclo import msg,one,plain,LABEL,PLAIN,NAME
TABLE=lambda n:0x410000+6*(n-0x1100);CACHE=ROOT/'work'/'pagecache'
MENU=[one(msg('extra',i)) for i in(9,10,11,12,13,14,15,16,1)]              # Theater ... Treasure Atlas, Personal Data
FILM={a:one(msg('ex_illust',i)) for a,i in(('Reflections',30),('Wedding Ceremony',31),('Fall of Guardia',32),('Robo',33),('Ayla',34),('The Masamune',35),('Magus',36),('Dactyl Riders',37),('The Epoch',38),('Crono',39))}
PERSONAL,ERAS,GAPS,HOME9=0x134c,0x1349,0x1342,0x18b4                                      # page numbers the old pages leave free: behind the items (the window's frame goes by the number), and behind the Arena's pages
FONT=0x416800
PERCENT='''........
##...#+.
##+.#+..
.+.#+...
..#+.##.
.#+..##+
#+....++
.+......'''.split()                                                             # the font has a small ring in the place of the sign (3 white, 2 shadow)
def packed(data,dictionary=b''):
    """pages.pack with a memory on disk: a page that did not change is not packed again"""
    k=CACHE/(hashlib.sha256(b'1'+dictionary+b'|'+data).hexdigest()[:40]+'.z')      # 1: count up when pages.pack writes better streams
    if k.exists():return k.read_bytes()
    z=pages.pack(data,dictionary);assert zpack.unpack(z,0,dictionary)==(data,len(z));CACHE.mkdir(parents=True,exist_ok=True);k.write_bytes(z);return z
def title(p,new,colour=LABEL,number=None):
    """a section's name in the first line, up to the number at the right"""
    t=p.row(1);n=t.split()[-1];x=t.rindex(n);c=p.high[32+x];n=number or n;p.clear(1,1);p.put(1,1,new,colour);p.put(31-len(n) if number else x,1,n,c)
def menu(rom):
    """the nine pictures of the first menu, drawn anew from the old ones: the window two cells wider, nine lines, the DS's names"""
    def picture(n):
        p=Page(rom,n);size=(p.head[0]|p.head[1]<<8)&0x7fff;img=zpack.unpack(rom,f(p.image))[0];assert len(img)==size;P=[bytearray(256) for _ in range(224)]
        for c in range(896):
            t=p.low[c]|(p.high[c]&3)<<8
            if 0x80<=t<0x80+size//32:
                T=atlas.tiles(img[32*(t-128):32*(t-127)],1,1)
                for y in range(8):P[8*(c//32)+y][8*(c%32):8*(c%32)+8]=T[y]
        return p,P
    p,A=picture(0x1805);_,C=picture(0x1806)
    hand=[(x,y-48,A[y][x]) for y in range(44,64) for x in range(56,86) if A[y][x]!=C[y][x] and A[y+16][x]==A[y][x]*0+A[y+16][x]]
    glyph=lambda c:atlas.tiles(rom[FONT+32*ord(c):FONT+32*ord(c)+32],1,1)
    # the letters' colours: from the word Movies in the old picture
    see={}
    for i,c in enumerate('Movies'):
        for y,r in enumerate(glyph(c)):
            for x,v in enumerate(r):see.setdefault(v,{}).setdefault(A[48+y][88+8*i+x],0);see[v][A[48+y][88+8*i+x]]+=1
    ink={v:max(d,key=d.get) for v,d in see.items() if v}
    base=[bytearray(r) for r in A]
    for y in range(224):                                                          # nothing but the window: the text of the lines out (a free column stands in for every place), wider by two cells on both sides
        r=A[y]
        if 32<=y<184:
            blank=r[56:64];
            for x in range(64,200):base[y][x]=blank[x%8]
        for x in range(32,40):base[y][x]=r[x+16]
        for x in range(40,64):base[y][x]=r[56+x%8]
        for x in range(216,224):base[y][x]=r[x-16]
        for x in range(192,216):base[y][x]=r[192+x%8]
    out=[]
    for sel in range(9):
        P=[bytearray(r) for r in base]
        for i,t in enumerate(MENU):
            for j,c in enumerate(t):
                for y,r in enumerate(glyph(c)):
                    for x,v in enumerate(r):
                        if v:P[8*(5+2*i)+y][72+8*j+x]=ink[v]
        for x,y,v in hand:P[8*(5+2*sel)+y][x-16]=v
        T={};low=bytearray(1024);high=bytearray(1024);img=bytearray()
        for c in range(896):
            z=atlas.untile([r[8*(c%32):8*(c%32)+8] for r in P[8*(c//32):8*(c//32)+8]],1,1)
            if z not in T:T[z]=128+len(T);img+=z
            low[c]=T[z]&255;high[c]=0x10|T[z]>>8
        q=Page(rom,0x1805);q.low,q.high=low,high;q.head=len(img).to_bytes(2,'little')+q.head[2:];assert len(T)<700;out.append((q,bytes(img)))
    return out,ink,len(hand)
def personal(rom):
    p=Page(rom,0x1236);p.clear(1,1);p.clear(3,24);p.clear(26,26);p.head=bytes(6)
    p.put(1,1,one(msg('extra',1)),LABEL);p.put(3,5,one(msg('extra',2)),NAME)
    for i,y in ((3,8),(4,11),(5,14),(6,17)):p.put(3,y,one(msg('extra',i)),encyclo.GREY)
    for y in(8,11,14):p.put(28,y,'%')
    p.put(12,26,'B Back',12);return p
def closed(rom,name):
    """what stands for entries that are not open yet (extras.asm, GapPage)"""
    p=Page(rom,0x1236);p.clear(1,1);p.clear(3,24);p.head=bytes(6);p.put(1,1,name,LABEL);p.put(14,13,'???',NAME);return p
def rooms(rom):
    """the 518 room pictures in the DS's order: seq (place, which of its rooms, picture), of: picture -> page before, era and first (of a place) per new page for the code. rom: before install"""
    G,own=atlas.order();page={}
    for q in range(518):t=Page(rom,0x1414+q).row(1)[1:12].split()[1];a,_,b=t.partition('-');page[int(a),int(b or 0)]=q
    of={k:page.get((r[1],r[2])) for k,r in enumerate(atlas.PICTURE)};used=set();H=[]
    for e,n,L in G:                                                              # two entries of the DS may show the same picture: once is enough
        H.append([e,n,[]])
        for k in L:
            if of[k] is not None and of[k] not in used:used.add(of[k]);H[-1][2].append(max((v for v in of if of[v]==of[k]),key=lambda v:(len(atlas.SPOTS[v][1]),v==k)))      # the one with the treasures
    G=H
    place={k:g for g in G for k in g[2]};at={of[k]:k for k in of if of[k] is not None}
    for q in range(518):                                                         # the few pictures no way leads to: beside their neighbour
        if q in used:continue
        b=next(at[v] for v in range(q-1,-1,-1) if v in at and at[v] in place);g=place[b];k=at.get(q,-q);g[2].append(k);place.setdefault(k,g);used.add(q)
        if k<0:of[k]=q
    seq=[(g,i,k) for g in G for i,k in enumerate(g[2])];assert len(seq)==518==len({of[k] for _,_,k in seq})
    marks=[atlas.spot(Page(rom,0x1414+of[k]),k)[1] for _,_,k in seq]
    return dict(marks=marks,seq=seq,of=of,era=bytes(g[0] for g,_,_ in seq),first=bytes(int(i==0) for _,i,_ in seq))
def things(rom):
    """[(DS code, number of the page before)] for the 259 things of the DS, in its order. rom: before install. The old pages had nine more that nobody can get (Dark Saber, "Accessory", 2 Petals ...)"""
    from extras import itemnumbers
    N=itemnumbers(rom);at={};L=[]
    for k in range(268):at.setdefault(Page(rom,0x1236+k).row(4).strip(),[]).append(k)
    for c in encyclo.order():                                                    # of three things called Masamune the one with this thing's number in the bag
        q=at[one(msg('item',encyclo.number(c)))];n=encyclo.foes.item(c);k=next((k for k in q if N[k]==n),q[0]);q.remove(k);L.append((c,k));assert N[k] in(0,n),(hex(c),k)
    assert len(L)==259==len({o for _,o in L});return L
def build(rom):
    """{page: (Page, new picture or None)}, the order of the room pages, tables for the code"""
    new={};o=overlay(9);L=[struct.unpack_from('<10H',o,a-OV9+20*k) for a,n in LISTS for k in range(n)];over=[]
    for k,r in enumerate(L):
        p=Page(rom,0x1140+k)
        if encyclo.enemy(p,k,r):over.append(('enemy',k))
        new[0x1140+k]=(p,None)
    T=things(rom)
    for k,(c,old) in enumerate(T):
        p=Page(rom,0x1236+old);v=encyclo.thing(p,c);title(p,MENU[5],number=f'{k+1}/{len(T)}');new[0x1236+k]=(p,None)
        if v:over.append(('item',k))
    for k in range(116):
        p=Page(rom,0x134d+k);v=encyclo.tech(p,k+1);title(p,MENU[3]+' - '+encyclo.KIND(k+1));new[0x134d+k]=(p,None)
        if v:over.append(('tech',k))
    for a,b,t in((0x110a,0x1114,0),(0x1133,0x1140,6),(0x13cf,0x1414,2)):
        for n in range(a,b):
            p=Page(rom,n);title(p,MENU[t]);new[n]=(p,None)
            if t==0:                                                             # the films' names, seven on a page
                for y in range(5,24,3):
                    v=FILM[p.row(y)[5:].strip()];c=p.high[32*y+5];p.clear(y,y,5);p.put(5,y,v,c)
            elif t==6:                                                           # an ending: how to see it, then the DS's hint
                p.clear(17,24);p.row(16).strip() and p.clear(16,16);w=encyclo.Writer(p,17,24);w.line('',one(msg('ex_ending',n-a))+' '+one(msg('ex_ending',13+n-a)),0)
                if w.over:over.append(('ending',n-a))
    # the atlas: the world pages, then the rooms by era and place
    T=rooms(rom);seq,of,era=T['seq'],T['of'],T['era']
    for n,(g,i,k) in enumerate(seq):
        p=Page(rom,0x1414+of[k]);v=atlas.room(p,k,g[1],i+1,len(g[2]))
        if v:over.append(('atlas',k,v))
        new[0x1414+n]=(p,None)
    for k in range(14):p=Page(rom,0x13c1+k);title(p,MENU[7]);p.clear(1,1,24);t=f'{k+1}/17';p.put(31-len(t),1,t);new[0x13c1+k]=(p,None)
    for j,(e,name) in enumerate(((5,47),(6,48),(7,49))):                         # three more eras: the picture of their first room
        n=next(i for i,v in enumerate(era) if v==e);p=Page(rom,0x1414+of[seq[n][2]]);p.clear(1,1);p.clear(18,24);p.clear(26,26);w,hh=p.head[4],p.head[5];cell=(p.head[2]|p.head[3]<<8)%32+32*(5+(13-hh)//2)
        p.head=p.head[:2]+cell.to_bytes(2,'little')+p.head[4:];t=one(msg('extra',name));p.put(1,1,MENU[7],LABEL);q=f'{15+j}/17';p.put(31-len(q),1,q);p.put((32-len(t))//2,22,t,NAME)
        p.low[32*26:32*27]=new[0x13c1][0].low[32*26:32*27];p.high[32*26:32*27]=new[0x13c1][0].high[32*26:32*27];new[ERAS+j]=(p,None)
    M,ink,hand=menu(rom)
    for i,(p,img) in enumerate(M):new[0x1805+i if i<8 else HOME9]=(p,img)
    for k,m in enumerate((1,6,4,5,3)):new[GAPS+k]=(closed(rom,MENU[m]),None)      # gallery, endings, enemies, things, techs
    new[PERSONAL]=(personal(rom),None);return new,T,over
def install(path):
    rom=bytearray(path.read_bytes());a=FONT+32*ord('%');rom[a:a+32]=atlas.untile([[{'#':3,'+':2,'.':0}[c] for c in r] for r in PERCENT],1,1)
    new,tables,over=build(bytes(rom));D=bytes(rom[DICT:DICT+DICTLEN]);assert not over,over
    # places of the old layouts and of the pictures that change are free now; nothing else points at them
    keep=set();old={}
    for n in range(0x1100,0x18ff):
        a=TABLE(n);z=bytes(rom[a:a+6])
        if z==b'\xff'*6:continue
        l,i=int.from_bytes(z[:3],'little'),int.from_bytes(z[3:],'little')
        if n in new:old.setdefault(('l',l),n)
        else:keep.add(l)
        keep.add(i) if n not in new or new[n][1] is None else old.setdefault(('i',i),n)
    for p,img in new.values():
        if img is None:keep.add(p.image)
    free=[]
    for (kind,a),n in old.items():
        if a in keep or a==0xffff48:continue
        q=f(a)
        try:e=zpack.unpack(rom,q+6,D)[1] if kind=='l' else zpack.unpack(rom,q)[1]
        except IndexError:continue
        free.append((q,e))
    free.sort();run=[]
    for a,b in free:
        if run and a<run[-1][1]:raise SystemExit(f'pages lie over each other at {a:x}')
        if run and a==run[-1][1] and a&0xffff:run[-1][1]=b
        else:run.append([a,b])
    freed=sum(b-a for a,b in run);wide=0
    for a,b in run:rom[a:b]=b'\xff'*(b-a)
    for m in (*re.compile(rb'\xff{4096,}').finditer(bytes(rom),0,0x410000),*re.compile(rb'\xff{4096,}').finditer(bytes(rom),TABLEEND)):
        a,b=m.start()+16,min(m.end(),0x7e0000)
        while a<b:e=min(b,(a|0xffff)+1);run.append([a,e]);wide+=e-a;a=e
    run=[r for r in sorted(run) if r[1]-r[0]>=24]
    clean=[]
    for a,b in run:                                                                # the old places may lie inside a wide stretch
        if clean and a<clean[-1][1]:a=clean[-1][1]
        if b-a>=24:clean.append([a,b])
    run=clean;where={}
    def put(z):
        if z in where:return where[z]
        r=min((r for r in run if r[1]-r[0]>=len(z)),key=lambda r:(r[1]-r[0]>4000,r[1]-r[0]-len(z)),default=None)
        if r is None:raise SystemExit(f'no room for the pages: {len(z)} bytes wanted, left {sum(b-a for a,b in run)} in {len(run)} pieces, the longest {max(b-a for a,b in run)}')
        a=r[0];r[0]+=len(z);rom[a:a+len(z)]=z;where[z]=a if a>=0x400000 else 0xc00000|a;return where[z]
    J=[]
    for n,(p,img) in new.items():
        J.append((p.head+packed(p.data(),D),n,'l'))
        if img is not None:J.append((packed(img),n,'i'))
    used=0;A={}
    for z,n,k in sorted(J,key=lambda t:-len(t[0])):A[n,k]=put(z)
    for n,(p,img) in new.items():
        a=TABLE(n);i=A.get((n,'i'),p.image);rom[a:a+3]=A[n,'l'].to_bytes(3,'little');rom[a+3:a+6]=i.to_bytes(3,'little')
    path.write_bytes(rom);left=sum(b-a for a,b in run)
    print(f'Extras: {len(new)} pages as the DS has them; {sum(map(len,where))} bytes, {freed} freed, {left} left');return tables
if __name__=='__main__':
    import shutil,time
    t=time.time();q=ROOT/'work'/'pages_try.sfc';shutil.copy(ROOT/'build'/'rooms.sfc',q);install(q);print('%.0f s'%(time.time()-t))
