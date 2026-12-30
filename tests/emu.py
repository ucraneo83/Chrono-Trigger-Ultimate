"""One Snes9x (libretro) instance driven from Python. One instance per process."""
import ctypes as C,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WIN=sys.platform=='win32'
if WIN:C.windll.kernel32.SetPriorityClass(C.c_void_p(-1),0x4000)   # below normal: workspace rule
KEY=dict(B=0,Y=1,SELECT=2,START=3,UP=4,DOWN=5,LEFT=6,RIGHT=7,A=8,X=9,L=10,R=11)
class Game(C.Structure):_fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]
class Emu:
    def __init__(s,rom,sram=None,folder=None):
        s.D=D=C.CDLL(str(ROOT/'toolchain'/'snes9x'/('snes9x_libretro.dll' if WIN else 'snes9x_libretro.so')));s.keys=0;s.pic=None;s.fmt=0;s.frame=0
        s.dir=str(folder or ROOT/'work'/'emu').encode();Path(s.dir.decode()).mkdir(parents=True,exist_ok=True);V=C.c_void_p;U=C.c_uint
        def env(c,p):
            if c in(9,30,31):C.cast(p,C.POINTER(C.c_char_p))[0]=s.dir;return True
            if c==10:s.fmt=C.cast(p,C.POINTER(U))[0];return True
            if c==3:C.cast(p,C.POINTER(C.c_bool))[0]=True;return True
            return False
        def video(p,w,h,pitch):
            if p:s.pic=(C.string_at(p,h*pitch),w,h,pitch)
        s.cb=[C.CFUNCTYPE(C.c_bool,U,V)(env),C.CFUNCTYPE(None,V,U,U,C.c_size_t)(video),C.CFUNCTYPE(None,C.c_int16,C.c_int16)(lambda a,b:None),C.CFUNCTYPE(C.c_size_t,V,C.c_size_t)(lambda p,n:n),C.CFUNCTYPE(None)(lambda:None),C.CFUNCTYPE(C.c_int16,U,U,U,U)(lambda port,dev,i,k:0 if port else s.keys if k==256 else s.keys>>k&1)]
        for n,f in zip(('environment','video_refresh','audio_sample','audio_sample_batch','input_poll','input_state'),s.cb):getattr(D,'retro_set_'+n)(f)
        D.retro_init();s.rom=C.create_string_buffer(Path(rom).read_bytes());g=Game(str(rom).encode(),C.cast(s.rom,V),len(s.rom)-1,None);D.retro_load_game.restype=C.c_bool;assert D.retro_load_game(C.byref(g))
        D.retro_get_memory_data.restype=V;D.retro_get_memory_size.restype=C.c_size_t;D.retro_serialize_size.restype=C.c_size_t
        s.w=(C.c_ubyte*0x20000).from_address(D.retro_get_memory_data(2))
        if sram:
            m=(C.c_ubyte*D.retro_get_memory_size(0)).from_address(D.retro_get_memory_data(0));b=Path(sram).read_bytes();m[:len(b)]=b;D.retro_reset()
    def reload(s,rom,sram=None):
        """another ROM in the same core"""
        s.D.retro_unload_game();s.rom=C.create_string_buffer(Path(rom).read_bytes());g=Game(str(rom).encode(),C.cast(s.rom,C.c_void_p),len(s.rom)-1,None);assert s.D.retro_load_game(C.byref(g))
        s.w=(C.c_ubyte*0x20000).from_address(s.D.retro_get_memory_data(2))
        if sram:
            m=(C.c_ubyte*s.D.retro_get_memory_size(0)).from_address(s.D.retro_get_memory_data(0));b=Path(sram).read_bytes();m[:len(b)]=b;s.D.retro_reset()
    def run(s,n=1,*names):
        s.keys=sum(1<<KEY[k] for k in names)
        for _ in range(n):s.D.retro_run()
        s.frame+=n;s.keys=0
    def tap(s,*names,wait=12):s.run(4,*names);s.run(wait)
    def save(s):
        b=C.create_string_buffer(s.D.retro_serialize_size());assert s.D.retro_serialize(b,len(b));return b
    def load(s,b):assert s.D.retro_unserialize(b,len(b))
    def rgb(s):
        """(width, height, rows of RGB bytes)"""
        b,w,h,p=s.pic;out=[]
        for y in range(h):
            r=b[y*p:y*p+w*(4 if s.fmt==1 else 2)]
            if s.fmt==1:q=bytearray(3*w);q[0::3],q[1::3],q[2::3]=r[2::4],r[1::4],r[0::4]
            else:
                q=bytearray(3*w);v=memoryview(r).cast('H')
                T=s.__dict__.setdefault('lut',{})
                for x,c in enumerate(v):
                    k=T.get(c)
                    if k is None:k=T[c]=bytes([(c>>11)*255//31,(c>>5&63)*255//63,(c&31)*255//31]) if s.fmt==2 else bytes([(c>>10&31)*255//31,(c>>5&31)*255//31,(c&31)*255//31])
                    q[3*x:3*x+3]=k
            out.append(bytes(q))
        return w,h,out
    def shot(s,name,scale=2):
        import zlib,struct
        w,h,rows=s.rgb();raw=b''.join((b'\0'+b''.join(r[i:i+3]*scale for i in range(0,3*w,3)))*scale for r in rows)
        k=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
        p=ROOT/'work'/'shots'/(name+'.png');p.write_bytes(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>2I5B',w*scale,h*scale,8,2,0,0,0))+k(b'IDAT',zlib.compress(raw,6))+k(b'IEND',b''));return p
    def keep(s,label=''):
        """Remember this picture for a contact sheet."""
        s.__dict__.setdefault('sheet',[]).append(s.rgb())
    def contact(s,name,cols=4):
        import zlib,struct
        q=s.sheet;s.sheet=[];w,h=256,224;blank=b'\0'*(3*w);rows=[]
        for i in range(0,len(q),cols):
            g=q[i:i+cols]
            for y in range(h):rows.append(b'\0'+b'\x40\x40\x40'.join((p[2][y][:3*w] if y<p[1] else blank) for p in g)+(b'\x40\x40\x40'+blank)*(cols-len(g)))
        W=w*cols+cols-1;k=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
        p=ROOT/'work'/'shots'/(name+'.png');p.write_bytes(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>2I5B',W,len(rows),8,2,0,0,0))+k(b'IDAT',zlib.compress(b''.join(rows),6))+k(b'IEND',b''));return p
    def roll(s):
        """the DS version's staff roll is running (src/dsport/staff.asm: which picture, how far, bank of the lines)"""
        return 1<=s.w[0xeb]<=9 and any(s.w[0xe3:0xe6]) and s.w[0xe2]>=0x40
    def skip_roll(s,most=1200):
        """waits for the staff roll, lets it run for two seconds and ends it with START; False when none came or START did not end it"""
        for _ in range(most):
            if s.roll():break
            s.run(1)
        else:return False
        s.run(120);assert s.roll();s.run(6,'START')
        for _ in range(300):
            if not s.roll():return True
            s.run(1)
        return False
    def room(s):return s.w[0x100]|(s.w[0x101]&1)<<8
    def field(s):
        """From the title with the test save to standing in a field room (a hut in Ioka)."""
        s.run(410);s.tap('START');s.run(170);s.tap('A');s.run(185)
        for _ in range(7):
            if s.room()==0x1f3:break
            s.tap('START');s.run(95);s.tap('A');s.run(80)
        assert s.room()==0x1f3,hex(s.room());s.run(55);s.run(10,'UP');s.tap('A');s.run(180);assert s.room()<0x1f0,hex(s.room())
    def warp(s,room,x,y,wait=150):
        """Ask the engine for a room change the way a walk-on exit does."""
        if room>=512:s.w[0x1016f]=room-512;dest=0x1c0
        else:dest=room
        s.w[0x112]=dest&255;s.w[0x113]=dest>>8;s.w[0x114]=x;s.w[0x115]=y;s.w[0x116]=1;s.w[0x117]|=0x80;s.run(wait)
import os
if os.environ.get('CORE')=='mesen':from emu_mesen import Emu                     # the same tests on Mesen (tests/emu_mesen.py)
