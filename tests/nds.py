"""The DS game itself in a DeSmuME (libretro) instance: the reference for everything the SNES version takes over. One instance per process."""
import ctypes as C,sys,struct,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WIN=sys.platform=='win32'
if WIN:C.windll.kernel32.SetPriorityClass(C.c_void_p(-1),0x4000)   # below normal: workspace rule
KEY=dict(B=0,Y=1,SELECT=2,START=3,UP=4,DOWN=5,LEFT=6,RIGHT=7,A=8,X=9,L=10,R=11)
class Game(C.Structure):_fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]
class Nds:
    def __init__(s,save=None):
        s.D=D=C.CDLL(str(ROOT/'toolchain'/'desmume'/('desmume_libretro.dll' if WIN else 'desmume_libretro.so')));s.keys=0;s.pic=None;s.fmt=0;s.touch=None;s.frame=0;s.opt={}
        s.dir=str(ROOT/'work'/'nds').encode();V=C.c_void_p;U=C.c_uint
        class Var(C.Structure):_fields_=[('key',C.c_char_p),('value',C.c_char_p)]
        s.log=C.CFUNCTYPE(None,U,C.c_char_p)(lambda l,v:None)
        want={b'desmume_cpu_mode':b'jit',b'desmume_pointer_type':b'touch'}
        def env(c,p):
            c&=0xffff
            if c==27:C.cast(p,C.POINTER(V))[0]=C.cast(s.log,V);return True
            if c==38:return True
            if c==16:                                      # the core's options: its first choice, but for two
                a=C.cast(p,C.POINTER(C.c_char_p));i=0
                while a[i]:s.opt[a[i]]=want.get(a[i],a[i+1].split(b'; ')[-1].split(b'|')[0]);i+=2
                return True
            if c in(9,30,31):C.cast(p,C.POINTER(C.c_char_p))[0]=s.dir;return True
            if c==10:s.fmt=C.cast(p,C.POINTER(U))[0];return True
            if c==3:C.cast(p,C.POINTER(C.c_bool))[0]=True;return True
            if c==15:
                v=C.cast(p,C.POINTER(Var))[0];x=s.opt.get(v.key)
                if x is None:return False
                C.cast(p,C.POINTER(Var))[0].value=x;return True
            return False
        def video(p,w,h,pitch):
            if p:s.pic=(C.string_at(p,h*pitch),w,h,pitch)
        def state(port,dev,idx,i):
            if port:return 0
            if (dev&255)==1:return s.keys>>i&1
            if (dev&255)==6 and s.touch:                   # pointer: whole picture, both screens
                x,y=s.touch;return (round((x+.5)*65534/256)-32767,round((192+y+.5)*65534/384)-32767,1,1)[i] if i<4 else 0
            return 0
        s.cb=[C.CFUNCTYPE(C.c_bool,U,V)(env),C.CFUNCTYPE(None,V,U,U,C.c_size_t)(video),C.CFUNCTYPE(None,C.c_int16,C.c_int16)(lambda a,b:None),C.CFUNCTYPE(C.c_size_t,V,C.c_size_t)(lambda a,n:n),C.CFUNCTYPE(None)(lambda:None),C.CFUNCTYPE(C.c_int16,U,U,U,U)(state)]
        for n,f in zip(('environment','video_refresh','audio_sample','audio_sample_batch','input_poll','input_state'),s.cb):getattr(D,'retro_set_'+n)(f)
        rom=next((ROOT/'originals').glob('*.nds'));D.retro_init();s.rom=C.create_string_buffer(rom.read_bytes());g=Game(str(rom).encode(),C.cast(s.rom,V),len(s.rom)-1,None);D.retro_load_game.restype=C.c_bool
        assert D.retro_load_game(C.byref(g));D.retro_get_memory_data.restype=V;D.retro_get_memory_size.restype=C.c_size_t;D.retro_serialize_size.restype=C.c_size_t
        s.n=D.retro_get_memory_size(2);s.m=(C.c_ubyte*s.n).from_address(D.retro_get_memory_data(2)) if s.n else None
    def run(s,n=1,*names,touch=None):
        s.keys=sum(1<<KEY[k] for k in names);s.touch=touch
        for _ in range(n):s.D.retro_run()
        s.frame+=n;s.keys=0;s.touch=None
    def tap(s,*names,wait=20):s.run(5,*names);s.run(wait)
    def point(s,x,y,wait=20):s.run(5,touch=(x,y));s.run(wait)
    def save(s):b=C.create_string_buffer(s.D.retro_serialize_size());assert s.D.retro_serialize(b,len(b));return b.raw
    def load(s,b):q=C.create_string_buffer(b,len(b));return bool(s.D.retro_unserialize(q,len(q)))
    def rgb(s):
        b,w,h,p=s.pic;out=[]
        for y in range(h):
            r=b[y*p:y*p+w*(4 if s.fmt==1 else 2)];q=bytearray(3*w)
            if s.fmt==1:q[0::3],q[1::3],q[2::3]=r[2::4],r[1::4],r[0::4]
            else:
                for x in range(w):c=r[2*x]|r[2*x+1]<<8;q[3*x:3*x+3]=bytes([(c>>11)*255//31,(c>>5&63)*255//63,(c&31)*255//31]) if s.fmt==2 else bytes([(c>>10&31)*255//31,(c>>5&31)*255//31,(c&31)*255//31])
            out.append(bytes(q))
        return w,h,out
    def keep(s):s.__dict__.setdefault('sheet',[]).append(s.rgb())
    def contact(s,name,cols=6):
        q=s.sheet;s.sheet=[]
        if not q:return
        w,h=q[0][0],q[0][1];rows=[]
        for i in range(0,len(q),cols):
            g=q[i:i+cols]
            for y in range(h):rows.append(b'\0'+b'\x40\x40\x40'.join(p[2][y][:3*w] for p in g)+(b'\x40\x40\x40'+b'\0'*(3*w))*(cols-len(g)))
        W=w*cols+cols-1;k=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
        (ROOT/'work'/'shots'/(name+'.png')).write_bytes(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>2I5B',W,len(rows),8,2,0,0,0))+k(b'IDAT',zlib.compress(b''.join(rows),6))+k(b'IEND',b''))
