"""Bytes of the original that only look free: every stretch of FF or 00 shorter than 200 bytes that this ROM writes over must be known here with its reason. No emulator. t_borrowed.py [rom]
In builds 1 to 6 our script command FD lay on 16 bytes FF at C0F9F2: the peak of the sine table C0F900-C0FAFF, which fights and maps read for leaps and curves."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')];name=sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc';sys.argv=sys.argv[:1]
from roms import SNES as d
o=(R/name).read_bytes()
KNOWN={0xCC040E:'rows of new gear at the end of a table',0xCC0424:'filler behind that table: names of the quest items (build_rooms.quest_items)',0xDEFF51:'end of a list of texts that misc.py builds anew in its own 256 bytes',
 0xCC0744:'records of new equipment, rows of the table that the original leaves empty',0xCC079E:'the same',0xF61DB3:'v0.36: list behind the last tile set',0xF6205E:'v0.36: tile packs of the new sets',
 0xCD6430:'lists of techs: rows behind the last one (Starfall)',0xE425B5:'pointers of new figures, behind the last one',0xE42784:'the same, their colours',0xE42984:'the same, their steps'}
TABLES={(0xC0F900,0xC0FB00):'sine table'}                                              # never to be touched
bad=0
for (a,b),what in TABLES.items():
    if o[a-0xc00000:b-0xc00000]!=d[a-0xc00000:b-0xc00000]:bad+=1;print('FAIL',what,f'{a:06X}-{b-1:06X} is changed at',[f'{0xc00000+i:06X}' for i in range(a-0xc00000,b-0xc00000) if d[i]!=o[i]][:20])
n=i=0;seen=set()
while i<0x400000:
    if d[i:i+4096]==o[i:i+4096]:i+=4096-(i&4095);continue                                # nothing changed here
    if d[i]==o[i] or d[i] not in(0,255):i+=1;continue
    c=d[i];a=i
    while a and d[a-1]==c:a-=1
    b=i
    while b<0x3fffff and d[b+1]==c:b+=1
    used=sum(d[k]!=o[k] for k in range(a,b+1))
    if 16<=b-a+1<200 and used>=6:
        n+=1
        if 0xc00000+a not in KNOWN:bad+=1;print('FAIL',f'{0xc00000+a:06X}-{0xc00000+b:06X}: {b-a+1} bytes {c:02X}, {used} of them written over, and nobody has said why they are free; before it',d[a-8:a].hex(' '),'after it',d[b+1:b+9].hex(' '))
    i=b+1
print('FAIL' if bad else 'PASS','short stretches written over',n,'bad',bad);sys.exit(bool(bad))
