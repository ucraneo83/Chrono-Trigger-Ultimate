"""DS text files (msg/big/*.msg). Control codes come out as {xx}; ' / ' is a line break."""
import sys,struct
from functools import lru_cache
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *
from wording import wording
_f=ds('msg/big/msgcmn.fnt')
CODES={int.from_bytes(_f[12+2*i:14+2*i],'little'):chr(i) for i in range(32,127)}
# The mayor's lessons speak of the stylus, two screens and settings the SNES version does not have: the same lessons for this version.
# Written the way show() prints the DS's own texts.
LESSONS=wording('LESSONS')
def unshow(t):
    import re
    inv={v:k for k,v in CODES.items()};o=bytearray()
    for q in re.findall(r' / |\{..\}|.',t):o+=b'\x11' if q==' / ' else bytes([int(q[1:3],16)]) if len(q)==4 else bytes([inv[q]])
    return bytes(o)
@lru_cache(None)
def raw(name):
    """list of byte strings"""
    d=ds(f'msg/big/{name}.msg');n=int.from_bytes(d[9:12],'little');q=struct.unpack_from(f'<{4*n}I',d,16)
    out=[d[q[i+1]:q[i+2]] for i in range(0,4*n,4)]
    for (f,i),z in LESSONS.items():
        if f==name:out[i]=unshow(z)
    return out
def show(b):return ''.join(' / ' if c==17 else CODES.get(c,'{%02x}'%c) for c in b if c!=2)
def msgs(name):
    """the texts of a file, written out; classic things have their SNES names (classic.py)"""
    import classic;return classic.over(name,[show(b) for b in raw(name)])
