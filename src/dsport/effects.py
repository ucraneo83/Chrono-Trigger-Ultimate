"""What the DS team changed in the original's rooms only for its own screen, colours and sound chip is the original's again here: brightness and flashes (F0, F1, F3), colours (2E, 88), light (FE, FF),
pieces of the map (E4, E5), scrolling (E6, 2F), the order of the layers (8E), sounds left out (E8). The rooms themselves, their colours and their maps are the original's, so its numbers are the right ones.
It is more than looks: the DS counts more than 256 colours. Its 2E 40 80 FF (255 colours from the 128th on) wrote over the item bag on the SNES, which lies behind the colours (builds up to 9, the fall of Zeal)."""
import sys,difflib;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from events import parse,snes_len,JUMPS,JUMP_BACK,check
SCREEN={0xf0,0xf1,0xf3,0x2e,0x88,0xfe,0xff,0xe4,0xe5,0xe6,0x2f,0x8e,0xe8};WAIT=0xad
TEXT={0xb8,0xbb,0xc0,0xc1,0xc2,0xc3,0xc4}
# groups with other commands in them, taken from the original all the same: (room, place in its script)
TOO={(0x19f,0x541),       # the lightning's loop
     (0x19f,0xbee),(0x1db,0x452),(0x1db,0x46d)}
LEAVE={(0x19e,0x49a)}        # the same light, a moment earlier on the DS
SOUNDS={b'\xe8\xea':b'\xe8\x7e',         # the SNES's sound chip has nothing at these two numbers. EA is 7E for the DS's own screen (2043E68: it plays EA wherever a script asks for 7E), room 532
        b'\xec\x19\xef':b'\xec\x19\x46'} # room 623: 46 is nearest to the DS's recording (as long, the same course)
def sounds(ev):
    """a script of the DS's own rooms with sounds the SNES has"""
    _,p,c,at=parse(bytes(ev),snes_len);o=bytearray(ev);k=len(ev)-len(c)
    for x in at:
        for a,b in SOUNDS.items():
            if bytes(c[x:x+len(a)])==a:assert bytes(o[k+x:k+x+len(a)])==a;o[k+x:k+x+len(a)]=b;print('   sound',a.hex(' '),'->',b.hex(' '))
    return bytes(o)
def commands(ev):
    _,p,c,at=parse(bytes(ev),snes_len);q=sorted(at);return [bytes(c[x:x+at[x]]) for x in q],q
def norm(x):return x[:1] if x[0] in TEXT else x[:-1] if x[0] in JUMPS else x
def groups(ev,original):
    """[(first, last command of ours, the original's commands, place in the original)] that differ"""
    A,q=commands(original);B,_=commands(ev)
    return [(k,l,A[i:j],B[k:l],q[i] if i<len(q) else len(original)) for t,i,j,k,l in difflib.SequenceMatcher(None,[norm(x) for x in A],[norm(x) for x in B],autojunk=False).get_opcodes() if t!='equal']
def screen(x,y):
    """is this difference one of picture and sound only?"""
    return bool({c[0] for c in x}&SCREEN) and not {c[0] for c in x+y}-SCREEN-{WAIT}          # what the DS only added stays
def splice(ev,edits):
    """the script with commands first..last-1 replaced; pointers and jumps follow"""
    n,ptr,c,at=parse(bytes(ev),snes_len);q=sorted(at);first={a:(b,new) for a,b,new in edits};place={};out=[];pos=32*n;i=0
    while i<len(q):
        if i in first:
            b,new=first[i];assert b>=i
            for k in range(i,b):place[q[k]]=pos
            for z in new:out.append((z,None,pos));pos+=len(z)
            if b>i:i=b;continue
        p=q[i];place.setdefault(p,pos if i not in first else pos-sum(map(len,first[i][1])));out.append((bytes(c[p:p+at[p]]),p,pos));pos+=at[p];i+=1
    if len(q) in first:
        for z in first[len(q)][1]:out.append((z,None,pos));pos+=len(z)
    place[len(c)]=pos;code=bytearray()
    def to(v):                                                  # a few pointers and one jump of the original land inside a command
        if v not in place:u=max((k for k in q if k<v),default=None);return v if u is None else place[u]+v-u
        return place[v]
    for z,p,a in out:
        z=bytearray(z)
        if p is not None and z[0] in JUMPS:
            e=p+len(z)-1;back=z[0] in JUMP_BACK;t=e-c[e] if back else e+c[e];w=a+len(z)-1;d=(w-to(t)) if back else to(t)-w;assert 0<=d<256,('jump too far',hex(p),d);z[-1]=d
        code+=z
    return bytes([n])+b''.join(to(v).to_bytes(2,'little') for v in ptr)+bytes(code)
def snes(ev,original,room,log=None):
    edits=[]
    for a,b,x,y,at in groups(ev,original):
        if screen(x,y) and (room,at) not in LEAVE or (room,at) in TOO:
            edits.append((a,b,x))
            if log is not None:log.append((room,at,[z.hex(' ') for z in x],[z.hex(' ') for z in y]))
    out=splice(ev,edits) if edits else bytes(ev);bad=check(out,snes_len);was=check(bytes(ev),snes_len);assert len(bad)<=len(was),(hex(room),bad[:3]);return out
def over(ev):
    """colour commands that run past the 256th colour"""
    return [z.hex(' ') for z in commands(ev)[0] if z[0]==0x2e and z[1]>>4 in(4,5) and z[2]+z[3]>0x100]
