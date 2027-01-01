"""The DS's script and texts for the rooms both games have: all 26 story text tables and all room scripts, converted, in place of the original's."""
import sys,re,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from assemble import *;import snestext as st,dialog
from pack import pack
import share,camera,effects
from text import raw
NAMES=[f'cmes{i}' for i in range(6)]+[f'kmes{i}' for i in range(3)]+['mesi0']+[f'mesk{i}' for i in range(5)]+['mess0']+[f'mest{i}' for i in range(6)]+[f'msg0{i}' for i in range(1,5)]
def packed_end(a):
    """first byte after a packed block of the original (its closing byte included)"""
    end=a+2+word(a);shift=11 if SNES[end]&192 else 12;p=a+2
    while p<end:
        m=SNES[p];p+=1
        for j in range(8):p+=2 if m>>j&1 else 1
        if p==end and SNES[p]&63:
            end=a+word(p+1);p+=3;m=SNES[p];p+=1
            for j in range(8):
                if p>=end:break
                p+=2 if m>>j&1 else 1
            return p
    return p+1
class Space:
    """free stretches, none across a bank"""
    def __init__(self,rom):self.rom=rom;self.r=[]
    def free(self,ranges):
        for a,b in sorted(ranges):
            if self.r and a<=self.r[-1][1] and a>>16==self.r[-1][0]>>16:self.r[-1][1]=max(self.r[-1][1],b)
            else:self.r.append([a,b])
        for a,b in self.r:self.rom[a:b]=b'\xff'*(b-a);assert a>>16==(b-1)>>16
    def put(self,z,best=False):
        q=[s for s in self.r if s[1]-s[0]>=len(z)]
        if not q:return None
        s=min(q,key=lambda s:s[1]-s[0]);a=s[0];self.rom[a:a+len(z)]=z;s[0]+=len(z);return a
    def left(self):return sum(b-a for a,b in self.r)
def old_ranges(T):
    """where the original keeps its room scripts and story texts"""
    out=[];ids={event_id(r) for r in ROOMS}
    for i in ids:a=int.from_bytes(SNES[0x3cf9f0+3*i:0x3cf9f3+3*i],'little')&0x3fffff;out.append((a,packed_end(a)))
    ask=collections.defaultdict(set)
    for r in ROOMS:
        n,_,c,at=parse(snes_event(r));cur=None
        for q in at:
            if c[q]==0xb8:cur=int.from_bytes(c[q+1:q+4],'little')&0x3fffff
            elif c[q] in(0xbb,0xc0,0xc1,0xc2,0xc3,0xc4) and cur is not None:ask[cur].add(c[q+1])
    base={k:int.from_bytes(T.dlg[k],'little')&0x3fffff for k in range(26)};text={}
    for k,p in base.items():
        top=max(ask[p])
        for i in range(top+1):
            q=(p&0x3f0000)+word(p+2*i);z=st.read(q);text[k,i]=z
            if i in ask[p]:out.append((q,q+len(z)+1))
        out.append((p,p+2*top+2))
    return out,text
def kinds(z):
    """codes of the numbers in an original line, in order (0D: one byte, 0E: two, 0F: three)"""
    o=[];i=0
    while i<len(z):
        c=z[i]
        if c in(0x0d,0x0e,0x0f):o.append(c)
        i+=1+st.ARGS.get(c,0)
    return o
def asked():
    """{(text table, number): None or the lines of its answers} of all texts the original's scripts show. These lines stay the original's, letter by letter (user, 2026-12-31); the DS's stand only where it has something new"""
    base={SNES_TABLES[k]:k for k in SNES_TABLES};out={}
    for r in ROOMS:
        _,_,c,at=parse(snes_event(r));cur=None
        for q in sorted(at):
            if c[q]==0xb8:cur=base.get(bytes(c[q+1:q+4]))
            elif c[q] in(0xbb,0xc0,0xc1,0xc2,0xc3,0xc4) and cur is not None:
                if c[q] in(0xc0,0xc3,0xc4):out[cur,c[q+1]]=(c[q+2]>>2&3,c[q+2]&3)
                else:out.setdefault((cur,c[q+1]))
    return out
def table(k,old,T,lost,ask):
    S=[]
    for i,b in enumerate(raw(NAMES[k])[:256]):
        if (k,i) in ask and old.get((k,i)):S.append(old[k,i]+b'\0');T.choice[k,i]=ask[k,i];continue
        dialog.number[:]=kinds(old.get((k,i),b''))
        try:S.append(dialog.pack(dialog.compose(b))+b'\0' if b else b'');T.choice[k,i]=dialog.compose.choice if b else None
        except dialog.Unknown as x:lost[NAMES[k],str(x)]+=1;S.append(b'')
    while S and not S[-1]:S.pop()
    return S
SNES_TABLES={}
KEEP={0}        # room 0 starts the game up (file screen); the DS's script for it belongs to the DS's own menus and stops the SNES
def twins(r):
    """{position in the DS script: the original's bytes} for memory commands (48-4E) that both editions of room r have: the DS names memory
    by areas, and one area can stand for different addresses of the SNES"""
    import difflib
    from convert import _key
    _,_,sc,sa=parse(snes_event(r));_,_,dc,da=parse(ds_event(event_id(r)),ds_len);S=list(sa);D=list(da);out={}
    m=difflib.SequenceMatcher(None,[_key(sc[p:p+sa[p]]) for p in S],[_key(dc[p:p+da[p]]) for p in D],autojunk=False)
    for t,i,j,k,l in m.get_opcodes():
        if t!='equal':continue
        for a,b in zip(S[i:j],D[k:l]):
            x,y=sc[a:a+sa[a]],dc[b:b+da[b]]
            if 0x48<=x[0]<=0x4e and x[4:]==y[3:] and x[1]==(x[1]&0xff):out[b]=x
    return out
def wipes(r,T):
    """The sweeping wipes at the original's memories and dreams (E8 BA, FF 92-95): the DS kept the sound and lost the picture. {position: SNES bytes}"""
    try:_,_,sc,sa=parse(snes_event(r),snes_len)
    except Exception:return {}
    _,_,dc,da=parse(ds_event(event_id(r)),ds_len);S,D=sorted(sa),sorted(da);out={};move=range(0xdc,0xe2);at=lambda c,a,L,k:c[L[k]:L[k]+a[L[k]]]
    todo=[k for k,p in enumerate(S) if sc[p]==0xff and 0x92<=sc[p+1]<=0x95];sounds=[m for m,p in enumerate(D) if dc[p:p+2]==b'\xe8\xba']
    known=twins(r) if todo else {};used=set();conv=lambda p:out.get(p) or known.get(p) or T(dc[p:p+da[p]])
    for k in todo:
        g=next(g for g in range(3) if at(sc,sa,S,k-1-g)==b'\xe8\xba');x=sc[S[k+1]];fx=sc[S[k]:S[k]+2]              # up to two commands stand between the sound and the wipe
        ok=lambda m:m not in used and all(dc[D[m+1+h]]==sc[S[k-g+h]] for h in range(g)) and (dc[D[m+g+1]]==x or dc[D[m+g+1]] in move and x in move)
        m=next((m for m in sounds if ok(m)),None)
        if m is not None:used.add(m);p,n=D[m+g],m+g+1;out[p]=conv(p)+fx
        else:                                                   # the DS lost the sound as well (rooms 1B6, 1B8): both before the command that follows
            n=[m for m in range(len(D)-1) if at(dc,da,D,m)[:4]==at(sc,sa,S,k+1)[:4] and dc[D[m+1]]==sc[S[k+2]]];assert len(n)==1,(hex(r),n);n=n[0];out[D[n]]=b'\xe8\xba'+fx+conv(D[n])
        for h in range(3):                                      # the way out: the original's kind, without a fade after the wipe
            a,b=S[k+1+h],D[n+h]
            if sc[a]!=dc[b] and not(sc[a] in move and dc[b] in move):break
            if sc[a] in move and sc[a]!=dc[b]:
                q=bytearray(conv(b));i=len(q)-5;assert q[i]==dc[b],(hex(r),q.hex());q[i]=sc[a];out[b]=bytes(q);break
    return out
def install(rom,T,extra=()):
    """puts the texts and scripts in; returns what is left of the space"""
    R,old=old_ranges(T);SNES_TABLES.update({k:bytes(T.dlg[k]) for k in range(26)});ask=asked();moved={v:k for k,v in T.dlg.items() if k<26};sp=Space(rom);sp.free(R);room=sp.left();sp.r+=[list(x) for x in extra];lost=collections.Counter();tables={k:table(k,old,T,lost,ask) for k in range(26)};used=0
    for k,S in sorted(tables.items(),key=lambda x:-sum(map(len,x[1]))):
        n=2*len(S)+1+sum(map(len,S));a=sp.put(bytes(n));assert a is not None,('no room for table',k,n);p=a+2*len(S);rom[p]=0;none=p;p+=1;h=bytearray();seen={}
        for z in S:
            if not z:h+=(none&0xffff).to_bytes(2,'little');continue
            if z not in seen:seen[z]=p;rom[p:p+len(z)]=z;p+=len(z)
            h+=(seen[z]&0xffff).to_bytes(2,'little')
        rom[a:a+len(h)]=h;T.dlg[k]=(a|0xc00000 if a<0x400000 else a).to_bytes(3,'little');used+=p-a
    print('lines of the original',len(ask),'| lines of the DS',sum(1 for k in range(26) for i,z in enumerate(tables[k]) if z and (k,i) not in ask));print('story texts',used,'bytes, signs without a match',dict(lost));miss=collections.Counter();n=same=size=0;done={};renumber,T.enemy=T.enemy,None                  # the new enemies' numbers only hold in the DS's rooms
    for r in ROOMS:
        i=event_id(r)
        if i in done:continue
        T.room=r
        if r in KEEP:
            x=bytearray(snes_event(r));_,_,c,at=parse(bytes(x));m=[]
            for p in at:
                if c[p]==0xb8:x[1+p+1:1+p+4]=T.dlg[moved[bytes(c[p+1:p+4])]]          # its text table has moved
            x=bytes(x)
        else:x,m=assemble(ds_event(i),T,known={**(twins(r) or {}),**watch(i,ds_event(i)),**wipes(r,T)})
        for q in m:miss[str(q[2])]+=1
        x=share.fit(x)                                                  # the End of Time is longer than the SNES's script memory
        x=camera.snes(x,[(tuple(SNES[0x360000+14*q+10:0x360000+14*q+14]),()) for q in ROOMS if event_id(q)==i],snes_event(r),r)      # the picture's place: the SNES's, not the DS's
        x=effects.snes(x,snes_event(r),r);assert not effects.over(x),(hex(r),effects.over(x))                  # and its colours, light and pieces of the map
        z=pack(x);a=sp.put(z);assert a is not None,('no room for script',hex(i));done[i]=a;rom[0x3cf9f0+3*i:0x3cf9f3+3*i]=(a|0xc00000 if a<0x400000 else a).to_bytes(3,'little');n+=1;size+=len(z);same+=x==snes_event(r)
    T.enemy=renumber;T.room=None;assert not miss,dict(miss)
    print('room scripts',n,'packed',size,'bytes; the same as the original',same,'; commands without a rule',dict(miss),'| old space',room,'left of all',sp.left());return sp.r
if __name__=='__main__':
    T=learned();rom=bytearray(SNES)+bytes([255])*0x400000;r=install(rom,T,[(b<<16,(b+1)<<16) for b in range(0x72,0x7a)]);print("left per stretch",sorted((b-a for a,b in r),reverse=True)[:20],"of the new banks used",sum(0x10000-(b-a) for a,b in r if a>=0x720000))
