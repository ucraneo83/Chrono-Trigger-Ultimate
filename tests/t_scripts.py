"""The DS's scripts read rightly? No emulator, seconds. A wrong length for one of the DS's own commands leaves scraps behind it: a stray "end of scene" (00), calls to objects that do not exist.
Until 2026-12-27 19:05 command BE was taken one byte too short: in rooms 6D and 12E scenes ended before they gave the controls back."""
import sys,difflib,re;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')]
from roms import *;import events
bad=[];read=0;ids=[int(m[1]) for m in (re.match(r'PS_BIN/Atel/Atel_(\d+)\.dat$',k) for k in FILES) if m]
for i in ids:                                                                    # calls to objects beyond the last one, in commands that can run
    try:n,ptr,c,at=events.parse(ds_event(i),events.ds_len)
    except Exception:continue
    read+=1;reach=set();st=[q for q in ptr if q in at]
    while st:
        p=st.pop()
        while p in at and p not in reach:
            reach.add(p)
            if c[p] in events.DS_JUMPS:st.append(events.target(c,p,at[p]))
            if c[p] in(0,0x10,0x11):
                if c[p]==0:st.append(p+1)
                break
            p+=at[p]
    bad+=[('script',i,'at',p,'calls object',c[p+1]>>1,'of',n) for p in sorted(reach) if c[p] in(2,3,4) and c[p+1]>>1>=n]
seen=set();pairs=0
for r in range(0x1f0):                                                           # against the original: an end of scene it does not have, right behind a command only the DS has
    e=event_id(r)
    if e in seen:continue
    seen.add(e)
    try:_,_,sc,sa=events.parse(snes_event(r));_,_,dc,da=events.parse(ds_event(e),events.ds_len)
    except Exception:continue
    pairs+=1;A=[sc[p] for p in sorted(sa)];Dp=sorted(da);D=[dc[p] for p in Dp];ins=set()
    for t,i,j,k,l in difflib.SequenceMatcher(None,A,D,autojunk=False).get_opcodes():
        if t in('insert','replace'):ins|=set(range(k,l))
    for q in sorted(ins):
        if D[q] in events.DS_NEW and D[q]!=0xa4 and q+1 in ins and q+1<len(D) and D[q+1]==0:bad.append(('room',hex(r),'at',Dp[q],bytes(dc[Dp[q]:Dp[q]+da[Dp[q]]]).hex(' '),'then an end of scene'))      # A4 02 jumps over an end of its own
# the new rooms' scripts as the ROM holds them: none may use 7F03FC or 7F03FE as a variable of its own (FE, FF), they are the engine's. 617 and 621 gather the party with the engine's own counter in 7F03FE (1, one more for each follower, 3 = all there), on purpose: watched in both ways 2026-12-27, frame for frame the same
rom=(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc')).read_bytes();at24=lambda a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(rom[a:a+3],'little'))
j=at24(0x56e5);assert rom[0x56e4]==0x22 and rom[j:j+4]==b'\x08\xe0\x00\x0c' and rom[j+12]==0xbf,'the routine that finds the scripts (DsEventPointer) looks different';E=at24(j+13)+0xc00;own=0;done=set()      # as the engine finds the table
WHERE={0x12:(1,),0x13:(1,),0x4F:(2,),0x51:(1,2),0x5B:(2,),0x5F:(2,),0x71:(1,),0x72:(1,),0x73:(1,),0x75:(1,),0x76:(1,),0x77:(1,),0x7F:(1,),0x21:(2,3),0x22:(2,3)}
for r in range(512,669):
    q=at24(E+3*(r-512))
    if q in done:continue
    done.add(q)
    try:_,_,c,at=events.parse(unlz(q,rom))
    except Exception as x:bad.append(('new room',r,'not readable',repr(x)[:60]));continue
    own+=1;bad+=[('new room',r,'at',p,bytes(c[p:p+at[p]]).hex(' '),"uses the engine's 7F03FC or 7F03FE") for p in sorted(at) if any(c[p+i] in(0xFE,0xFF) for i in WHERE.get(c[p],())) and not(r in(617,621) and bytes(c[p:p+at[p]]) in(b'\x4f\x01\xff',b'\x71\xff',b'\x12\xff\x03\x03\x03'))]
print('new rooms read from the ROM',own)
# a condition that asks for a value nobody writes can never be true: until 2026-12-28 the organ of the cathedral (81) waited for 6B in variable 64, written on the DS by command FB, and the story stopped there
SETS={0x63:(2,),0x64:(2,),0x67:(2,),0x69:(2,),0x6B:(2,),0x4F:(2,),0x50:(3,),0x51:(2,),0x52:(2,),0x53:(3,),0x54:(3,),0x19:(1,),0x1C:(1,),0x20:(1,),0x55:(1,),0x6F:(1,),0x71:(1,),0x72:(1,),0x73:(1,),0x75:(1,),0x76:(1,),0x77:(1,),0x7F:(1,),0x21:(2,3),0x22:(2,3),0x23:(2,),0x24:(2,),0x26:(2,),0x5B:(2,),0x5D:(2,),0x5E:(2,),0x5F:(2,),0x60:(2,),0x61:(2,),0xC7:(1,),0xCF:(1,),0xD7:(2,),0xC0:(),0x48:(3,4),0x49:(3,4)}
def waits(c,at):
    w={c[p+i] for p in at for i in SETS.get(c[p],()) if i<at[p]};return {(c[p+1],bytes(c[p+2:p+4]).hex(' ')):p for p in at if c[p]==0x12 and c[p+1] not in w and (c[p+3]==0 and c[p+2] or c[p+3] in(2,4,6) and c[p+2])}
asked=0                                                                          # the DS has the same in 588, 590, 628 (its dummy script), 625 (two places for the party, both good) and 641 (colours): nothing hangs on them
for r in [*range(0x1f0),*range(532,669)]:
    try:
        q=at24(E+3*(r-512)) if r>=512 else at24(0x3cf9f0+3*event_id(r));_,_,c,at=events.parse(unlz(q,rom))
        old=waits(*events.parse(snes_event(r))[2:]) if r<512 else {}
    except Exception:continue
    asked+=1
    for (v,k),p in waits(c,at).items():
        if (v,k) not in old and (r,v) not in {(641,0x64),(588,0x13),(590,0x13),(628,0x13),(625,0x09)}:bad.append(('room',hex(r),'at',p,bytes(c[p:p+at[p]]).hex(' '),f'waits for a value of variable {v:02X} that nothing in the room writes'))
print('rooms asked for conditions that can never hold',asked)
# the name of Lucca's mother opens the machine (room 4): L A R A. The DS's script, which stood there until build 10, takes L A L A in Japanese; until 2026-12-29 the English name was refused
_,_,c,at=events.parse(unlz(at24(0x3cf9f0+3*event_id(4)),rom));z=[c[p:p+at[p]] for p in sorted(at)];ask=[y[0] for x,y in zip(z,z[1:]) if x[0]==0x2d]
if ask!=[0x38,0x34,0x39,0x34]:bad.append(('room 0x4','asks for the buttons',[hex(v) for v in ask],'instead of L A R A'))
print('FAIL' if bad else 'PASS','scripts read',read,'compared with the original',pairs,'bad',len(bad));[print("  ",*b) for b in bad[:60]];sys.exit(bool(bad))
