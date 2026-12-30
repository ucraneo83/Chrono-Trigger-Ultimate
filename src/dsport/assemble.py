"""DS event script -> complete SNES event script: commands converted, jumps and pointers rebuilt."""
import sys,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;from events import *;from convert import *
class Far(Exception):pass
def assemble(ev,table,extra=None,known=None):
    """extra(cmd) may supply bytes for a command the plain table does not know; it returns None to refuse.
    known: {position: SNES bytes} for commands whose original is known. Returns (script, list of commands that could not be converted)."""
    n,ptr,code,at=parse(ev,ds_len);out={};miss=[];jump={}
    order=sorted(at);nth={p:i for i,p in enumerate(order)}
    for p,l in at.items():
        c=code[p:p+l];table.ahead=[code[q:q+at[q]] for q in order[nth[p]+1:nth[p]+6]]
        try:x=known[p] if known and p in known else table(c)
        except Need as e:
            x=extra(c) if extra else None
            if x is None:miss.append((p,c,str(e)));x=b''
        out[p]=x
        if c[0] in DS_JUMPS and x:jump[p]=target(code,p,l)
    new={};q=32*n
    for p in at:new[p]=q;q+=len(out[p])
    new[len(code)]=q
    def where(t):
        """A target inside a command (the original has one) keeps its distance from the command's start."""
        if t in new:return new[t]
        b=max(p for p in new if p<t);return new[b]+(t-b)
    body=bytearray()
    for p in at:
        x=bytearray(out[p])
        if p in jump:
            j=new[p]+len(x)-1;d=(j-where(jump[p])) if x[0] in JUMP_BACK else (where(jump[p])-j)
            if not 0<=d<=255:raise Far(f'{x[0]:02X} at {p:X}: distance {d}')
            x[-1]=d
        for at_,to in {0x93:((1,6),),0x9B:((1,11),(6,12))}.get(code[p],()):       # 4C aa aa aa nn: the address is the operand of our own next command
            x[at_:at_+3]=(0x7F2001+new[p]+to).to_bytes(3,'little')
        body+=x
    return bytes([n])+struct.pack(f'<{16*n}H',*(where(q) for q in ptr))+bytes(body),miss
WATCH={283:37,608:8,613:8}      # DS-only objects that wait for the A button in a long loop: at the usual pace a short press falls between two looks
def watch(i,ev):
    """{position: bytes}: such an object of script i works at full speed once the room is loaded"""
    if i not in WATCH:return {}
    n,ptr,c,at=parse(ev,ds_len);p=next(q for q in sorted(at) if q>=ptr[16*WATCH[i]] and c[q]==0);return {p:b'\x87\x01\x00'}
def learned():
    return Tables([(a,b) for r,S,D,ops in align() for t,i,j,k,l in ops if t=='equal' for a,b in zip(S[i:j],D[k:l])])
if __name__=='__main__':
    T=learned();same=[];near=[];bad=[];seen=set()
    for r in ROOMS:
        e=event_id(r)
        if e in seen:continue
        seen.add(e);s=snes_event(r)
        try:x,miss=assemble(ds_event(e),T)
        except Far as f:bad.append((hex(r),str(f)));continue
        if miss:bad.append((hex(r),'missing',miss[0][2],len(miss)));continue
        b=check(x)
        if b and r not in QUIRKS:bad.append((hex(r),'broken',b[:1]));continue
        if x==s:same.append(r)
        else:near.append((r,len(s),len(x)))
    print(f'shared scripts {len(seen)}: whole file identical to the original {len(same)}; valid but different {len(near)}; not assembled {len(bad)}');print(bad[:12]);print('identical, longest',sorted(((len(snes_event(r)),hex(r)) for r in same),reverse=True)[:8]);print('different',[(hex(a),b,c) for a,b,c in near[:24]])
