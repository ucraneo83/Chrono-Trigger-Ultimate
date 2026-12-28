"""The pictures of every enemy the DS rooms load, as the ROM holds them, against the DS's own picture files, dot for dot; and every one has its animations. No emulator.
Schala was a blue flower and the three Shades moved by whatever stood at address 0 until 2026-12-27; the load tests saw nothing wrong.  t_figures.py [rom]"""
import sys,struct;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from roms import *;import dsobj,foes,events
rom=(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc')).read_bytes();act=(R/'build'/'rooms'/'ds_actors.bin').read_bytes();assert rom.count(act)>=1,'the table of figures is not the one of this ROM'
bad=[];N=foes.numbers();M=foes.msgs('monster');A=arm9();word=lambda a:rom[a]|rom[a+1]<<8
def place(a):
    p=int.from_bytes(rom[a:a+3],'little')
    if not(p>=0xc00000 or 0x400000<=p<0x7e0000 or p&0x8000 and p<0x400000):bad.append(('pointer at',hex(a),'names',hex(p),'where no ROM is'))      # 38:26BA instead of F8:26BA: four scraps for a statue, 2026-12-27
    return p-0xc00000 if p>=0xc00000 else p
import functools
@functools.lru_cache(None)
def pictures(g):return unlz(place(0x242000+3*g),rom)
def tile(g,n):
    b=g[32*(n&0x3ff):32*(n&0x3ff)+32].ljust(32,b'\0');q=[[sum((b[(16 if p>1 else 0)+2*y+(p&1)]>>(7-x)&1)<<p for p in range(4)) for x in range(8)] for y in range(8)]
    if n&0x4000:q=[r[::-1] for r in q]
    return q[::-1] if n&0x8000 else q
def draw(a,f):
    """size class 0: four blocks of 16 x 16, 1: eight, 2: three times four; of each lot the tile numbers of the upper halves, then of the lower ones. The heroes' pictures (0-6) are not packed"""
    lots={0:(4,),1:(8,),2:(4,4,4)}[a[4]&3];k=sum(lots);z=rom[place(0x242300+3*a[1])+10*k*f:][:10*k];w=struct.unpack(f'<{4*k}H',z[:8*k]);xy=struct.unpack(f'{2*k}b',z[8*k:]);o={};B=[];at=0
    g=pictures(a[0]) if a[0]>6 else rom[place(0x242000+3*a[0]):][:0x8000]
    for m in lots:B+=[(w[at+2*b],w[at+2*b+1],w[at+2*m+2*b],w[at+2*m+2*b+1]) for b in range(m)];at+=4*m
    for b in reversed(range(k)):
        for j,n in enumerate(B[b]):
            t=tile(g,n)
            for y in range(8):
                for x in range(8):
                    if t[y][x]:o[xy[2*b]+x+8*(j&1),xy[2*b+1]+y+8*(j>>1)]=t[y][x]
    return o
def level(d):h=max((y for x,y in d),default=0);return {(x,y-h):v for (x,y),v in d.items()}       # some stand higher: only the picture counts here
KNOWN={330:'the DS drew the little crystal anew; ours is the stone of the original'}
used={}
for r in range(532,669):
    try:n,ptr,c,at=events.parse(ds_event(int.from_bytes(ds_room(r)[12:14],'little')),events.ds_len)
    except Exception:continue
    for p in at:
        if c[p]==0x83:used.setdefault(c[p+1]|c[p+2]<<8,r)
seen=0
for e in sorted(used):
    if e in foes.NO_PICTURE or e not in N and e>250 or e in range(325,330):continue                    # no picture on the SNES yet (the statues of 652, Magus's aura); the Arena's smidges have a test of their own
    a=act[10*N.get(e,e):10*N.get(e,e)+10];T,F=dsobj.tiles(f'Chara/Chara_{263+e:04d}.NCGR'),dsobj.frames(f'Chara/Chara_{263+e:04d}.NCER');worst=1
    if not word(0x242600+2*a[3]):bad.append((e,'no animations'));print('FAIL',e,M[e].strip(),'no animations',a.hex(' '));continue
    ours=[]
    for f in range(8):
        try:ours.append(level(draw(a,f)))
        except Exception:break
    for f in range(min(len(F),6)):                                                                   # the DS lists some pictures in another order or twice
        d=level({k:v&15 for k,v in dsobj.picture(T,F[f]).items()})
        if d:worst=min(worst,max(sum(m.get(k)==v for k,v in d.items())/max(len(d),len(m)) for m in ours) if ours else 0)
    seen+=1
    if worst<.97 and e in KNOWN:print('known',e,KNOWN[e])
    elif worst<.97:bad.append((e,round(worst,2)));print('FAIL',e,M[e].strip(),f'worst picture {worst:.0%} alike, room',used[e],'record',a.hex(' '))
def person(n,f):
    """picture f of person n in his colours, as the engine finds them: record at 24F023 + 5 * n, set of twelve colours at 240000 + 24 * number"""
    a=rom[0x24f023+5*n:0x24f028+5*n];c=[word(0x240000+24*a[2]+2*i) for i in range(12)];return {k:c[v-1] for k,v in level(draw(a,f)).items()} if word(0x242600+2*a[3]) else {}
def original(c,q,f=0):
    pal=dsobj.colours(f'Chara/ObjPlt_{q:04d}.NCLR');F=dsobj.frames(f'Chara/Chara_{c:04d}.NCER');return level({k:pal[v&15]&0x7fff for k,v in dsobj.picture(dsobj.tiles(f'Chara/Chara_{c:04d}.NCGR'),F[f]).items()})
from convert import SWEEP,STATUE
for name,n,f,c,q,g,most in [('statue',STATUE,h,561+h,301+h,0,3) for h in range(7)]+[('sweep',SWEEP,f,560,299,f,0) for f in range(6)]:      # the statues share twelve greys, so a dot may differ a little (of 31 steps)
    a,b=person(n,f),original(c,q,g);far=max((abs((a[k]>>s&31)-(b[k]>>s&31)) for k in b if k in a for s in (0,5,10)),default=99)
    print(' ',name,f,'dots',len(b),'the same places',a.keys()==b.keys(),'colours differ by at most',far)
    if a.keys()!=b.keys() or far>most:bad.append((name,f))
print('FAIL' if bad else 'PASS','figures',seen,'bad',bad);sys.exit(bool(bad))
