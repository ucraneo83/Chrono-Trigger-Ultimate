"""Makes a converted event script shorter without changing what it does: functions with the same code are stored once.
The End of Time needs it: with the DS's additions it is 1A0D bytes long, the SNES keeps scripts in 1700 (7F2000-7F36FF)."""
import struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from events import parse,target,snes_len,JUMPS
LIMIT=0x1700
def blocks(ev):
    """the code cut at every function start: [(start, end, closed)]; closed = nothing runs out of it or jumps over its borders"""
    n,ptr,c,at=parse(ev);cuts=sorted(set(ptr)|{32*n,len(c)});B=[]
    j={p:target(c,p,l) for p,l in at.items() if c[p] in JUMPS};own=lambda q:max(x for x in cuts if x<=q);starts=set(ptr[::16])
    crossed={own(p) for p,t in j.items() if own(p)!=own(t)}|{own(t) for p,t in j.items() if own(p)!=own(t) and t<len(c)}
    for a,b in zip(cuts,cuts[1:]):
        l=sorted(p for p in at if a<=p<b);last=l[-1];on=a in starts and next((p for p in l if c[p]==0),last)==last      # an object's start goes on behind its first 00: here that is the next function
        B.append((a,b,c[last] in(0x00,0xb2) and a not in crossed and not on))
    return n,list(ptr),c,at,B
def mend(out,base,B,at,c,new,gone):
    """jumps from one function into another: their distance may have changed"""
    own=lambda q:max(a for a,_,_ in B if a<=q)
    for p,l in at.items():
        if c[p] not in JUMPS or own(p) in gone:continue
        t=target(c,p,l);a,b=own(p),own(t) if t<len(c) else None
        if b is None or a==b:continue
        assert b not in gone;j=new[a]+p-a+l-1;d=new[b]+t-b-j;d=-d if c[p]==0x11 else d;assert 0<=d<256,('jump too far',hex(p));out[j-base]=d
def share(ev):
    n,ptr,c,at,B=blocks(ev);first={};go={};out=bytearray();new={};before=None
    for a,b,closed in B:
        z=bytes(c[a:b]);free=closed and (before is None or before)          # the one before must not run into it
        if free and z in first and a in ptr:go[a]=first[z]
        else:
            new[a]=32*n+len(out);out+=z
            if closed:first.setdefault(z,a)
        before=closed
    new[len(c)]=32*n+len(out);mend(out,32*n,B,at,c,new,go);r=bytes([n])+struct.pack(f'<{16*n}H',*(new[go.get(p,p)] for p in ptr))+bytes(out);return r
def heads(ev):
    """moves short functions into function pointers nobody reads: an object has sixteen, most use only a few. Functions 0-2 (start,
    spoken to, touched) are the engine's; the others are read when a command 02-07 calls them."""
    n,ptr,c,at,B=blocks(ev);last=[2]*n
    for p in at:
        if c[p] in(2,3,4):o=c[p+1]//2;last[o]=max(last[o],c[p+2]&15)
        if c[p] in(5,6,7):                                               # of a party member: objects 1-7
            for o in range(1,min(n,8)):last[o]=max(last[o],c[p+2]&15)
    room=sorted(([2*(o*16+last[o]+1),32*(o+1)] for o in range(n) if last[o]<15),key=lambda r:r[1]-r[0]);out=bytearray();new={};H=bytearray(32*n);before=True;put=[]
    small=sorted(((b-a,a,b) for k,(a,b,closed) in enumerate(B) if closed and (k==0 or B[k-1][2]) and a in ptr and b-a<=26),reverse=True);away={}
    for size,a,b in small:
        r=next((r for r in room if r[1]-r[0]>=size),None)
        if r and size>1:away[a]=r[0];put.append((r[0],bytes(c[a:b])));r[0]+=size
    for a,b,_ in B:
        if a in away:new[a]=away[a]
        else:new[a]=32*n+len(out);out+=c[a:b]
    new[len(c)]=32*n+len(out)
    for k,p in enumerate(ptr):
        if k%16<=last[k//16]:H[2*k:2*k+2]=struct.pack('<H',new[p])
    for a,z in put:H[a:a+len(z)]=z
    mend(out,32*n,B,at,c,new,away)
    return bytes([n])+bytes(H)+bytes(out),last
def fit(ev):
    """(script that fits, note)"""
    if len(ev)<=LIMIT:return ev
    a=share(ev);r,last=(a,[15]*a[0]) if len(a)<=LIMIT else heads(a);assert len(r)<=LIMIT,('script too long',len(r))
    n,ptr,c,at=parse(ev);code=r[1:]                                      # every function that can run: the same bytes as before, up to its end
    def body(co,p,start):
        """all commands that can run from p on, in a fixed order, with jumps as links"""
        no={};o=[];todo=[p];before=start
        while todo:
            q=todo.pop()
            if q in no or q>=len(co):continue
            l=snes_len(co,q);no[q]=len(no);v=co[q:q+l];o.append([v,q,None])
            if co[q] in JUMPS:todo.append(target(co,q,l));o[-1][2]=target(co,q,l);o[-1][0]=v[:-1]
            if co[q]==0 and before:todo.append(q+l);before=False          # the start goes on behind its first 00
            elif co[q] not in(0,0x10,0x11,0xb2):todo.append(q+l)
        return [(v,no.get(t)) for v,q,t in o]
    for o in range(n):
        for f in range(last[o]+1):
            x,y=struct.unpack_from('<H',ev,1+32*o+2*f)[0],struct.unpack_from('<H',r,1+32*o+2*f)[0]
            u,v=body(c,x,f==0),body(code,y,f==0);k=next((k for k,(a_,b_) in enumerate(zip(u,v)) if a_!=b_),min(len(u),len(v)))
            assert u==v,('changed',o,f,hex(x),hex(y),len(u),len(v),k,[(q[0].hex(' '),q[1]) for q in u[max(0,k-2):k+3]],[(q[0].hex(' '),q[1]) for q in v[max(0,k-2):k+3]])
    return r
if __name__=='__main__':
    from roms import *
    r=(ROOT/'build'/'rooms.sfc').read_bytes();p=0x3cf9f0+3*event_id(0x1d0);a=int.from_bytes(r[p:p+3],'little');z=unlz(a-0xc00000 if a>=0xc00000 else a,r);print(hex(len(z)),'shared',hex(len(share(z))),'with heads',hex(len(fit(z))),'limit',hex(LIMIT))
