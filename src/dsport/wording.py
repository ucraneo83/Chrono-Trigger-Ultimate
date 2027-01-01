"""The texts that follow the DS game's own wording: battle results and names of settings, shortened where the SNES window is smaller, and the mayor's lessons without stylus and second screen.
wording.json holds only what we changed: for each text the DS's line it comes from and a list of pieces: [from, to] letters of that line, [line, from, to] of another line of the same file, [file, line, from, to], or
letters of our own. The DS's words are read from the player's copy. LESSONS {(text file, number): text}, RESULTS and SETTINGS: lists in the order of the original's messages."""
import json,struct
from functools import lru_cache
from pathlib import Path
from roms import ds
_f=ds('msg/big/msgcmn.fnt');CODES={int.from_bytes(_f[12+2*i:14+2*i],'little'):chr(i) for i in range(32,127)};CODES[0x11]=' / '
# results with a number or a name in the middle, in the engine's own codes
PARTS={5:(b'\x11',' learned ',b'\x12\x00','!'),6:('Learned ',b'\x12\x00',' dual tech!'),7:('Learned ',b'\x12\x00',' triple tech!'),11:(b'\x12\x01',' ',b'\x0e','/',b'\x0e'),12:(b'\x12\x01',)}
@lru_cache(None)
def lines(name):
    d=ds(f'msg/big/{name}.msg');n=int.from_bytes(d[9:12],'little');q=struct.unpack_from(f'<{4*n}I',d,16);return [''.join(CODES.get(c,'{%02x}'%c) for c in d[q[i+1]:q[i+2]] if c!=2) for i in range(0,4*n,4)]
def text(file,number,pieces):
    def piece(x):
        if isinstance(x,str):return x
        f,n,a,b=(file,number,*x)[-4:] if len(x)==2 else (file,*x) if len(x)==3 else x;return lines(f)[n][a:b]
    return ''.join(map(piece,pieces))
def wording(name):
    L=json.loads(Path(__file__).with_name('wording.json').read_text(encoding='utf-8'))[name]
    if name=='LESSONS':return {(e[0],e[1]):text(*(e[2:] if len(e)==5 else e)) for e in L}
    return [PARTS[k] if e is None else text(*e) for k,e in enumerate(L)]
