"""Enemy slots for the SNES. Command 83 gives an enemy a slot, 3 to 10. On the DS that is only its number in the fight; on the
SNES it is also its place in sprite memory: slots 3-4, 5-6, 7-8, 9-10 are the halves of a strip. In the original's 646 fights a
picture of size class 1 stands in an odd slot with the next one free, and class 2 stands at 3 or 6 and takes three. Square's
new DS scripts pay no attention to that, so enemies would be drawn with each other's tiles. spread() renumbers those."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from events import parse,ds_len
PLACES={0:range(3,11),1:(3,5,7,9),2:(3,6),3:(3,)};TAKES={0:1,1:2,2:3,3:6}
def loads(ev):
    """[(position of the slot byte, object, enemy, slot, tile x, tile y or None)]"""
    n,ptr,c,at=parse(ev,ds_len);start=sorted((ptr[16*o],o) for o in range(n));out=[]
    for p in sorted(at):
        if c[p]!=0x83:continue
        o=max(q for q in start if q[0]<=p)[1];x=y=None;a=p+at[p]
        for _ in range(6):                                       # where the script puts it, just after loading it
            if a not in at or c[a]==0:break
            if c[a]==0x8b:x,y=c[a+1],c[a+2];break
            if c[a]==0x8d:x,y=c[a+2],c[a+4];break                  # 1/256 tiles
            a+=at[a]
        out.append((p+3,o,c[p+1]|c[p+2]<<8,c[p+3]&0x7f,x,y))
    return out
def apart(a,b):
    """1 or more: too far apart to be on one screen (16 x 14 tiles)"""
    return 0 if None in (a[4],b[4]) else max(abs(a[4]-b[4])/18,abs(a[5]-b[5])/16)
def spread(ev,size):
    """(script with new slots, changes, pairs that had to share although they can be on one screen)"""
    L=loads(ev);cl=[size(l[2]) for l in L];span=lambda i,s:set(range(s,s+TAKES[cl[i]]))
    run=[];last=99                                               # enemies loaded one after another with rising numbers are one fight
    for l in L:run.append(run[-1]+(l[3]<=last) if run else 0);last=l[3]
    pairs=meeting=sorted((apart(L[i],L[j]),i,j) for i in range(len(L)) for j in range(i) if L[i][1]!=L[j][1] and L[i][3]!=L[j][3] and (run[i]==run[j] or apart(L[i],L[j])<1))
    def fits(i,s):return s in PLACES[cl[i]] and max(span(i,s))<=10
    if all(fits(i,l[3]) for i,l in enumerate(L)) and all(not span(i,L[i][3])&span(j,L[j][3]) for _,i,j in pairs):return ev,[],[]
    while True:
        near={i:set() for i in range(len(L))}
        for _,i,j in pairs:near[i].add(j);near[j].add(i)
        order=sorted(near,key=lambda i:(-cl[i],-len(near[i]),i));got={};steps=[0]
        def place(k):
            if k==len(order):return True
            i=order[k];steps[0]+=1
            if steps[0]>20000:return False
            for s in sorted(PLACES[cl[i]],key=lambda s:(abs(s-L[i][3]),s)):
                if fits(i,s) and all(not span(i,s)&span(j,got[j]) for j in near[i] if j in got):
                    got[i]=s
                    if place(k+1):return True
                    del got[i]
            return False
        if place(0):break
        pairs=pairs[:-1]                                         # no room for all: the two farthest apart share
    z=bytearray(ev);ch=[]
    for i,l in enumerate(L):
        if got[i]!=l[3]:z[1+l[0]]=z[1+l[0]]&0x80|got[i];ch.append((l[1],l[2],l[3],got[i]))
    share=[(L[i][1],L[j][1],round(d,2)) for d,i,j in meeting if span(i,got[i])&span(j,got[j])]
    if share and share[0][2]<.7:return ev,[],share               # not solved (sets that depend on story flags): left as it is, to be looked at
    return bytes(z),ch,share
if __name__=='__main__':
    from roms import *
    A=arm9();size=lambda e:A[0x58D48+12*e+6]&3;t=0
    for r in range(512,669):
        ev=ds_event(int.from_bytes(ds_room(r)[12:14],'little'));z,ch,g=spread(ev,size)
        assert all(l[4] is None or l[4]<=64 and l[5]<=64 for l in loads(ev)),r
        assert len(z)==len(ev) and [l[:3] for l in loads(z)]==[l[:3] for l in loads(ev)],r
        if ch or g:t+=1;print(r,'changed',[f'obj {o}: {a}->{b}' for o,e,a,b in ch],'SHARING '+str(g) if g else '')
    print('rooms changed',t)
    from battle import ds_script
    use=__import__('collections').defaultdict(set)
    for e in range(251,333):
        try:s=ds_script(e)
        except Exception:continue
        for k,c in s:
            if k=='c' and c[0] in(1,2,3):use[f'condition {c[0]:02X} about {c[1]:02X}'].add(e)
            if k=='a' and c[0]==2:use[f'tech at {c[3]:02X}'].add(e)
    print({k:sorted(v)[:6] for k,v in sorted(use.items())})
