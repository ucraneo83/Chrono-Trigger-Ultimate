"""Read the two game files. Nothing here writes to them."""
import struct,sys
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if sys.platform=='win32':                 # workspace rule: every tool here runs below normal; asar inherits it
    import ctypes;ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
SNES=(ROOT/'originals'/'Chrono Trigger (USA).sfc').read_bytes()
NDS=(ROOT/'originals'/'Chrono Trigger (USA) (En,Fr).nds').read_bytes()
def _files():
    fnt,_,fat,_=struct.unpack_from('<4I',NDS,64);out={}
    def walk(i,path):
        p,n,_=struct.unpack_from('<IHH',NDS,fnt+8*i);p+=fnt
        while NDS[p]:
            l=NDS[p];p+=1;name=path+NDS[p:p+(l&127)].decode('latin1');p+=l&127
            if l&128: walk(int.from_bytes(NDS[p:p+2],'little')&4095,name+'/');p+=2
            else: out[name]=struct.unpack_from('<II',NDS,fat+8*n);n+=1
    walk(0,'');return out
FILES=_files()
def ds(name): a,b=FILES[name];return NDS[a:b]
def word(p,rom=SNES): return int.from_bytes(rom[p:p+2],'little')
def unlz(a,rom=SNES):
    """The SNES game's own packer for events and maps."""
    end=a+2+word(a,rom);shift=11 if rom[end]&192 else 12;p=a+2;out=bytearray()
    def group(limit):
        nonlocal p
        m=rom[p];p+=1
        for j in range(8):
            if p>=limit:break
            if m>>j&1:
                z=word(p,rom);p+=2;off=z&((1<<shift)-1)
                for _ in range((z>>shift)+3):out.append(out[-off])
            else:out.append(rom[p]);p+=1
    while p<end:
        m=rom[p];p+=1
        for j in range(8):
            if m>>j&1:
                z=word(p,rom);p+=2;off=z&((1<<shift)-1)
                for _ in range((z>>shift)+3):out.append(out[-off])
            else:out.append(rom[p]);p+=1
        if p==end and rom[p]&63: end=a+word(p+1,rom);p+=3;group(end)
    return bytes(out)
# Room numbers nobody leads to in either game (exits, scripts, world maps; tests/t_doors.py): 1C0 carries our DS rooms, the rest stand for those the maps lead to.
# Until 2026-12-29 all of 1C0-1CF counted as empty: the way into the Black Omen (1C1) led to the Vortex, and eight real rooms kept the original's scripts.
SPARE=(0x1c0,0x1c4,0x1c5,0x1c6,0x1c7,0x1cd,0x1ce,0x1cf)
ROOMS=[i for i in range(0x1f0) if i not in SPARE]
def event_id(room): return word(0x360008+14*room)
@lru_cache(None)
def snes_event(room):
    p=0x3cf9f0+3*event_id(room);return unlz(int.from_bytes(SNES[p:p+3],'little')&0x3fffff)
@lru_cache(None)
def ds_event(n): return ds(f'PS_BIN/Atel/Atel_{n:04d}.dat')
def _blz(z):
    u=lambda i:struct.unpack_from('<I',z,i)[0]
    n=u(len(z)-8);end=len(z)-(n&0xffffff);p=len(z)-(n>>24);o=bytearray()
    while p>end:
        p-=1;flag=z[p]
        for j in range(7,-1,-1):
            if p<=end:break
            if flag>>j&1:
                p-=2;k=int.from_bytes(z[p:p+2],'little')
                for _ in range(3+(k>>12)):o.append(o[-3-(k&4095)])
            else:p-=1;o.append(z[p])
    return z[:end]+o[::-1]
@lru_cache(None)
def arm9():
    p,_,_,n=struct.unpack_from('<4I',NDS,32);return _blz(NDS[p:p+n])
def ds_room(i): return arm9()[0x59e04+20*i:0x59e18+20*i]
