"""Adds the converted DS rooms to the finished ROM.  build_rooms.py <in.sfc> <out.sfc> [--swap-shared room,room]
Rooms whose script still needs something are left out and listed; their number leads to a notice-free copy of room 628."""
import sys,subprocess,shutil,os,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from assemble import *;from restore import restore;from pack import pack;import camera,condensed,effects,foes,dialog,slots,chips,maps,story,worlds,chests,names,misc,arena as pit,smidge,stable,schala
CODE,TABLES,FOECODE,DATA=0x7A5000,0x7A5300,0x7A6600,0x7A6E00
AIBANK,FOETABLES,COLOURS=0x7B0000,0x7B3000,0x7DE000
SETS=0x7CC600                              # tilesets.asm
QUEST,QUESTTEXT=0x7CCF00,0x7CE360             # quest.asm; its last table starts at QUESTTEXT (arena.asm calls its first routine by address)
QUESTEND=0x7D0000
COLOURSETS,ANIMCOLOURS=0x790000,0x793800    # colour sets of the DS's rooms, 210 bytes each: its 25 new ones, its own versions of the original's, and some with rows in another order; the colours that move (2048 bytes)
FREE=[*((b<<16 if b!=0x79 else 0x794000,min((b+1)<<16,0x7A5000)) for b in range(0x72,0x7B)),(DATA,0x7B0000),(0x7B0000,0x7B3000),(0x7B7200,0x7BA600),(0x7BB600,0x7C0000),(0x7C27D2,SETS)]
TAKEN=[(CODE,DATA),(0x7B3000,0x7B7200),(0x7BA600,0x7BB600),(COLOURS,0x7DF000),(SETS,0x7D0000),(COLOURSETS,0x794000)]
def ds_exits(room,_c={}):
    if not _c:
        h=struct.unpack_from('<I',NDS,80)[0]+4*32;f=struct.unpack_from('<I',NDS,72)[0]+8*struct.unpack_from('<I',NDS,h+24)[0]
        a,b=struct.unpack_from('<II',NDS,f);from roms import _blz
        _c['o']=o=_blz(NDS[a:b]);base=struct.unpack_from('<I',NDS,h+4)[0];_c['i']=struct.unpack_from('<I',o,0xcfa28-0xb2320)[0]-base;_c['e']=struct.unpack_from('<I',o,0xcfa38-0xb2320)[0]-base
    o=_c['o'];i,j=struct.unpack_from('<HH',o,_c['i']+2*room);return [struct.unpack_from('<BBBBHBB',o,_c['e']+8*k) for k in range(i,j)]
def raw_layers(room):
    from restore import decode,dmap
    return decode(dmap(int.from_bytes(ds_room(room)[8:10],'little')))[2:]
def layers(room):
    _,D,L,_=maps.decode(maps.dmap(int.from_bytes(ds_room(room)[8:10],'little')));return [(w,h,bytes(l)) for (w,h),l in zip(D,L)]
def colour_set(n,order=(1,2,3,4,5,6,7)):
    """a DS room colour set as the SNES keeps them: 7 rows of 15 (the DS file has a header, the window's row and each row's first colour too)"""
    z=ds(f'Map/Bg/BgPlt_{n:04d}_ncl.bin');assert z[:4]==b'NCL\0' and z[4]==176
    return b''.join((int.from_bytes(z[i:i+2],'little')&0x7fff).to_bytes(2,'little') for r in order for i in range(8+32*r+2,8+32*r+32,2))
HOLES={626:((1,11,16,77),)}                       # third layer: x, y, width of the map, piece
STILL=0x02      # an original set without animated tiles, for the rooms without a base set (592, 603): the engine would take FF for set 3F
def tall(v):
    """Camera limits (left, top, right, bottom). The SNES shows 14 rows, the DS 12: with a shorter room the lowest camera
    position would lie above the room (a strip of its neighbour) or below zero (the party drawn off the screen). The rows
    below these rooms are empty. The original's own 13-row rooms start at row 2 of a block, with an empty row above; so do 637 and 660."""
    l,t,r,b=v
    return bytes([l,t,r,t+13]) if 1<b-t+1<14 and t&15!=2 else bytes(v)
def snes_exit(e):
    x,y,ext,turn,dest,dx,dy=e
    lo,hi=(dest&255,dest>>8) if dest<512 else (dest-512,0x20)
    return bytes([x,y,ext,lo,hi|(turn&15)<<1|(turn&128),dx,dy])
def snes_exits(room):
    a,b=word(0x250000+2*room),word(0x250002+2*room);return [SNES[0x250000+p:0x250000+p+7] for p in range(a,b,7)]
def check_exits():
    n=same=0
    for r in ROOMS:
        a=snes_exits(r);b=[snes_exit(e) for e in ds_exits(r)]
        n+=len(a);same+=sum(x==y for x,y in zip(a,b))
    return n,same
def sites(rom):
    """battle script reads (LDA/CMP $CC0000-$CC000F,X in banks C1 and FD) and sprite colour moves from bank E4 in C0"""
    out=[]
    for bank in (0x01,0x3d):
        for i in range(bank<<16,(bank+1)<<16):
            if SNES[i] in(0xBF,0xDF) and SNES[i+2]==0 and SNES[i+3]==0xCC and SNES[i+1]<16 and rom[i:i+4]==SNES[i:i+4]:
                out.append(f"org ${0xC00000+i:X}\n jsl {'AiByte' if SNES[i]==0xBF else 'AiTest'}{SNES[i+1]}")
    n=len(out)
    for m in re.finditer(rb'\xa9\x17\x00\x54\x7e\xe4',SNES[:0x10000]):
        assert rom[m.start():m.end()]==m[0];out.append(f'org ${0xC00000+m.start():X}\n jsl SpriteColours\n nop #2')
    print('battle script reads',n,'colour moves',len(out)-n);return '\n'.join(out)+'\n'
HALVES=[[0x7E8000,0x7F0000],[0x7F8000,0x800000]]      # banks $3E and $3F, upper half
def texts(rom,T):
    """the DS text tables 26-30 and 32; numbers above 255 (only in 27) go to a second table"""
    lost=collections.Counter();total=0;T.named=set()
    for t,f in dialog.FILE.items():
        R=dialog.raw(f);T.named|={(t,k) for k,b in enumerate(R) if b and b'\xc6\x81' in b}
        for part in range(0,len(R),256):
            S=[]
            for b in R[part:part+256]:
                try:S.append(dialog.pack(dialog.compose(b))+b'\0' if b else b'');T.choice[t,part+len(S)-1]=dialog.compose.choice if b else None
                except dialog.Unknown as x:lost[str(x)]+=1;S.append(b'')
            size=2*len(S)+sum(map(len,S))+1;h=next(h for h in HALVES if h[1]-h[0]>=size);a=h[0];assert set(rom[a:a+size])=={255}
            p=a+2*len(S);rom[p]=0;empty=p;p+=1;heads=bytearray()
            for z in S:
                if z:heads+=(p&0xffff).to_bytes(2,'little');rom[p:p+len(z)]=z;p+=len(z)
                else:heads+=(empty&0xffff).to_bytes(2,'little')
            rom[a:a+len(heads)]=heads;h[0]=p;total+=p-a;ptr=(a-0x400000).to_bytes(3,'little')
            if part:T.second[t]=ptr
            else:T.dlg[t]=ptr
    print('text tables',total,'bytes, free in 3E/3F',[b-a for a,b in HALVES],'signs without a match',dict(lost))
def quest_items(rom,w,slim):
    """names (bank CC, in gaps) and descriptions (our bank) of the DS's twelve quest items for quest.asm"""
    D=dialog.raw('item_mes2');first=302;gaps=[[0xc0424,0xc047e],[0xc377c,0xc37d0]];names=b'';ptr=b'';text=b''
    for k,n in enumerate(foes.QUEST):
        g=next(g for g in gaps if g[1]-g[0]>=11);assert set(rom[g[0]:g[0]+11])=={255};rom[g[0]:g[0]+11]=b'\xff'+foes.encode(n).ljust(10,b'\xef');names+=(g[0]&0xffff).to_bytes(2,'little');g[0]+=11
        z=re.sub(b'[\x05\x06\x0b\x0c]',b'\xef',dialog.compose(D[first+0x19+k]));z=(dialog.pack(z) if dialog.width(z)<=212 else slim.put(z,212,215))+b'\0';ptr+=len(text).to_bytes(2,'little');text+=z
    at=QUESTTEXT+24;(w/'ds_quest_names.bin').write_bytes(names)
    (w/'ds_quest_descs.bin').write_bytes(b''.join((int.from_bytes(ptr[i:i+2],'little')+(at&0xffff)).to_bytes(2,'little') for i in range(0,24,2))+text);assert at+len(text)<=QUESTEND
    for i in range(6):                                          # not usable in battle: the records of the Pendant
        a=0xcff30+3*(0xf9+i-0xbc);assert set(rom[a:a+3])=={255};rom[a:a+3]=rom[0xcff30+3*(0xd6-0xbc):][:3];rom[0x24b400+0xf9+i-0xbc]=rom[0x24b400+0xd6-0xbc]
    a=rom.index(bytes.fromhex('a2f4'),0x1cfa70);b=rom.index(bytes.fromhex('e0f9'),a);assert b-a<12;rom[b+1]=0xff          # Organize keeps them
def ARENA(numbers):
    return sorted(x for x in numbers if x>251)+[e for e in (139,137,150) if e in numbers]          # and three originals to compare with
def arena(numbers,ev,place):
    """test ROM: room 512+k starts a fight with new enemy number k (two of them, bosses alone), then sets $7F016E to 1"""
    out={};A=foes.A
    for k,e in enumerate(ARENA(numbers)):
        hp=int.from_bytes(A[foes.STATS+24*e:foes.STATS+24*e+2],'little');two=hp<3000 and e not in(258,);n=numbers[e]
        def code(*parts):return b''.join(parts)
        objs=[[code(b'\xb8',T_DLG,b'\x00',b'\xe3\x00\xad\x08\xd9\x08\x0b\x06\x0c\x0a\x0c\xad\x08\xd8\x90\x00',b'\x56\x01\x6e\x01\xe3\x01\xb2')]]
        objs+=[[bytes([0x80,i,0,0xb0])] for i in range(7)]
        for j in range(2 if two else 1):objs.append([bytes([0x83,n,3+j,0x8b,(5,11)[j] if two else 8,7,0x0d,0,0x17,0,0xb2])])
        c=bytearray();ptr=[];base=32*len(objs)
        for o in objs:
            q=base+len(c);c+=o[0];end=base+len(c);c+=b'\x00';ptr+=[q]+[end]*15
        ev[90000+k]=bytes([len(objs)])+struct.pack(f'<{len(ptr)}H',*ptr)+bytes(c);out[512+k]=place[:5]+(90000+k,)+place[6:]
    (ROOT/'work'/'arena.txt').write_text('\n'.join(f'{512+k} {e} {numbers[e]:02X} {foes.msgs("monster")[e].strip() or "-"}' for k,e in enumerate(ARENA(numbers))),encoding='utf8')
    print('arena rooms',len(out));return out
def main():
    global T_DLG,FREE
    src,dst=Path(sys.argv[1]),Path(sys.argv[2]);swap=[int(x,16) for x in sys.argv[sys.argv.index('--swap-shared')+1].split(',')] if '--swap-shared' in sys.argv else []
    rom=bytearray(src.read_bytes());assert len(rom)==0x800000
    for a,b in TAKEN+FREE:assert set(rom[a:b])=={255},hex(a)
    if '--no-pit' not in sys.argv:FREE=pit.install(rom,dst,[(0x720000,0x72e000)],TAKEN+FREE)+[(a if a!=0x720000 else 0x72e000,b) for a,b in FREE]        # (the switch is for finding faults)
    T=learned();F,numbers,lost=foes.build(COLOURS&0xffff);T.enemy=lambda n:numbers.get(n) if n not in lost else None;T.item_rule=foes.item
    if lost:print('enemies left out',lost)
    left=story.install(rom,T,FREE) if '--no-story' not in sys.argv else None
    texts(rom,T);w=dst.parent/'rooms';w.mkdir(parents=True,exist_ok=True);T_DLG=T.dlg[8]
    print('exits of the shared rooms: SNES records %d, DS converts to the same %d'%check_exits())
    packed={};rom0=bytes(rom);left0=[tuple(s) for s in (FREE if left is None else left)]
    def fill(plan):
        rom=bytearray(rom0);put={};place={};short=[];w=dst.parent/'rooms'
        space=[list(s) for s in left0]
        def fit(n):                                                  # the smallest stretch with room for n bytes
            q=min((s for s in space if s[1]-s[0]>=n),key=lambda s:s[1]-s[0],default=None)
            if q is None:return None
            a=q[0];assert a>>16==(a+n-1)>>16,'crosses a bank: the game cannot unpack that';q[0]+=n;return a
        def store(raw):
            z=packed.get(raw)
            if z is None:z=packed[raw]=pack(raw)
            if z in put:return put[z]
            a=place.pop(z,None)
            if a is None:a=fit(len(z))
            if a is None:short.append(len(z));put[z]=0x720000;return 0x720000          # no room as things lie: go on, to learn all sizes, then start over
            put[z]=a;rom[a:a+len(z)]=z;return a
        def give_back(a):                                           # the place of an original block that is replaced
            b=story.packed_end(a)-1;rom[a:b]=b'\xff'*(b-a);space.append([a,b]) if a>>16==(b-1)>>16 else None
        p24=lambda a:(a|0xc00000 if a<0x400000 else a).to_bytes(3,'little')      # the original's half of the ROM is read at banks C0-FF
        wr,sw=worlds.install(rom,store,p24,give_back) if '--no-story' not in sys.argv else ([],(bytes(6),bytes(256)));(w/'ds_swirls.bin').write_bytes(sw[0]);(w/'ds_ovals.bin').write_bytes(sw[1]);(w/'ds_world_rooms.bin').write_bytes(worlds.stand_table(wr))
        names_at=max(space,key=lambda s:min(s[1],(s[0]|0xffff)+1)-s[0])
        s=names_at;at=s[0]+15&~15;z,ND,_,n=names.build(rom,at);assert at+len(z)<=s[1];rom[at:at+len(z)]=z;s[0]=at+len(z);print('names in full',n,len(z),'bytes')
        s=max(space,key=lambda s:min(s[1],(s[0]|0xffff)+1)-s[0]);assert min(s[1],(s[0]|0xffff)+1)-s[0]>=condensed.Lines.SIZE;slim=condensed.Lines(s[0]);s[0]+=condensed.Lines.SIZE
        for z in sorted(plan,key=len,reverse=True):                 # largest first
            if z not in put:
                a=fit(len(z));assert a is not None,('no room for',len(z),'bytes; left',sorted((s[1]-s[0] for s in space),reverse=True)[:8]);place[z]=a
        rec={};ev={};mp={};left={}                                    # (left: rooms left out and why)
        for i in range(512,669):
            if i<532 or i in (588,590):continue                     # nothing in the DS game leads there: 20 copies of a test room, two unused doubles
            d=ds_room(i);m,e=int.from_bytes(d[8:10],'little'),int.from_bytes(d[12:14],'little')
            if e not in ev and e not in left:
                z,_,share=slots.spread(ds_event(e) if i!=667 else pit.script(ds_event(e)),lambda n:arm9()[0x58D48+12*n+6]&3)
                if share:print('enemies sharing sprite memory in script',e,share)
                try:x,miss=assemble(z,T,known=pit.longer(z,T) if i==667 else watch(e,z))
                except Far as f:left[e]=str(f);continue
                if miss:left[e]=', '.join(sorted({y[2].rpartition(' ')[0] or y[2] for y in miss}));continue
                if len(x)>0x1700:left[e]=f'script too long ({len(x)})';continue
                if i==667:x=pit.helper(x)
                b=check(x);assert not b,(e,b[:3]);ev[e]=x
            if e in left:continue
            rec[i]=(d[0],d[10] if d[10]!=255 else STILL,d[4],d[6],m,e,tall(d[16:20]),d[5])
        if '--only' in sys.argv:
            only={x for a in sys.argv[sys.argv.index('--only')+1].split(',') for x in range(int(a.split('-')[0]),int(a.split('-')[-1])+1)};print('rooms ready in all',len(rec));rec={k:v for k,v in rec.items() if k in only}
        if '--arena' in sys.argv:rec=arena(numbers,ev,rec[659])        # test ROM only
        ready=sorted(rec);print('rooms ready',len(ready),ready);assert not any(effects.over(ev[v[5]]) for v in rec.values())       # more than 256 colours: they would run into the item bag
        for e in {v[5] for v in rec.values()}:ev[e]=store(camera.snes(effects.sounds(ev[e]),[(tuple(v[6]),layers(i)) for i,v in rec.items() if v[5]==e]))
        for i,v in sorted(rec.items()):
            if v[4] not in mp:
                z=restore(i if '--arena' not in sys.argv else 659)[0]
                if '--arena' in sys.argv:                            # open floor everywhere
                    h,_,l,c=maps.decode(z);z=maps.encode(h,l,[b'\0\0\0']*len(c))
                if '--arena' not in sys.argv:                          # the DS's own piece numbers: each room has its own table of pieces
                    h,_,l,_=maps.decode(z);raw,c=raw_layers(i);l=[bytes(q) for q in raw] if chips.third_table(i) else [*raw[:2],*l[2:]]
                    for x,y,w,was in HOLES.get(i,()):                # a hole in the haze, on the DS too: a piece that lies behind the picture among others before it
                        k=y*w+x;assert l[2][k]==was;l[2]=l[2][:k]+b'\x8d'+l[2][k+1:]          # 141, the same tile before it, as in the place opposite
                    z=maps.encode(h,l,c)
                mp[v[4]]=store(z)
        spare=rec.get(628) or rec[min(rec)];R=bytearray();M=bytearray();E=bytearray();X=bytearray();I=bytearray()
        for i in range(512,669):
            s,t,t3,base,m,e,view,pal=rec.get(i,spare);k=i-512
            if s==83:s=87                                           # the DS's song 83 is 47 without the heartbeats at its start (misc.calm); our 83-86 are the DS's four new pieces
            R+=bytes([s,t,t3,base])+(0x100+k).to_bytes(2,'little')+bytes([pal,ds_room(i)[1] if i in rec and '--arena' not in sys.argv else ds_room(628 if '--arena' not in sys.argv else 659)[1]])+(0x400+k).to_bytes(2,'little')+view
            M+=p24(mp[m]);E+=p24(ev[e]);I+=(0xE000+len(X)).to_bytes(2,'little')
            if i in rec:X+=b''.join(snes_exit(q) for q in ds_exits(i) if any(q))
        I+=(0xE000+len(X)).to_bytes(2,'little')
        for r in swap:
            x,miss=assemble(ds_event(event_id(r)),T);assert not miss,(hex(r),miss[:3]);p=0x3cf9f0+3*event_id(r);rom[p:p+3]=p24(store(x));print(f'shared room {r:X} now runs the converted DS script ({len(x)} bytes; the original has {len(snes_event(r))}, identical: {x==snes_event(r)})')
        w=dst.parent/'rooms';w.mkdir(parents=True,exist_ok=True)
        for n,b in (('records_',R),('maps',M),('events',E),('exit_index',I),('exits',X)):(w/f'ds_{n}.bin').write_bytes(b)
        dialog.font(rom);quest_items(rom,w,slim)
        ND.update(misc.install(rom,foes.messages(),(FOETABLES+sum(len(F[k]) for k in ('stats','ai_ptr','actors','rewards','pal_ptr')),0x7b7200),F['ai_ptr'],slim))
        def plain(z):
            if z not in put:put[z]=place.pop(z,None) or fit(len(z));assert put[z];rom[put[z]:put[z]+len(z)]=z
            return put[z]
        store.raw=plain;assert misc.calm(rom,plain)==87;own,note=smidge.install(rom,store,F,numbers);print('smidge sprite',note)
        own,note=schala.install(rom,store,own,numbers);print('Schala',note)
        if pit.HALL:a,note=stable.install(rom,store);rom[pit.HALL['at']:pit.HALL['at']+3]=p24(a);print('beasts of the hall (tiles before, now)',note)
        for k in ('stats','ai_ptr','actors','rewards','pal_ptr','ai','pal'):(w/f'ds_{k}.bin').write_bytes(own.get(k,F[k]))
        (w/'ds_sites.asm').write_text(sites(rom))
        for a,b in foes.weapon_sounds():rom[a]=b
        for a,b in foes.tech_rows()+foes.look_rows():assert rom[a:a+len(b)]==SNES[a:a+len(b)];rom[a:a+len(b)]=b
        rows,cp,n=chests.build(rec);(w/'ds_chest_list.bin').write_bytes(rows)
        (w/'ds_chest_ptr.bin').write_bytes(b''.join(v.to_bytes(2,'little') for i in range(512,669) for v in cp.get(i,(0xf402,0xf402))));print('treasure chests',n)
        CH=b''.join(p24(store(chips.piece_table(q))) for q in ((659 if '--arena' in sys.argv else i if i in rec else 628) for i in range(512,669)))
        T3={q:chips.third_table(q) for q in range(512,669) if q in rec};C3=b''.join(p24(store(T3[i]) if T3.get(i) and '--arena' not in sys.argv else 0) for i in range(512,669));(w/'ds_thirds.bin').write_bytes(C3)
        lists=b''.join(chips.packs(s)[:6]+(SNES[0x361c06+8*s:0x361c07+8*s] if s<0x40 else b'\xff')+b'\xff' for s in range(0x47));used={ds_room(i)[1] for i in rec if i<669}
        PK=b''.join(p24(store(b''.join(map(chips.planar,chips.ds_pack(n))))) if any(n in lists[8*s:8*s+6] for s in used) else bytes(3) for n in range(0xd5,0xef));own={}
        for i in sorted(rec):                                       # seven rooms with a graphics pack of their own (chips.moved)
            if '--arena' in sys.argv or not chips.moved(i)[0]:continue
            _,k,p=chips.moved(i);s=ds_room(i)[1];key=(s,k,p)
            if key not in own:own[key]=len(lists)//8;l=bytearray(lists[8*s:8*s+8]);l[k]=0xd5+len(PK)//3;lists+=l;PK+=p24(store(b''.join(map(chips.planar,p))))
            R[14*(i-512)+7]=own[key]
        if 647 in rec and '--arena' not in sys.argv:R[14*(647-512)+2]=0xd5+len(PK)//3;PK+=p24(store(chips.pattern()[0]))
        assert 0xd5+len(PK)//3<=0xff
        c=bytearray(b''.join(colour_set(n) for n in range(0x5b,0x74)));extra={}
        for i in sorted(rec):                                       # rooms that use a colour row above 7 in the place of a free one
            new=chips.rows(i)[1] if '--arena' not in sys.argv else {}
            if i==647:                                              # its pattern's three colours at 21-23, in the unused row 1
                assert not new and not chips.pixels(i,1)
                s=bytearray(colour_set(ds_room(i)[5]));s[8:14]=b''.join(v.to_bytes(2,'little') for v in chips.pattern()[2]);n=ds_room(i)[5];assert [q for q in rec if ds_room(q)[5]==n]==[i];c[210*(n-0x5b):210*(n-0x5a)]=s      # nobody else has its set
            if new or ds_room(i)[5]<0x5b and '--arena' not in sys.argv:         # the DS has its own version of every set of the original (evening sky of 553, ladder of 654): its rooms get that one
                key=(ds_room(i)[5],tuple(new.get(q,q) for q in range(1,8)))
                if key not in extra:extra[key]=0x5b+len(c)//210;c+=colour_set(*key)
                R[14*(i-512)+6]=extra[key]
        print('colour sets of their own',[(f'{k[0]:02X}',k[1]) for k in extra]);assert COLOURSETS+len(c)<=ANIMCOLOURS-0x100 and 0x5b+len(c)//210<=0xff;rom[COLOURSETS:COLOURSETS+len(c)]=c
        z=ds('PS_BIN/PaletteAnimeColor.bin');assert len(z)==0x800;rom[ANIMCOLOURS:ANIMCOLOURS+0x800]=z                    # stands for F67380-F67B7F, the same places in the same order
        for n,b in (('records',R),('lists',lists),('packs',PK),('chips',CH)):(w/f'ds_{n}.bin').write_bytes(b)
        assert TABLES+len(R)+len(M)+len(E)+len(I)+len(X)<=FOECODE
        if short:return list(put)                                   # the pieces, for a new try
        dst.write_bytes(rom);[shutil.copy(Path(__file__).with_name(n),w/n) for n in ('dsrooms.asm','quest.asm','tilesets.asm','names.asm','gear.asm','old.asm')]
        p=subprocess.run([str(ROOT/'toolchain'/'asar'/'asar.exe'),f'-Dcode=${CODE:X}',*(f'-D{k}=${v:X}' for k,v in ND.items()),f'-Dtables=${TABLES:X}',f'-Dfoecode=${FOECODE:X}',f'-Dfoeend=${DATA:X}',f'-Dfoetables=${FOETABLES:X}',f'-Dfoetablesend=${0x7B7000:X}',f'-Dai=${AIBANK:X}',f'-Daiwindow=${foes.AI_WINDOW:X}',f'-Dcolours=${COLOURS:X}',f'-Dcoloursets=${COLOURSETS:X}',f'-Danimcolours=${ANIMCOLOURS:X}',f'-Dsets=${SETS:X}',f'-Dsetsend=${QUEST:X}',f'-Dquest=${QUEST:X}',f'-Dquesttext=${QUESTTEXT:X}',f'-Dquestend=${QUESTEND:X}',str(w/'dsrooms.asm'),str(dst)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);print(p.stdout.strip());assert p.returncode==0
        if '--arena' not in sys.argv:import extras,staff,encyclopages;extras.install(dst);staff.install(dst);encyclopages.install(dst)
        r=bytearray(dst.read_bytes());assert len(r)==0x800000
        for j in (0xffdc,0x40ffdc):r[j:j+4]=b'\xff\xff\0\0'
        c=sum(r)&0xffff
        for j in (0xffdc,0x40ffdc):r[j:j+4]=(0xffff-c).to_bytes(2,'little')+c.to_bytes(2,'little')
        m=sorted(set(getattr(T,'moved',[])));print('questions whose answers lie on other lines than on the DS',len(m),m[:70])
        dst.write_bytes(r);print('packed',sum(map(len,put)),'bytes; free left',sum(b-a for a,b in space))
        print('left out:',collections.Counter(left.values()).most_common(12))
    plan=[]
    for _ in range(2):
        plan=fill(plan)
        if plan is None:return
        print('no stretch for some pieces: placing all',len(plan),'again, the largest first')
    raise SystemExit('the pieces do not fit')
if __name__=='__main__':main()
