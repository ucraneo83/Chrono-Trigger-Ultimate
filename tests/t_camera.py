"""The picture's place in every room script of the ROM (command E7), against the original and against the room's own edges. No emulator, seconds. t_camera.py [rom]
The DS shows 12 rows and begins one row lower than the number says; the SNES shows 14. Until 2026-12-31 the DS's numbers were taken as they are: in the dome of 2300 A.D. and on Death Peak
the picture began at row -1, so that a strip of the map's other end stood above it, and 20 more places lay a row or two (once a column) beside the original's or showed a foreign row beyond the room."""
import sys,difflib;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'/'dsport')]
from roms import *;import maps;from events import parse,ds_len,JUMPS
rom=(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc')).read_bytes()
at24=lambda a:(lambda q:q-0xc00000 if q>=0xc00000 else q)(int.from_bytes(rom[a:a+3],'little'));w16=lambda a:rom[a]|rom[a+1]<<8
j=at24(0x56e5);assert rom[0x56e4]==0x22 and rom[j+12]==0xbf;N=157;EV=at24(j+13)+0xc00;MAP=EV-3*N;REC=MAP-14*N      # as in t_walk.py
bad=[];n=[0,0,0,0]
def orders(z,length=None,which=(0xe7,0x85,0x9b)):
    _,_,c,at=parse(bytes(z),*([length] if length else []));return [tuple(c[p:p+(3 if c[p]!=0xfe else at[p])]) for p in sorted(at) if c[p] in which]
def plain(k,x,y):
    """three lines of the row below the room are seen: empty, or going on like the row above?"""
    _,D,L,_=maps.decode(bytes(unlz(at24(MAP+3*k),rom)));f=lambda l,w,h,v:[l[v%h*w+(x+i)%w] for i in range(16)]
    return all(not any(f(l,w,h,y)) or f(l,w,h,y)==f(l,w,h,y-1) for (w,h),l in zip(D,L) if h==D[0][1])
def height(a):return maps.decode(bytes(unlz(at24(a),rom)))[1][0][1]
# 1: the original's rooms: no row the original does not have there, unless the DS has a place of its own; never beyond the map where the original is not
for r in ROOMS:
    try:o=orders(snes_event(r))
    except Exception:o=[]
    z=unlz(at24(0x3cf9f0+3*w16(0x360008+14*r)),rom);s=orders(z);n[0]+=len(s)
    a,b=orders(snes_event(r),which=(0xfe,)),orders(z,which=(0xfe,));n[3]+=len(b)                 # shapes of light: one dot lower on the DS
    if len(a)==len(b) and a!=b or any(sum(x!=y for x,y in zip(u,v))==8 and all(x==y or y==x+1 for x,y in zip(u,v)) for u in a for v in b if v not in a):bad.append((hex(r),'light not the original\'s',[v for v in b if v not in a][:2]))
    if r==0x1a0 and set(s)!=set(o):bad.append((hex(r),'the picture does not stand still',s))      # the lift of the Ocean Palace
    if not s:continue
    if len(o)==len(s):
        n[1]+=len(s)
        if o!=s and r!=0x14e:bad.append((hex(r),'original',o,'ours',s))                       # 14E: the DS sets the picture at another moment of the scene, one row higher
    H=height(0x361e00+3*w16(0x360004+14*r))
    for q in s:
        if (q[2]>=0x80 or q[2]+14>H) and q not in o:bad.append((hex(r),'row',q[2],'of a map with',H,'rows; the original has',o))
# 2: the DS's own rooms: every row the DS shows is there; and where those lie inside the room, ours do too
for r in range(532,669):
    if r in(588,590):continue                                                             # unused doubles, not in the ROM
    k=r-512;v=rom[REC+14*k+10:REC+14*k+14]
    try:s=orders(unlz(at24(EV+3*k),rom));d=orders(ds_event(int.from_bytes(ds_room(r)[12:14],'little')),ds_len)
    except Exception:continue
    if not s:continue
    H=height(MAP+3*k)
    if len(s)!=len(d):bad.append((r,'orders',len(s),'on the DS',len(d)));continue
    for a,b in zip(s,d):
        n[2]+=1;y=a[2]
        if b[0]==0x9b:continue                                                            # a place from memory
        t=(b[2]-256 if b[2]>=0x80 else b[2]) if b[0]==0xe7 else b[2]-8                    # the DS's first row is t+1 (its command 85 names the middle)
        if y>=0x80 or not(y<=max(t,0)+1 and y+13>=t+12):bad.append((r,'row',y,'does not hold the DS\'s rows',t+1,'to',t+12));continue
        _,top,_,low=v
        if not v[0]&128 and low-top>=13 and t+1>=top and t+12<=low and not(top<=y and(y+13<=low or plain(k,a[1],y+13))):bad.append((r,'rows',y,'to',y+13,'outside the room\'s',top,'to',low))
        if y+14>H and not v[3]>=H and not plain(k,a[1],y+13):bad.append((r,'row',y,'of a map with',H,'rows'))
for b in bad:print('FAIL',*b)
print('FAIL' if bad else 'PASS','camera orders in the original\'s rooms',n[0],'of them beside the original\'s',n[1],', in the DS\'s own rooms',n[2],', shapes of light',n[3],'bad',len(bad));sys.exit(bool(bad))
