"""The SNES's script and names for everything the SNES had (user, 2026-12-31), read from the finished ROM and compared with the original game, letter by letter: no emulator.
1. each text the original's scripts show, in its table and under its number, and the lines of its answers in our scripts; 2. names of items, techs and enemies; 3. descriptions, enemy messages, messages after a fight, places;
4. chapters, eras, settings and the messages of chests: bytes of the original; 5. what the DS added still has its own name; 6. no new text calls a classic thing by its DS name."""
import sys,re;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')]
import io,contextlib
from story import NAMES,ROOMS,old_ranges,asked,SNES_TABLES,parse,snes_event,event_id,unlz                # src/dsport/story.py
import story,classic,foes,dialog,snestext as st
from assemble import learned
from roms import SNES
rom=(R/'build'/'rooms.sfc').read_bytes();bad=0;at24=lambda d,a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(d[a:a+3],'little'));w=lambda d,a:d[a]|d[a+1]<<8
def check(ok,t,*x):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',t,*([] if ok else x))
def text(d,a):
    """a text with its words written out"""
    o=b''
    while d[a]:
        c=d[a];n=1+st.ARGS.get(c,0);o+=st.WORDS[c-0x21] if 0x21<=c<=0x9f else d[a:a+n];a+=n
    return o
with contextlib.redirect_stdout(io.StringIO()):T=learned();_,old=old_ranges(T);SNES_TABLES.update({k:bytes(T.dlg[k]) for k in range(26)});ask=asked()
# 1. our scripts of the original's rooms name their table themselves: room by room the same number must show the same line
n=diff=0;lines=[];answers=[];done=set()
where={SNES_TABLES[k]:k for k in SNES_TABLES}
for r in ROOMS:
    i=event_id(r)
    if i in done:continue
    done.add(i);_,_,c,at=parse(bytes(unlz(at24(rom,0x3cf9f0+3*i),rom)));tabs=[int.from_bytes(c[q+1:q+4],'little') for q in sorted(at) if c[q]==0xb8];_,_,c0,a0=parse(snes_event(r));olds=[bytes(c0[q+1:q+4]) for q in sorted(a0) if c0[q]==0xb8]
    if not tabs or not olds or len(set(tabs))!=1 or len(set(olds))!=1:continue
    k=where[olds[0]];a=tabs[0];a=a-0xc00000 if a>=0xc00000 else a;seen=set()
    for q in sorted(at):
        if c[q] in(0xbb,0xc0,0xc1,0xc2,0xc3,0xc4) and (k,c[q+1]) in ask:
            j=c[q+1];n+=1
            if rom[(a&~0xffff)|w(rom,a+2*j):][:len(old[k,j])+1]!=old[k,j]+b'\0':lines.append((hex(r),j))
            if c[q] in(0xc0,0xc3,0xc4) and ask[k,j] and (c[q+2]>>2&3,c[q+2]&3)!=ask[k,j]:answers.append((hex(r),j,ask[k,j],c[q+2]&15))
check(n>4000 and not lines,f'lines the scripts of the original\'s rooms show: {n}, letter by letter the original\'s',len(lines),lines[:8]);check(not answers,'the lines of their answers',answers[:8])
# 2. names as the lists read them
import names
with contextlib.redirect_stdout(io.StringIO()):z,D,_,_=names.build(bytearray((R/'build'/'tree'/'Native36.sfc').read_bytes()),0x720000)
at=next((i for i in range(0x720000,0x7f0000,16) if rom[i:i+64]==z[:64]),None);check(at is not None,'the block of names is in the ROM')
with contextlib.redirect_stdout(io.StringIO()):_,D2,_,_=names.build(bytearray((R/'build'/'tree'/'Native36.sfc').read_bytes()),at) if at is not None else (0,D,0,0)
name2=lambda tab,k:(lambda p:''.join(' ' if c==0xef else classic.LETTER.get(c,'') for c in rom[p+1:p+1+(rom[p]&127)] if c>=0xa0))((at&~0xffff)|w(rom,D2[tab]+2*k))
for tab,N in (('itemptr',classic.items()),('techptr',classic.techs()),('foeptr',classic.enemies())):
    e=[(k,t,name2(tab,k)) for k,t in N.items() if name2(tab,k)!=t];check(not e,f'{len(N)} names of {tab[:-3]}s',len(e),e[:6])
new={n:name2('itemptr',n) for n in foes.NEW_ITEMS.values()};check(all(new.values()) and len(set(new.values()))==len(new),f'{len(new)} things the DS added have its names, among them '+', '.join(list(new.values())[:4]),[hex(k) for k,v in new.items() if not v])
# 3. and 4.
def same(t,a,n,step=2):
    e=[i for i in range(n) if text(rom,(a&~0xffff)|w(rom,a+step*i))!=text(SNES,(a&~0xffff)|w(SNES,a+step*i))];check(not e,t,len(e),e[:10])
same('tech descriptions',0xc3a09,121);same('enemy messages',0xccbc9,227);same('chapters',0x3fd03e,26);same('eras on the save screen',0x3fd398,7);same('names of the settings',0x3fd3fe,50)
tab=(rom[0x25681]<<16|w(rom,0x2567b))&0x3fffff                                 # as the map reads it: ldx #table, lda #bank
e=[i for i in range(112) if i not in(91,92) and text(rom,(tab&~0xffff)|w(rom,tab+2*i))!=classic.place(i)];check(not e,'names of places on the maps',len(e),e[:10]);check(all(text(rom,(tab&~0xffff)|w(rom,tab+2*i)) for i in(91,92)),'and the two the DS added')
check(rom[0x1eff00:0x1f0000]==SNES[0x1eff00:0x1f0000],'messages of treasure chests')
def find(L):
    """where the ROM keeps a table of texts that stand in one bank: the place of two of them, then the table whose entries point there"""
    import re
    ks=sorted(L,key=lambda k:-len(L[k]))[:2];at=[[m.start() for m in re.finditer(re.escape(dialog.pack(L[k])+b'\0'),rom)] for k in ks]
    for a in at[0]:
        for b in at[1]:
            if a>>16==b>>16:
                for m in re.finditer(re.escape((a&0xffff).to_bytes(2,'little')),rom[a&~0xffff:(a|0xffff)+1]):
                    tab=(a&~0xffff)+m.start()-2*ks[0]
                    if tab>=a&~0xffff and w(rom,tab+2*ks[1])==b&0xffff:return tab
for t,L in (('descriptions of items',{n:classic.plain(0xc0000|w(SNES,0xc2eb1+2*n)) for n in classic.items()}),('messages after a fight',{i:classic.plain(0xe0000|classic.word(0xeef11+2*i)) for i in range(14)})):
    a=find(L);e=[k for k,z in L.items() if a is None or text(rom,(a&~0xffff)|w(rom,a+2*k))!=z];check(a is not None and not e,f'{len(L)} {t}',len(e),e[:10])
# 6.
hit=[]
for f in dialog.FILE.values():
    for k,b in enumerate(dialog.raw(f)):
        if b:
            t=classic.letters(re.sub(b'[\x05\x06\x09-\x0c]',b'\xef',dialog.compose(b)));t=re.sub(' +',' ',t)
            hit+=[(f,k,a) for a in classic.TERMS if a in t]
check(not hit,'no new text says a DS word for a classic thing',hit[:8])
print('PASS' if not bad else 'FAIL',bad);sys.exit(bool(bad))
