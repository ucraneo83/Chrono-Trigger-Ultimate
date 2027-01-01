"""Tables for extras.asm: which mark opens which page of the Extras. The orders come from the DS program (docs/EXTRAS.md), the pages are v0.36's in the same order.
make(rom) gives the text of extras_tables.asm and the addresses the code needs."""
import sys,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;import foes,inputs
from chips import overlay;from pages import TABLEEND
LISTS=((0x2140454,0x9e),(0x213fd74,0x58))              # the bestiary's two lists in overlay 9: records of ten halfwords, the third is the enemy
MATES=((53,54),(55,56),(58,181,182),(62,63),(64,65),(97,98),(107,108),(110,111),(147,148,173),(160,165,168),(176,177,178),(179,180),(183,190),(184,185),(203,204,205),(206,237,239),(209,210,211),(215,216),(246,247))
ITEM=0x8000
def eras(item):
    """enemies and items (item: DS code -> number in the bag) that open the eight eras of the Treasure Atlas"""
    return ([154,188],[250],[168,58,189,ITEM|item(0x42)],[ITEM|item(0x55),ITEM|item(0x3016)],[190,ITEM|item(0x3026)],[239],[176],[296])
def itemnumbers(rom):
    """the number in the bag for each of v0.36's 268 pages of things; 0 for the eight things of the Arena and the last twelve, the quest items"""
    old=inputs.item18();r=bytes(rom);k=r.find(old[:32]);best=(0,0)                  # names.py changes some of its numbers: the place that is most like it
    while k>=0:best=max(best,(sum(a==c for a,c in zip(old,r[k:k+268])),k));k=r.find(old[:32],k+1)
    assert best[0]>200,best;assert not any(r[0x24E7CB:0x24E7D7]),'something was written over the end of the viewer\'s list of things (E4E6CB)'
    return bytes(rom[best[1]:best[1]+256])+bytes(12)
def make(rom):
    i=bytes(rom).index(bytes.fromhex('0204100c080a060e'));pages=i-22;at=lambda p:p|(0xc00000 if p<0x400000 else 0)
    o=overlay(9);base=OV9;foe=[struct.unpack_from('<H',o,a-base+20*k+4)[0] for a,n in LISTS for k in range(n)]
    assert len(foe)==246 and max(foe)<380,(len(foe),max(foe))
    r=bytes(rom);items=itemnumbers(rom);songs=bytes(rom[i+8:i+8+69])
    N=foes.numbers();of=list(range(256))
    for e,v in N.items():of[v]=e
    w=lambda L:'\n'.join(' dw '+','.join(f'${v:04X}' for v in L[a:a+16]) for a in range(0,len(L),16))
    b=lambda L:'\n'.join(' db '+','.join(f'${v:02X}' for v in L[a:a+16]) for a in range(0,len(L),16))
    pairs=[v for g in MATES for a in g for c in g if a!=c for v in (a,c)]+[v for a in range(225,230) for c in range(224,a) for v in (a,c)]+[0xffff]
    import encyclopages,encyclo;things=encyclopages.things(rom);E=eras(foes.item);t=['; made by extras.py','SongList:',b(songs),'SongEnd:','FoeOf:',w(of),'Mates:',w(pairs),'FoePage:',w(foe),'ItemPage:',b(items),'OldItem:',w([o for _,o in things]),'UseLine:',w([encyclo.useline(c) for c,_ in things]),
       'FilmPage:',b(FILMS),'PicturePage:',b(PICTURES),'AtlasPage:',b(ATLAS),'Eras:',' dw '+','.join(f'Era{n}' for n in range(8)),'EraLists:']
    for n,L in enumerate(E):t+=[f'Era{n}:',w([*L,0xffff])]
    q=encyclopages.rooms(rom);t+=['RoomEra:',b(q['era']),'RoomFirst:',b(q['first'])];m=bytearray(b'\0');off=[]
    for L in q['marks']:                                                       # how many marks a room has, then x and y of each
        off.append(len(m) if L else 0);m+=bytes([len(L),*(v for xy in L for v in xy)]) if L else b''
    t+=['MarkOf:',w(off),'MarkList:',b(m)]
    import re;B=[q for q in re.finditer(rb'\x85\x02\xe2\x20\x4c(..)',bytes(rom[0x5f000:0x60000]),re.S)];assert len(B)==1,len(B);j=0x5f000+B[0].start();move=bytes(rom).rindex(bytes.fromhex('89204ad00c'),0,j);start=(j&~0xffff)|int.from_bytes(B[0][1],'little')      # sta $02, sep #$20, jmp Browse (mod35.asm): Browse moves when code is put before it
    m=re.search(rb'\x48\xa9\x00\x20..\x20..\x68\x20..\x20..\xa9\xff\x20..\x6b',r[0x5f000:0x60000],re.S);film=0xc5f000+m.start();call=b'\x22'+film.to_bytes(3,'little')      # PlayInline of mod35.asm, as arena.py finds it
    calls=[q.start() for q in re.finditer(re.escape(call),r)];field=[q.start() for q in re.finditer(re.escape(b'\x5c\xd3\x39\xff'),r)];assert calls and len(field)==1,(calls,field)
    t+=['pushpc',*(f'org ${at(q):06X}\n jsl FilmSeen' for q in calls),f'org ${at(field[0]):06X}\n jml FieldSweep','pullpc']
    scr=[m.start() for m in re.finditer(rb'\xa8\xe2\x20\x20..\x22\x00\xed\xdc\x22',r,re.S)];ent=[m.start() for m in re.finditer(re.escape(b'\xbf'+(0xc00000|i).to_bytes(3,'little')),r)];assert len(scr)==1==len(ent),(scr,ent)
    return '\n'.join(t)+'\n',dict(screen=at(scr[0]),entries=at(ent[0]),quantity=int.from_bytes(r[scr[0]+11:scr[0]+14],'little'),saves=SAVES,playfilm=film,fieldnext=0xff39d3,pages=at(pages),sections=at(i),leaf=at(move),browse=at(start),items=len(things),foecount=len(set(foe)))
SAVES=0x59c                                            # (the original reads it at C2D227 for the save screen: two bytes) where a file counts its saves, from the file's start (7E2400 in play)
OV9=0x21216e0                                          # where overlay 9 of the DS program lies
# pages without a mark of their own are always open (FF). Seen 2026-12-28 with work/extraspages.py
FILMS=[0xff,*range(1,10)]                              # our film numbers are the pages' order; the opening is always there
PICTURES=[*range(30),0xff]                             # the 31st is ours
ATLAS=[0,0,0,1,1,1,1,2,2,2,2,3,3,4,5,6,7]              # Prehistory, Antiquity, Middle Ages, Present, Future, and with a page of encyclopages.py each: End of Time, Black Omen, Bonus Areas
def install(path):
    """onto the finished ROM: the code goes into the first free stretch of a bank that is long enough"""
    import subprocess,re
    r=bytearray(path.read_bytes());t,a=make(r);S=Path(__file__).parent;(S/'extras_tables.asm').write_text(t,newline='\n')
    m=next(m for m in re.compile(rb'\xff{9216,}').finditer(bytes(r),TABLEEND) if (m.start()+16)>>16==(m.start()+16+0x23d0)>>16);at=m.start()+16
    p=subprocess.run([str(ROOT/'toolchain'/'asar'/'asar.exe'),*(f'-D{k}=${v:X}' for k,v in dict(a,code=at,codeend=at+0x23d0).items()),str(S/'extras.asm'),str(path)],capture_output=True,text=True)
    if p.returncode:raise SystemExit(p.stdout[-1500:]+p.stderr[-2500:])
    print('Extras open entry by entry; code at',hex(at),p.stdout.strip()[-40:])
if __name__=='__main__':
    t,a=make((ROOT/'build'/'rooms.sfc').read_bytes());print({k:hex(v) for k,v in a.items()});print(t[:900])
