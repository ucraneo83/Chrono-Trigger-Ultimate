"""Enemy battle scripts. Two sections (own turn, reaction), each: blocks of 4-byte conditions, FE, actions, FE; FF ends a section.
SNES: pointers at $CC8B08. DS: one file per enemy, tech and message numbers are 16 bits wide."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *
# action -> operand kinds: b byte, t tech number, m message number
ACT={0x03:'',0x04:'',0x00:'bbb',0x01:'bbb',0x02:'tbbbm',0x07:'bbb',0x09:'bm',0x0A:'bm',0x0B:'bbbm',0x0C:'bbm',0x0D:'bm',0x0F:'m',0x10:'btm',
     0x11:'bbbbbbbbm',0x12:'tbbbbbbbbbbbbbm',0x14:'bbbbbbbbm',0x15:'tbbbbbbbbbbbbbm',0x16:'btbbbbbbbbm'}
class Bad(Exception):pass
def parse(z,p=0,wide=False):
    """[(kind, bytes)] for the whole script and the position after it; kind: 'c' condition, 'a' action, 'x' separator"""
    out=[]
    for section in range(2):
        while z[p]!=0xFF:
            while z[p]!=0xFE:out.append(('c',bytes(z[p:p+4])));p+=4
            out.append(('x',b'\xfe'));p+=1
            while z[p]!=0xFE:
                if z[p] not in ACT:raise Bad(f'action {z[p]:02X} at {p:X}: {bytes(z[p-8:p]).hex(" ")} | {bytes(z[p:p+20]).hex(" ")}')
                n=1+sum(1+(wide and k!='b') for k in ACT[z[p]]);out.append(('a',bytes(z[p:p+n])));p+=n
            out.append(('x',b'\xfe'));p+=1
        out.append(('x',b'\xff'));p+=1
    return out,p
def narrow(kind,c,tech=None,message=None,enemy=None):
    """One DS command as SNES bytes. The three functions turn DS numbers into SNES ones; without them a number must fit a byte."""
    def fit(f,v,what):
        v=f(v) if f else v
        if not 0<=v<256:raise Bad(f'{what} {v}')
        return v
    if kind=='c':
        if c[0]==4:return bytes([4,0,fit(enemy,c[1]|c[2]<<8,'enemy'),c[3]])      # is enemy n in the fight
        return c
    if kind=='x':return c
    o=bytearray([c[0]]);p=1
    for k in ACT[c[0]]:
        if k=='b':o.append(c[p]);p+=1
        else:v=c[p]|c[p+1]<<8;p+=2;o.append(fit(tech,v,'tech') if k=='t' else fit(message,v,'message'))
    return bytes(o)
def ds_script(i):
    z=ds_ai(i)
    if z[:1]==b'\xfe':z=z[1:]          # enemy 264: a stray FE before the first block
    return parse(z,0,True)[0]
def snes_at(i):return 0xc0000+word(0xc8b08+2*i)
def ds_ai(i):return ds(f'PS_BIN/MonActTable/MonAct_{i:03d}.bin')
if __name__=='__main__':
    import collections
    starts=sorted({snes_at(i) for i in range(256)});ok=0;bad=[]
    for i in range(251):
        a=snes_at(i)
        try:o,e=parse(SNES,a)
        except Bad as x:bad.append((i,str(x)));continue
        if e in starts or e>=starts[-1]:ok+=1
        else:bad.append((i,f'ends {e:X}, next {min(s for s in starts if s>a):X}'))
    print('SNES battle scripts read exactly',ok,'of 251');[print('  ',b) for b in bad[:10]]
    ok=0;bad=[]
    for i in range(333):
        z=ds_ai(i);z=z[1:] if z[:1]==b'\xfe' else z
        if not z:bad.append((i,'empty'));continue
        try:o,e=parse(z,0,True)
        except (Bad,IndexError) as x:bad.append((i,str(x)));continue
        if len(z)-4<e<=len(z) and not any(z[e:]):ok+=1
        else:bad.append((i,f'ends {e} of {len(z)}: {z[e:e+10].hex(" ")}'))
    print('DS battle scripts read exactly',ok,'of 333');[print('  ',b) for b in bad[:10]]
    same=0;other=[]
    for i in range(251):
        z=b''.join(narrow(*q) for q in ds_script(i));a=snes_at(i)
        if SNES[a:a+len(z)]==z:same+=1
        else:other.append(i)
    print('converted DS scripts byte-identical to the original',same,'of 251; changed by Square',other)
