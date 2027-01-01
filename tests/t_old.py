"""The scripts of the original's rooms in the finished ROM, command by command: no emulator. In builds 1 to 10 they were the DS's, converted, and what the DS does in its own memory did harm in the SNES's
(the item bag, PLAY.md 00136; the equipment on the Blackbird and at Cyrus's grave, 00148).
1. every old room runs the original's script; only the text tables have moved, and 14 rooms have a mark more (MARKS); 2. the four rooms with new people or scenes lack nothing of the original's that LESS does not name;
3. in the DS's new rooms and those four every command that writes into the game's memory writes where the original's scripts do, as many bytes, or stands in EXTRA; 4. the world maps: the original's exits are all there,
its scripts' commands have its numbers"""
import sys,io,contextlib,collections,difflib;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')]
with contextlib.redirect_stdout(io.StringIO()):
    from story import ROOMS,ADDED,parse,snes_event,event_id,unlz,SNES
    from events import snes_len,JUMPS
    import worlds
rom=Path(sys.argv[1] if len(sys.argv)>1 else R/'build'/'rooms.sfc').read_bytes();bad=0;at24=lambda d,a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(d[a:a+3],'little'))
def check(ok,t,*x):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',t,*([] if ok else x))
MARKS={0x0b:15,0x52:15,0x25:2,0x56:1,0x57:1,0x58:1,0x5f:1,0xa5:1,0xef:1,0xf0:1,0x10f:1,0x190:1,0x173:1,0x179:1}      # endings (7F0182), things taken on the Blackbird (7F010E bit 7)
mark=lambda z:z==b'\x65\x87\x82' or z[:1]==b'\x56' and z[2:]==b'\x82\x01' or z[1:]==b'\x87\x0e' and z[0] in(0x65,0x66)
def commands(ev):_,p,c,at=parse(bytes(ev),snes_len);return p,c,[bytes(c[q:q+at[q]]) for q in sorted(at)]
ours=lambda r:bytes(unlz(at24(rom,0x3cf9f0+3*event_id(r)),rom));key=lambda z:z[:1] if z[0]==0xb8 else z[:-1] if z[0] in JUMPS else z
done=set();same=0;wrong=[];got={}
for r in ROOMS:
    i=event_id(r)
    if i in done or r in ADDED:continue
    done.add(i);a,b=snes_event(r),ours(r);n=sum(map(mark,commands(b)[2]))-sum(map(mark,commands(a)[2]))
    if n:got[r]=n
    if n==0:
        q=bytearray(b);_,_,c,at=parse(a,snes_len)
        for p in at:
            if c[p]==0xb8:q[2+p:5+p]=a[2+p:5+p]
        ok=bytes(q[:len(a)])==a and not any(b[len(a):])            # byte for byte, but for where the text table lies (the packer fills up with a few noughts at the end)
    else:
        x,y=commands(a),commands(b);k=[key(z) for z in y[2] if not mark(z)];ok=[key(z) for z in x[2]]==k[:len(x[2])] and not any(map(any,k[len(x[2]):])) and a[0]==b[0]
    same+=ok
    if not ok:wrong.append(hex(r))
check(same==len(done) and not wrong,f'{same} scripts of old rooms are the original\'s, {len(got)} of them with marks',wrong[:12]);check(got==MARKS,'the marks stand where they should',got)
# 2. function by function, as the engine runs them: the End of Time stores like ones once and short ones among the pointers (share.py)
from events import target
def functions(ev):
    n=ev[0];c=ev[1:];ptr=[c[2*k]|c[2*k+1]<<8 for k in range(16*n)];o={}
    def read(p):
        L=[];q=p;far=p
        while q<len(c) and len(L)<600:
            try:l=snes_len(c,q)
            except Exception:return None
            L.append((q,l))
            if c[q] in JUMPS:far=max(far,target(c,q,l))
            if c[q] in(0,0xb2) and far<=q:break
            q+=l
        return [key(c[q:q+l]) for q,l in L if c[q]]
    return {(i,f):read(ptr[16*i+f]) for i in range(n) for f in range(16) if not f or ptr[16*i+f]!=ptr[16*i+f-1]}
LESS={0x0d:0,0x0e:3,0x1d0:12,0x1dd:2}                          # functions of the original the DS has added to: looked through one by one on 2027-01-01, nothing but additions (00E: a mark of the DS's menus nobody reads; 1DD: another song at its end)
for r in sorted(ADDED):
    a,b=functions(snes_event(r)),functions(ours(r));gone=[k for k in a if k not in b];other=[k for k,z in a.items() if k in b and b[k]!=z];print(f'   room {r:03X}: {len(a)} functions of the original, {len(other)} added to:',' '.join('%d.%d'%k for k in other))
    check(not gone and len(other)<=LESS[r],f'room {r:03X}: every function of the original is there',gone[:6],len(other))
# 3.
def memory(ev):
    for z in commands(ev)[2]:
        if 0x4a<=z[0]<=0x4e:yield (z[1]|z[2]<<8|z[3]<<16,{0x4a:1,0x4b:2,0x4c:1,0x4d:2}.get(z[0]) or int.from_bytes(z[4:6],'little')-2)
known=collections.Counter(q for r in {event_id(r):r for r in ROOMS}.values() for q in memory(snes_event(r)))
EXTRA={**{(0x7e2600+0x50*h+o,1):'rooms 645 to 647: three values of a hero grow for good (the Sanctum)' for h in range(7) for o in(0xb,0xc,0xd,0xe,0xf)},**{(a,1):'room 621 counts in its own script, as on the DS' for a in(0x7f245c,0x7f245d,0x7f2478)}}
j=at24(rom,0x56e5);E=at24(rom,j+13)+0xc00;odd=collections.defaultdict(set);n=0
for r in [*sorted(ADDED),*range(512,669)]:
    try:ev=ours(r) if r<512 else bytes(unlz(at24(rom,E+3*(r-512)),rom));L=list(memory(ev))
    except Exception as x:odd['not read',str(x)[:40]].add(r);continue
    for q in L:
        n+=1
        if q not in known and q not in EXTRA:odd[f'{q[0]:06X}',q[1]].add(r)
check(n>100 and not odd,f'{n} commands of new scenes that write into memory write where the original does, as many bytes',{k:sorted(v)[:6] for k,v in odd.items()})
# 4.
for m in range(7):
    i,k=(SNES[worlds.descriptor(m)+s] for s in(0x15,0x16));x=bytes(unlz(at24(rom,0x6ffc0+3*i),rom));y=bytes(unlz(at24(rom,0x6ffe0+3*k),rom));A,B=worlds.tables(worlds.exits_blob(m),7),worlds.tables(x,7)
    lost=[z.hex(' ') for z in A[0] if z not in B[0]];s=worlds.script_blob(m);f=worlds.flow(s,worlds.starts(m,True))[0];P=B[3];g=worlds.flow(y,[0]+[P[t]+256*P[t+1]-0x400 for t in range(0,len(P)-1,2) if P[t]+256*P[t+1]>=0x400])[0]
    name=lambda z,h:[z[p:p+h[p]] for p in sorted(h) if z[p]==0x2c and z[p+1:p+3]==b'\x08\x00'];check(not lost and A[1:3]==B[1:3] and {*name(s,f)}=={*name(y,g)},f'world map {m}: {len(A[0])} exits of the original and {len(B[0])-len(A[0])} new ones, the era\'s name in its place',lost[:3],name(y,g))
print('PASS' if not bad else 'FAIL');sys.exit(bool(bad))
