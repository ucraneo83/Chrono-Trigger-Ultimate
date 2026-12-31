"""Mesen in place of the Snes9x core, with the same calls as emu.Emu: CORE=mesen python3 tests/<test>.py (Linux or WSL).

Needs a Mesen build with a small command-line host that runs a Lua script without a window (`mesenh HOME ROM SCRIPT SECONDS`), its path in MESENH;
Mesen itself (GPL, by Sour) is not part of this project. Saved states of the two emulators cannot be exchanged."""
import ctypes as C,io,os,select,shutil,struct,subprocess,tempfile,atexit
from pathlib import Path
import emu
HOST=os.environ.get('MESENH') or str(next((p for p in(Path.home()/'ct'/'mesenh'/n for n in('mesenh-fast','mesenh')) if p.exists()),'mesenh'))     # -fast: hands out the memory itself (thread with the pipes mcmd and mout), 70 instead of 30 frames a second frame by frame
class Call:
    """a function of the libretro core that some tests use directly; restype can be set as with ctypes"""
    def __init__(s,f):s.f=f
    def __call__(s,*a):return s.f(*a)
class Core:
    def __init__(s,e):
        s.retro_get_memory_data=Call(e.memory);s.retro_get_memory_size=Call(lambda n:0x20000 if n==2 else e.sram_size());s.retro_reset=Call(e.reset);s.retro_run=Call(lambda:e.run(1))
class Emu(emu.Emu):
    def __init__(s,rom,sram=None,folder=None):
        s.fast=b'/mcmd' in Path(HOST).read_bytes();s.w=(C.c_ubyte*0x20000)();s.frame=0;s.fmt=2;s.p=None;s.m=None;s.D=Core(s);s.start(rom,sram)
    def start(s,rom,sram):
        s.box=Path(tempfile.mkdtemp(prefix='mesen_'));(s.box/'home').mkdir()
        for n in('cmd','out',*(('mcmd','mout') if s.fast else ())):os.mkfifo(s.box/n)
        env=dict(os.environ,BRIDGE=str(s.box));s.log=open(s.box/'log','wb')
        s.p=subprocess.Popen(['nice','-n','15',HOST,str(s.box/'home'),str(Path(rom).resolve()),str(emu.ROOT/'tests'/'mesen_bridge.lua'),'86400'],env=env,stdout=s.log,stderr=s.log);atexit.register(s.stop)
        s.cmd=s.open('cmd',os.O_WRONLY);s.out=s.open('out',os.O_RDONLY);s.seen=None;s.mseen=None;s._pic=None
        if s.fast:s.mcmd=s.open('mcmd',os.O_WRONLY);s.mout=s.open('mout',os.O_RDONLY)
        s.pull()
        if sram:
            m=(C.c_ubyte*s.sram_size()).from_address(s.memory(0));b=Path(sram).read_bytes();m[:len(b)]=b;s.reset()
    def open(s,name,how):
        """opens a pipe as soon as Mesen has it open too"""
        import time
        for _ in range(1200):
            if s.p.poll() is not None:break
            try:
                f=os.open(s.box/name,how|os.O_NONBLOCK);os.set_blocking(f,True);return f
            except OSError:time.sleep(.05)
        raise RuntimeError('Mesen did not start: '+(s.box/'log').read_text(errors='replace')[-600:])
    def stop(s):
        if s.p and s.p.poll() is None:
            s.p.kill();s.p.wait()
        if s.p:
            for f in(s.cmd,s.out,*((s.mcmd,s.mout) if s.fast and hasattr(s,'mout') else ())):
                try:os.close(f)
                except OSError:pass
            shutil.rmtree(s.box,ignore_errors=True);s.p=None
    def send(s,line,data=b''):
        b=line.encode()+b'\n'+data
        while b:b=b[os.write(s.cmd,b):]
    def get(s,n,f=None):
        o=bytearray();f=s.out if f is None else f
        while len(o)<n:
            if not select.select([f],[],[],5)[0]:
                if s.p.poll() is not None:raise RuntimeError('Mesen has ended: '+(s.box/'log').read_text(errors='replace')[-600:])
                continue
            b=os.read(f,min(1<<20,n-len(o)))
            if not b:raise RuntimeError('Mesen has ended: '+(s.box/'log').read_text(errors='replace')[-600:])
            o+=b
        return bytes(o)
    def blob(s):return s.get(struct.unpack('<I',s.get(4))[0])
    # ---- memory: copies on this side; what a test has changed goes over before the next frame
    def pull(s):
        if s.fast and s.seen is not None:                                            # the host hands the memory over in one piece while the script waits
            s.send('Y');s.get(1);os.write(s.mcmd,b'W');s.seen=s.get(0x20000,s.mout);C.memmove(s.w,s.seen,0x20000);s._pic=None
            if s.m is not None:os.write(s.mcmd,b'S');s.mseen=s.get(len(s.m),s.mout);C.memmove(s.m,s.mseen,len(s.m))
            return
        s.send('W');s.seen=s.get(0x20000);C.memmove(s.w,s.seen,0x20000);s._pic=None
        if s.m is not None:s.send('S');n=struct.unpack('<I',s.get(4))[0];s.mseen=s.get(n);C.memmove(s.m,s.mseen,n)
    def push(s):
        for buf,old,c in((s.w,s.seen,'w'),(s.m,s.mseen,'s')):
            if buf is None or old is None:continue
            new=bytes(buf)
            if new==old:continue
            for a in range(0,len(new),256):
                if new[a:a+256]!=old[a:a+256]:
                    d=[i for i in range(a,min(a+256,len(new))) if new[i]!=old[i]];q=d[0]
                    for x,y in zip(d,d[1:]+[1<<30]):                                  # only the bytes that changed
                        if y!=x+1:s.send(f'{c} {q} {x+1-q}',new[q:x+1]);q=y
    def sram_size(s):s.memory(0);return len(s.m)
    def memory(s,n):
        if n==2:return C.addressof(s.w)
        if s.m is None:s.send('S');k=struct.unpack('<I',s.get(4))[0];s.mseen=s.get(k);s.m=(C.c_ubyte*k).from_buffer_copy(s.mseen)
        return C.addressof(s.m)
    # ---- the calls of emu.Emu
    def run(s,n=1,*names):
        if n<1:return
        s.push();s.send(f'run {n} {sum(1<<emu.KEY[k] for k in names)}');s.pull();s.frame+=n
    def reset(s):s.push();s.send('reset');s.pull()
    def reload(s,rom,sram=None):s.stop();m=s.m;s.m=None;s.start(rom,sram)
    def save(s):s.push();s.send('save');return s.blob()
    def load(s,b):
        s.push();b=bytes(b);s.send(f'load {len(b)}',b)
        if s.get(1)!=b'1':raise RuntimeError('Mesen did not take the saved state')
        s.pull()
    @property
    def pic(s):
        """as the Snes9x core gives it: 256 x 224, 16 bits a dot (5 red, 6 green, 5 blue)"""
        if s._pic is None:
            import numpy as np;from PIL import Image
            s.send('p');im=Image.open(io.BytesIO(s.blob())).convert('RGB');a=np.asarray(im);k=a.shape[1]//256;a=a[::k,::k];h=a.shape[0]
            if h>224:a=a[(h-224)//2:][:224]                                          # Mesen shows the 239 lines a television could: 7 above, 8 below
            v=(a>>3).astype(np.uint16);s._pic=((v[...,0]<<11|v[...,1]<<6|(v[...,1]>>4)<<5|v[...,2]).astype('<u2').tobytes(),256,a.shape[0],512)
        return s._pic
    @pic.setter
    def pic(s,v):s._pic=v
