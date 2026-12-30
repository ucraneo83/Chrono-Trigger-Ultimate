"""Every scene of the DS rooms that leads to a fight, played to its end: t_scenes.py [room ...] [rom=file]
The scene is started at the script line behind the last question before the call that brings the fight (if that brings none, one call further in); the fight is won and
texts are closed. Then no object may be left hanging on a call, a movement or a text, unless the scene leads to another room. What hangs is reported. (Winning a fight is not enough: three scenes stood still after it.)"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
import events
rom=next((a[4:] for a in sys.argv if a.startswith('rom=')),'build/rooms.sfc');want=[int(a) for a in sys.argv[1:] if a.isdigit()]
DOOR={int(a.split(':')[0]):tuple(map(int,a.split(':')[1:])) for a in open(R/'work'/'entall.txt').read().split()}
e=Emu(R/rom,R/'work'/'seed08.srm');e.field();w=e.w;W=lambda a:w[a]|w[a+1]<<8
w[0x2830:0x2850]=bytes([8]*7+[255]*0x19)
for p in range(7):
    w[0x2603+0x50*p:0x260b+0x50*p]=(999).to_bytes(2,'little')*2+(99).to_bytes(2,'little')*2
    w[0x2612+0x50*p]=w[0x260f+0x50*p]=w[0x2632+0x50*p]=99
base=e.save();JUMP=events.JUMPS;stuck=[];none=[];total=0
fighting=lambda:0<W(0x5e30)<=999 and 0<W(0x5eb0)<=999 and any(w[0xaf0d+k]!=0xff and 0<W(0x5fb0+0x80*k)<65000 for k in range(8))
def scenes():
    """[(object, place to start, place of the fight)] of the script in memory"""
    z=bytes(w[0x12000:0x13800]);n=z[0];ptr=[z[1+2*i]|z[2+2*i]<<8 for i in range(16*n)];c=z[1:];q=32*n;at={}
    while q<len(c)-20:
        try:at[q]=events.snes_len(c,q)
        except events.Bad:break                                                   # behind the script stand leftovers
        q+=at[q]
    L=sorted(at);ix={p:i for i,p in enumerate(L)}
    first={}                                                                      # function start -> (object, function)
    for i,p in enumerate(ptr):first.setdefault(p,(i//16,i%16))
    S=sorted(s for s in first if s in at)
    def owner(p):
        q=max(s for s in S if s<=p);return first[q],q
    def segment(p,q):                                                             # start of the straight piece the command stands in
        i=ix[p]
        while i>0 and L[i-1]>=q and c[L[i-1]]!=0 and c[L[i-1]] not in JUMP:i-=1
        return L[i]
    out=[]
    for p in L:
        if c[p]!=0xd8:continue
        spot=p;done=[p]
        while len(done)<7:
            (o,f),q=owner(spot);call=[r for r in L if c[r] in(2,3,4) and c[r+1]>>1==o and c[r+2]&15==f and r not in done]
            if not call:break
            spot=call[0];done.append(spot)
        ways=[]
        for spot in reversed(done):
            (o,f),q=owner(spot);t=(o,segment(spot,q))
            if t not in ways:ways.append(t)
        (o,f),q=owner(p);b=[x for x in L if q<=x<p and c[x]==0xd9];place=(c[b[-1]+1]&127,c[b[-1]+2]&127) if b else None               # where the script lets the first hero stand
        out.append((p,ways,place))
    return n,out
HANG={2,3,4,5,6,7,0x92,0x94,0x95,0x96,0x97,0x98,0x99,0x9A,0x9C,0x9D,0x9E,0x9F,0xA0,0xA1,0xB5,0xB6,0xB7,0xC0,0xC1,0xC2,0xC3,0xC4,0xD9}      # commands that take until something is done
KNOWN={(587,2399):'the opening of the room runs at the same time here and waits for the party at its own place; in play it is long over (all six groups of the room are fought in tests/story.py reptites)'}
def known(r,p):return next((t for (a,b),t in KNOWN.items() if a==r and abs(b-p)<16),None)      # the place moves by a few bytes when a command before it changes
OFF={(532,1102):'the room removes the object that calls it (0A 22) at its start',(537,703):'its trigger has no place in the room',(572,490):'the room removes its four enemies at its start, nobody calls it',
 (603,1391):'the room removes the three objects that call it at its start',(634,1212):'its trigger removes itself at once (0A 14)',(634,1585):'the room switches its trigger off (0B 22), nothing switches it on'}      # fights the DS's own scripts have shut down
PLAYED={(603,1470),(609,473)}                                                      # begin on foot: t_walkfights.py
def patrol(q):
    """a walker on his round: behind the step the script jumps back. If somebody stands in his way he waits, as in the original"""
    c=bytes(w[0x12001+q:0x12101+q]);p=0
    while c[0]==0x96 and p<200:
        if c[p]==0x11:return True
        if c[p]==0:return False
        try:p+=events.snes_len(c,p)
        except events.Bad:return False
    return False
def idle(n,r):
    """what stands still in this room without any scene: walkers whose way is barred, scenes that wait for something else"""
    old={}
    for i in range(130):
        e.run(20)
        if e.room()!=0x1c0 or w[0x1016f]!=r-512 or w[0x12000]!=n:return set()
        for k in range(n):
            q=W(0x1180+2*k);old[k]=(q,old[k][1] if k in old and old[k][0]==q else i)
    return {k for k in range(n) if 129-old[k][1]>50 and w[0x12001+old[k][0]] in HANG}
def beside(r,callers):
    import slots;from roms import ds_event,ds_room
    L=[(l[1],l[4],l[5]) for l in slots.loads(ds_event(int.from_bytes(ds_room(r)[12:14],'little'))) if l[4] is not None and 0<l[5]<62];return [(x,y) for o,x,y in sorted(L,key=lambda l:l[0] not in callers)]
def play(o,s,n,r,still=()):
    """starts the scene; (fight seen, how it ended or None, what hangs)"""
    w[0x1180+2*o]=s&255;w[0x1181+2*o]=s>>8;fought=None;free=after=new=0;old={};seen=set()
    for i in range(700):
        if w[0x12000]!=n and fighting():                                           # the object count changes only while a fight runs; the fight's table also names enemies who wait elsewhere
            fought=i if fought is None else fought;old={};after=0
            for k in range(8):
                if w[0xaf0d+k]!=0xff and 1<W(0x5fb0+0x80*k)<65000:w[0x5fb0+0x80*k]=1;w[0x5fb1+0x80*k]=0
            for q in range(3):
                if 0<W(0x5e30+0x80*q)<700:w[0x5e30+0x80*q:0x5e32+0x80*q]=(999).to_bytes(2,'little')
                w[0x5e34+0x80*q]=99
            if i-fought<25:e.tap('A',wait=16)
            else:
                for k,t in (('DOWN',6),('A',20),('DOWN',6),('DOWN',6),('A',16),('A',60),('B',6),('B',6)):e.tap(k,wait=t)
            continue
        e.tap('A',wait=16)
        if e.room()!=0x1c0 or w[0x1016f]!=r-512:return fought,f'to room {w[0x1016f]+512 if e.room()==0x1c0 else hex(e.room())}',[]
        if w[0x12000]!=n:continue
        if W(0x1180+2*o) not in seen:seen.add(W(0x1180+2*o));new=i                                  # the scene still reaches new lines
        hang=[]
        for k in range(n):
            q=W(0x1180+2*k);op=w[0x12001+q]
            if op in HANG and k not in still and not w[0x1000+2*k]&0x80 and not patrol(q):                              # bit 7: a fallen enemy, its script stops for good
                since=old[k][1] if k in old and old[k][0]==q else i;old[k]=(q,since);hang.append((k,q,bytes(w[0x12001+q:0x12005+q]).hex(' '),i-since))
            else:old.pop(k,None)
        free=0 if hang else free+1;after+=1
        if free>14 and i-new>30 and (fought is not None or i>45):return fought,'end',[]
        if hang and max(h[3] for h in hang)>110:return fought,None,hang
        if after>130 and i-new>30 and max([h[3] for h in hang] or [0])<60:return fought,'end, others walk about',[]
    return fought,None,hang
for r in want or sorted(DOOR):
    if r<532:continue
    e.load(base);e.warp(r,*DOOR[r],170)
    if fighting() or e.room()!=0x1c0:print('skip',r,'a fight or another room at once');continue
    try:n,L=scenes()
    except Exception as x:print('skip',r,repr(x)[:80]);continue
    if not L:continue
    start=e.save()
    for p,ways,place in L:
        total+=1;here=start
        if place:
            e.load(base);e.warp(r,place[0],min(place[1]+1,62),150)
            if e.room()==0x1c0 and w[0x1016f]==r-512 and w[0x12000]==n:here=e.save()
        e.load(here);still=idle(n,r)
        for o,s in ways:
            e.load(here);fought,how,hang=play(o,s,n,r,still)
            if fought is not None:break
        if fought is None:                                                  # a fight begins only with its enemies on the screen: try beside each of them (where the script puts them), those of the caller first
            spots=[]
            for l in beside(r,[o for o,_ in ways]):
                if all(abs(l[0]-q[0])+abs(l[1]-q[1])>4 for q in spots):spots.append(l)
            for x,y in spots[:9]:
                e.load(base);e.warp(r,x,min(y+2,62),150)
                if e.room()!=0x1c0 or w[0x1016f]!=r-512 or w[0x12000]!=n:continue
                here=e.save();still=idle(n,r)                                         # who stands still at this place without the scene
                for o,s in ways:
                    e.load(here);fought,how,hang=play(o,s,n,r,still)
                    if fought is not None:break
                if fought is not None:break
        if fought is None and (r,p) in OFF:print('off  ',r,f'fight at {p}:',OFF[r,p],flush=True)
        elif fought is None and (r,p) in PLAYED:print('foot ',r,f'fight at {p}: begins on foot, t_walkfights.py',flush=True)
        elif fought is None:none.append((r,p));print('none',r,f'fight at {p}: not reached from',ways,how or hang[:4],flush=True)
        elif how is None and known(r,p):print('known',r,f'fight at {p}:',known(r,p),flush=True)
        elif how is None:stuck.append((r,p));e.keep();print('STUCK',r,f'fight at {p}, object {o} from {s}; hanging:',hang[:7],'| standing still anyway',sorted(still),flush=True)
        else:print('ok  ',r,f'fight at {p}, object {o} from {s}:',how,f'| standing still anyway {sorted(still)}' if still else '',flush=True)
print('scenes',total,'| stuck',stuck,'| fight not reached',none)
if stuck:e.contact('scenes',6)
sys.exit(bool(stuck))
