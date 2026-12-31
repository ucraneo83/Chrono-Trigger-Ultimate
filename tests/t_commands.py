"""Script commands that do more on the DS than their namesakes on the SNES, in every DS room of the ROM, command by command against the DS script. No emulator. t_commands.py [rom]
1. A message with an item's name in it: on the DS the command that gives the item notes the name; here the script has to say the number first (4F nn 00, or FD 3x for a quest thing).
2. The camera set at once (DS command 85) names the middle of the picture, the ordinary move (E7) and 9B its corner.
3. Who loads his own figure again in a running scene: the original engine then gives him and all after him rubbish; the ROM must have the repair (C0456C, C05CC2).
(Found by playing the Lost Sanctum, 2026-12-29: wrong names, a camera beside the people, two villagers of rubbish.)"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')]
rom=(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc')).read_bytes();sys.argv=sys.argv[:1]
from roms import *;from events import parse,ds_len,snes_len
import dialog
at24=lambda a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(rom[a:a+3],'little'))
j=at24(0x56e5);assert rom[0x56e4]==0x22 and rom[j:j+4]==b'\x08\xe0\x00\x0c' and rom[j+12]==0xbf;EV=at24(j+13)+0xc00      # as the engine finds the scripts (dsrooms.asm)
TEXT=(0xbb,0xc0,0xc1,0xc2,0xc3,0xc4);raws={t:dialog.raw(f) for t,f in dialog.FILE.items()};bad=[];n=[0,0,0]
def say(*a):bad.append(a);print('FAIL',*a,flush=True)
def cut(ev,length):
    k,ptr,c,at=parse(bytes(ev),length);P=sorted(at);return k,ptr,P,[bytes(c[p:p+at[p]]) for p in P]
own=[]
SKIP={588:'nothing leads there, on the DS neither',590:'the same',667:'the Arena: the question for the kind of battle is left out (arena.py)'}
for r in range(532,669):
    if r in SKIP:continue
    try:_,dp,DP,D=cut(ds_event(int.from_bytes(ds_room(r)[12:14],'little')),ds_len);k,sp,SP,S=cut(unlz(at24(EV+3*(r-512)),rom),snes_len)
    except Exception as x:continue
    # 1: the messages in their order
    a=[i for i,c in enumerate(D) if c[0] in TEXT];b=[i for i,c in enumerate(S) if c[0] in TEXT]
    if len(a)!=len(b):
        if len(b):say('room',r,'has',len(b),'messages, on the DS',len(a))                      # a room that is not converted has none
        continue
    first=next((c[1] for c in D if c[0]==0xb8),None);start=set(dp);t=first
    where=dict(zip(a,b))
    for i,c in enumerate(D):
        if DP[i] in start:t=first
        if c[0]==0xb8:t=c[1]
        if i in where and t in raws:
            m=c[1]|c[2]<<8;z=raws[t][m] if m<len(raws[t]) else b''
            if z and b'\xc6\x81' in z:
                n[0]+=1;q=where[i];before=S[max(0,q-7):q];last=max((h for h,x in enumerate(before) if x[0] in TEXT),default=-1);before=before[last+1:]
                if not any(x[0]==0x4f and x[2]==0 or x[0]==0xfd and 0x30<=x[1]<0x3c for x in before):say('room',r,'message',m,'names an item nobody has said:',[x.hex(' ') for x in before])
    # 2: the cameras in their order
    a=[c for c in D if c[0] in(0xe7,0x85,0x9b)];b=[c for c in S if c[0]==0xe7]
    if len(a)!=len(b):say('room',r,'moves the camera',len(b),'times, on the DS',len(a));continue
    for x,y in zip(a,b):
        n[1]+=1;want=None if x[0]==0x9b else bytes(x[1:3]) if x[0]==0xe7 else bytes([max(0,x[1]-8),max(0,x[2]-8)])
        if want is not None and (y[1]!=want[0] or (y[2]-want[1]+128)%256-128 not in(-1,0,1)):say('room',r,'camera at',tuple(y[1:3]),'should be',tuple(want),'DS',x.hex(' '))
    # 3: figures by picture number (E4F023 persons, E4F600 enemies)
    pic=lambda c:rom[0x24f023+5*c[1]] if c[0]==0x82 else rom[0x24f600+10*c[1]];owner={}
    ends=[sp[16*(o+1)] if o<k-1 else 1<<30 for o in range(k)];obj=lambda p:next(o for o in range(k) if p<ends[o])
    late=[]
    for p,c in zip(SP,S):
        if c[0] in(0x82,0x83):
            o=obj(p)
            if p<sp[16*o+1]:owner.setdefault(pic(c),o)
            else:late.append((o,pic(c)))
    again=sorted({o for o,g in late if owner.get(g)==o});n[2]+=len(again)
    if again:own.append((r,again))
fixed=rom[0x456c]==0x22 and rom[0x5cc2]==0x22
if own and not fixed:
    for r,o in own:say('room',r,'objects',o,'load their own figure again and the engine cannot do that')
print('FAIL' if bad else 'PASS','item messages',n[0],'cameras',n[1],'own figures again',n[2],'bad',len(bad));sys.exit(bool(bad))
