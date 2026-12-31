"""The DS version's staff roll: names and roles (texts endroll1, endroll2), their order and spacing and the changes of picture from its program (overlay 6), its song.
install(path) puts it into the finished ROM. The names come from the player's own copy of the DS game at build; none stand here."""
import sys,struct,re,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;import text,inputs
from chips import overlay;from pages import TABLEEND
OV6=0x21216e0;SPEED=0xbe;DARK=4;SONG=86                    # 95/128 dot a picture: about as long as on the DS (200 seconds); our 86 is the DS's 92
EXTRA={0:6,1:9,2:5,3:2,4:2,5:0,6:0}                          # empty lines after an entry, by its kind (on the DS 60, 80, 50, 30, 30, 10, 280 dots to the next)
SIGNS={'{3b}':'\1','{19}':'\2','{7c}':'\3','{c2}{81}':'\4'}  # letters with accents, drawn below
def sequence():
    """[(line of the texts, kind)], [picture], [entry at which the next picture comes; the last time none]"""
    z=overlay(6);w=lambda a,n:struct.unpack_from(f'<{n}H',z,a-OV6);p=0x2127324-OV6;pics=list(z[p:z.index(b'\xff',p)]);at=0x212735c;L=[]
    while w(at,1)[0]!=0xffff:L.append(w(at,2));at+=4
    assert len(L)==258 and len(pics)==8 and w(0x212732e,7)==(60,80,50,30,30,10,280);return L,pics,list(w(0x212734a,8))
def wrap(t):
    """a line has 32 signs: a longer one breaks at the space nearest to its middle"""
    if len(t)<=30:return [t]
    k=min((i for i,c in enumerate(t) if c==' '),key=lambda i:abs(i-len(t)//2));return wrap(t[:k])+wrap(t[k+1:])
def lines():
    """the stream for staff.asm, and how many lines of eight dots"""
    A,B=text.raw('endroll1'),text.raw('endroll2');o=bytearray();n=0;gap=0
    def say(b):
        t=text.show(b).strip()
        for k,v in SIGNS.items():t=t.replace(k,v)
        assert all(c in SIGNS.values() or 32<=ord(c)<127 for c in t) and '{' not in t,t;return t
    def rest():
        nonlocal gap,n
        while gap:g=min(gap,63);o.append(g);gap-=g;n+=g
    L,pics,change=sequence()
    for i,(x,kind) in enumerate(L):
        if i in change:rest();o.append(0xfe)
        for t,c in ((say(A[x]),1),(say(B[x]),0)):
            for q in wrap(t) if t else []:rest();o+=bytes([0x40|c,(32-len(q))//2,len(q)])+q.encode('latin1');n+=1;gap=1      # an empty line between any two
        gap+=EXTRA[kind]
    rest();return bytes(o)+b'\xff',n
def letters():
    """the small letters of the menus, two bits a dot, 128 signs; four more with accents"""
    f=inputs.font11();G=[bytearray(f[32*k:32*k+16]) for k in range(128)];G[0]=bytearray(16);row=lambda g,y,s:g.__setitem__(slice(2*y,2*y+2),bytes([sum((c in '13')<<7-i for i,c in enumerate(s)),sum((c in '23')<<7-i for i,c in enumerate(s))]))
    for c in b'ij':row(G[c],2,'........');row(G[c],3,'..3331..')                      # a dot that stands clear of a longer stem
    row(G[ord('i')],7,'...112..')
    for n,base,up,down in ((1,'e','..33....','...33...'),(2,'e','....33..','...33...'),(3,'i','....33..','...33...'),(4,'u','....33..','...33...')):
        G[n]=bytearray(G[ord(base)]);row(G[n],0,up);row(G[n],1,down)
        if base=='i':row(G[n],2,'........')
    return b''.join(map(bytes,G))
def install(path):
    r=bytearray(path.read_bytes());z,n=lines();_,pics,_=sequence();hook=bytes(r).index(bytes.fromhex('c210e220afe27f30'));assert bytes(r).count(bytes.fromhex('c210e220afe27f30'))==1
    b=lambda L:'\n'.join(' db '+','.join(f'${v:02X}' for v in L[a:a+32]) for a in range(0,len(L),32));c=(0,0x0842,0x4631,0x7fff,0,0x0842,0x1a35,0x2b7f)
    t=['; made by staff.py','Pictures:',' dw '+','.join(f'${0x1114+p:04X}' for p in pics)+',$0000','Colours:',' dw '+','.join(f'${v:04X}' for v in c),'Letters:',b(letters()),'Lines:',b(z)]
    S=Path(__file__).parent;(S/'staff_tables.asm').write_text('\n'.join(t)+'\n',newline='\n');size=len(z)+0x800+0x400
    m=next(m for m in re.compile(rb'\xff{%d,}'%(size+32)).finditer(bytes(r),TABLEEND) if (m.start()+16)>>16==(m.start()+16+size)>>16);at=m.start()+16;far=lambda p:p|0xc00000 if p<0x400000 else p
    p=subprocess.run([str(ROOT/'toolchain'/'asar'/'asar.exe'),*(f'-D{k}=${v:X}' for k,v in dict(code=at,codeend=at+size,hook=far(hook),speed=SPEED,dark=DARK,song=SONG).items()),str(S/'staff.asm'),str(path)],capture_output=True,text=True)
    if p.returncode:raise SystemExit(p.stdout[-1500:]+p.stderr[-2500:])
    print(f'staff roll: {n} lines, about {(8*(n+58))*256/SPEED/60:.0f} seconds, {len(z)} bytes at',hex(at))
if __name__=='__main__':
    z,n=lines();print(n,'lines',len(z),'bytes, seconds',round(8*(n+58)*256/SPEED/60));L,p,c=sequence();print(p,c)
