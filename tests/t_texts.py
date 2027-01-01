"""The dialogue texts in the finished ROM against the DS's own, one by one. No emulator, half a minute: t_texts.py [rom]
Every name, item and number of the DS's text is there, in the same order (until 2026-12-28 Crono's short name, DS code c6 88, was lost), every word is there, no line is wider
than the window and no window has more than four lines; since build 6 also: asterisks (*sigh*) are there, what the DS centres stands in the middle, and no window holds only the last words of a sentence. The ROM's texts are found the way the game finds them: command B8 of the room scripts."""
import sys,re,collections;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')];a=sys.argv[1:];sys.argv=['x']
from roms import *;import events,dialog,text,story,snestext
rom=(R/(a[0] if a else 'build/rooms.sfc')).read_bytes();W=lambda p:rom[p]|rom[p+1]<<8
FILES_={**dict(enumerate(story.NAMES)),**dialog.FILE}
at24=lambda a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(rom[a:a+3],'little'));NEW=at24(at24(0x56e5)+13)+0xc00      # the table of the new rooms' scripts, as in t_scripts.py
def script(r):
    if r>=512:return events.parse(bytes(unlz(at24(NEW+3*(r-512)),rom)),events.snes_len)
    i=event_id(r);p=int.from_bytes(rom[0x3cf9f0+3*i:0x3cf9f3+3*i],'little');return events.parse(bytes(unlz(p&0x3fffff if p>=0xc00000 else p,rom)),events.snes_len)
at_=collections.defaultdict(collections.Counter);one={}                          # one: texts of the new rooms' files, which lie in several tables: (file, number) -> address
place=lambda t:t-0xc00000 if t>=0xc00000 else t if t>=0x400000 else t|0x400000     # where an address of the game lies in the file
TEXT={0xbb,0xc0,0xc1,0xc2,0xc3,0xc4}
for r in [*range(0x1f0),*range(532,669)]:                                        # which table of the ROM holds which file of the DS
    try:
        d=events.parse(bytes(ds_event(event_id(r) if r<512 else int.from_bytes(ds_room(r)[12:14],'little'))),events.ds_len);s=script(r)
    except Exception:continue
    x=[d[2][p+1] for p in sorted(d[3]) if d[2][p]==0xb8];y=[int.from_bytes(s[2][p+1:p+4],'little') for p in sorted(s[3]) if s[2][p]==0xb8]
    if len(x)==len(y):
        for f,t in zip(x,y):at_[f][t]+=1
    if r>=512 and len(set(x))==1==len(set(y)):
        u=[int.from_bytes(d[2][p+1:p+3],'little') for p in sorted(d[3]) if d[2][p] in TEXT];v=[s[2][p+1] for p in sorted(s[3]) if s[2][p] in TEXT];q=place(y[0])
        if len(u)==len(v):
            for k,l in zip(u,v):one[x[0],k]=(q&0xff0000)+W(q+2*l)
DS=lambda b:[(0x0d if b[i]==0xc5 and b[i+1]==0xaf else 0x13+b[i+1]-0xb7 if b[i]==0xc5 and b[i+1]<=0xbd else 0x20 if b[i]==0xc5 and b[i+1]==0xbe else 0x0d if b[i]==0xc5 and b[i+1]==0xaf else 0x1a if b[i+1]==0x88 else 0x1f if b[i+1]==0x81 else 0x1b+b[i+1]-0x82) for i in cut(b) if b[i]==0xc5 and b[i+1]!=0xbf or b[i]==0xc6 and b[i+1] in(0x81,0x82,0x83,0x84,0x88)]
def cut(b):
    i=0;out=[]
    while i<len(b):
        out.append(i);i+=2 if b[i] in(0xc2,0xc5,0xc6) else 1
    return out
def plain(b):
    """codes and signs of a ROM text, words unpacked"""
    o=[];i=0
    while i<len(b):
        c=b[i]
        if 0x21<=c<=0x9f:o+=plain(snestext.WORDS[c-0x21])
        elif c in snestext.ARGS:o.append((c,b[i+1]));i+=1
        else:o.append(c)
        i+=1
    return o
letters=lambda t:re.sub('[^A-Za-z0-9]','',t);bad=[];n=0
import io,contextlib,classic                                                     # lines the original's scripts show are the original's (t_classic.py); here only what the DS added, with the SNES's names for classic things
with contextlib.redirect_stdout(io.StringIO()):
    from assemble import learned
    T_=learned();story.SNES_TABLES.update({k:bytes(T_.dlg[k]) for k in range(26)});CLASSIC=story.asked()
for f,name in sorted(FILES_.items()):
    if f not in at_:continue
    t=at_[f].most_common(1)[0][0];q=place(t);D=text.raw(name)
    for i,b in enumerate(D):
        if not b or (f,i) in CLASSIC:continue
        b=classic.rename(b)
        if f in dialog.FILE and (f,i) not in one:continue
        p=one.get((f,i)) or (q&0xff0000)+W(q+2*i);e=p
        while rom[e]:e+=1+snestext.ARGS.get(rom[e],0)
        z=plain(rom[p:e]);n+=1;want=DS(b);got=[0x0d if c in(0x0d,0x0e,0x0f) else c for c in z if not isinstance(c,tuple) and (0x0d<=c<=0x0f or 0x13<=c<=0x20)]
        if want!=got:bad.append((name,i,'names',[hex(c) for c in want],[hex(c) for c in got],text.show(b)[:70]))
        x=letters(re.sub(r'\{c6\}\{95\}.*?\{c6\}\{96\}|\{..\}','',re.sub(r'\{c6\}\{(99|9a|9b|9c)\}',lambda m:'ABXY'[int(m[1],16)-0x99],text.show(b))));y=letters(snestext.show(bytes(c for c in z if not isinstance(c,tuple) and c>=0xa0 and c!=0xee)))
        x=x.replace(letters('SECUIRTY'),letters('SECURITY'))                       # a misprint of the DS (five times in room 622), put right in dialog.py, SLIPS
        if x!=y:bad.append((name,i,'words',x[:60],y[:60]))
        if text.show(b).count('*')!=z.count(0xf2):bad.append((name,i,'asterisks',text.show(b).count('*'),z.count(0xf2)))
        if re.search(r' - ?(!|\?|$)',snestext.show(bytes(c for c in z if not isinstance(c,tuple)))):bad.append((name,i,'dash apart',text.show(b)[:60]))
        mid=b[:2]==b'\xc6\x80' and b'\xc5\xbf' not in b;lines=[[]];marks=[5]                         # lines of the text and the code each begins with
        for c in z:
            if c in(5,6,9,10,11,12):lines.append([]);marks.append(c)
            else:lines[-1].append(c)
        if mid:
            for l,m in zip(lines,marks):
                w=lambda q:dialog.usual([c for c in q if not isinstance(c,tuple)])
                if l and l[0]==(4,w(l)) and m==5 and 0x1f in l:continue                                       # the game works it out: the rest's width must be right
                body=l
                while body and body[0]==0xef:body=body[1:]
                left=4*(len(l)-len(body))+(12 if m in(6,10,12) else 0);at=left+w(body)/2
                if body and 0x0d not in body and abs(at-120)>3:bad.append((name,i,'not in the middle',at,text.show(b)[:60]))
        page=[[]]
        for l,m in zip(lines,marks):
            if m in(9,10,11,12):page.append([])
            page[-1].append(l)
        for p1,p2 in zip(page,page[1:]):
            if len(p1)==4 and len(p2)==1 and p1[3] and p1[3][-1] not in(0xde,0xdf,0xe8,0xf1,0xe2,0xe6,0xe3,0xf2):bad.append((name,i,'last words alone',snestext.show(bytes(c for c in p2[0] if not isinstance(c,tuple)))))
        rows=0;wide=0
        for c in z+[0x0b]:
            c=c if not isinstance(c,tuple) else 3
            if c in(5,6,9,10,11,12,0x0b):
                rows+=1
                if wide>(240 if b'\xc6\x80' in b else dialog.MAX+1):bad.append((name,i,'line too wide',wide))
                wide=dialog.INDENT if c in(6,10,12) else 0
                if c in(9,10,11,12):
                    if rows>dialog.LINES:bad.append((name,i,'lines in one window',rows))
                    rows=0
            else:wide+=dialog.width(bytes([c]))
k=collections.Counter(x[2] for x in bad)
for x in [x for x in bad if x[2]!='names' or '0x1a' not in x[3]][:25]:print('BAD ',*x)
print('texts',n,'files',len([f for f in FILES_ if f in at_]),'of',len(FILES_),'faults',dict(k));print('PASS' if not bad and n>900 else 'FAIL');sys.exit(bool(bad) or n<=900)
