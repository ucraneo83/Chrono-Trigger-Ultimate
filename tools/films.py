"""The ten films of the DS version as the SNES version plays them (MSU-1): "Chrono Trigger - Ultimate.msu" and ten .pcm files. Needs Python with Pillow and numpy.

1. films.py extract FOLDER            takes the films (movie/*_ds.mods) out of the DS game in originals/
2. decode them: for each NAME_ds.mods a file NAME_ds.mods.bgra (every picture 256 x 192, four bytes a dot: blue, green, red, unused) and NAME_ds.mods.raw (sound, 16 bits, two channels).
   tools/decode_films.cs does it with LibMobiclip of MobiclipDecoder (github.com/Gericom/MobiclipDecoder), which is not in this repository
3. films.py make FOLDER TARGET        writes the eleven files
   films.py check FOLDER MSUFOLDER    compares four pictures of each film and all the sound with files that are there. The sound must be the same; the pictures as near to the DS's as ours,
                                      because another version of Pillow picks some of the 255 colours differently (measured over a whole film: 1.5 of 255 at most)

A picture: the middle 144 of 192 lines, made 232 x 128 dots, 255 colours of its own: 29 x 16 tiles of 64 bytes and 256 colours, 30,208 bytes. Four of the SNES's pictures (60.0988 a second) show one of the film's.
Where the films begin and how many pictures they have is the table video.tbl of the build (src/dsport/inputs.py). The last 40 bytes of the .msu mark the file as ours ("CTM", 0 to 9): the game looks for them.
First written with Codex (v0.8 to v0.34), put into one tool on 2026-12-31."""
import struct,sys
from pathlib import Path
NAMES=['op',*('m%d'%i for i in range(1,8)),'enosp1','enosp2'];TITLE='Chrono Trigger - Ultimate';END=0x10ff0000;PICTURE=29*16*64+512
def planar(z):
    import numpy as np
    h,w=z.shape;t=z.reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,8,8);b=np.unpackbits(t[...,None],axis=3,bitorder='little');return np.packbits(b,axis=2).reshape(-1,8,4,2).transpose(0,2,1,3).tobytes()
def picture(bgra):
    """one picture of the film -> tiles and colours"""
    import numpy as np;from PIL import Image
    p=Image.frombytes('RGB',(256,192),bgra,'raw','BGRX').crop((0,23,256,167)).resize((232,128),Image.Resampling.LANCZOS).quantize(255,method=2);c=np.zeros((256,3),'uint16');a=np.asarray(p.getpalette(),'uint16').reshape(-1,3)[:255];c[1:len(a)+1]=(a*31+127)//255
    return planar(np.array(p)+1)+(c@np.array([1,32,1024],'<u2')).astype('<u2').tobytes()
def shown(b):
    """tiles and colours -> the picture, 0 to 255"""
    import numpy as np
    t=np.frombuffer(b[:-512],'u1').reshape(-1,4,8,2).transpose(0,2,1,3).reshape(-1,8,8);v=sum(np.unpackbits(t[...,None],axis=3)[:,:,p,:].astype('u2')<<p for p in range(8)).reshape(16,29,8,8).transpose(0,2,1,3).reshape(128,232)
    c=np.frombuffer(b[-512:],'<u2');return np.stack([(c[v]>>s&31)*255/31 for s in(0,5,10)],-1)
def sound(raw,pictures):
    """the film's sound, as long as its pictures: 44100 a second"""
    import numpy as np
    x=np.fromfile(raw,'<i2').reshape(-1,2);n=round(pictures*44100*4/60.0988139);yield b'MSU1'+bytes(4)
    for j in range(0,n,50000):t=np.arange(j,min(n,j+50000))*(len(x)-1)/n;q=t.astype(int);w=(t-q)[:,None];yield np.rint(x[q]*(1-w)+x[q+1]*w).astype('<i2').tobytes()
def count(f):return f.stat().st_size//196608
def extract(folder):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'/'dsport'));from roms import ds
    folder.mkdir(parents=True,exist_ok=True)
    for n in NAMES:b=ds(f'movie/{n}_ds.mods');assert b[:4]==b'MODS';(folder/f'{n}_ds.mods').write_bytes(b);print(n,len(b),'bytes,',struct.unpack_from('<I',b,8)[0],'pictures')
def make(folder,target):
    target.mkdir(parents=True,exist_ok=True)
    with (target/f'{TITLE}.msu').open('xb') as out:
        for i,n in enumerate(NAMES):
            f=folder/f'{n}_ds.mods.bgra';many=count(f);at=out.tell()
            with f.open('rb') as g:
                for _ in range(many):out.write(picture(g.read(196608)))
            with (target/f'{TITLE}-{i+1}.pcm').open('xb') as p:p.writelines(sound(folder/f'{n}_ds.mods.raw',many))
            print(n,many,'pictures from',at,flush=True)
        assert out.tell()<=END;out.write(bytes(END-out.tell()));out.write(b''.join(b'CTM'+bytes([i]) for i in range(10)))
def check(folder,there):
    bad=0;at=0
    with (there/f'{TITLE}.msu').open('rb') as m:
        for i,n in enumerate(NAMES):
            f=folder/f'{n}_ds.mods.bgra';many=count(f);wrong=[];far=0
            with f.open('rb') as g:
                for k in (0,many//3,2*many//3,many-1):
                    g.seek(k*196608);m.seek(at+k*PICTURE)
                    d=((shown(picture(g.read(196608)))-shown(m.read(PICTURE)))**2).mean()**.5;far=max(far,d);d>2.5 and wrong.append(k)
            import hashlib
            h=hashlib.sha256();[h.update(b) for b in sound(folder/f'{n}_ds.mods.raw',many)];same=h.digest()==hashlib.sha256((there/f'{TITLE}-{i+1}.pcm').read_bytes()).digest();at+=many*PICTURE;bad+=bool(wrong) or not same
            print('PASS' if same and not wrong else 'FAIL',n,many,'pictures, four of them compared',wrong or 'as near as another Pillow, %.1f of 255 apart at most'%far,'| sound','the same' if same else 'DIFFERENT',flush=True)
        m.seek(END);tail=m.read();ok=at<=END and tail==b''.join(b'CTM'+bytes([i]) for i in range(10));bad+=not ok;print('PASS' if ok else 'FAIL','the end of the file')
    return bad
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['extract'] and len(a)==2:extract(Path(a[1]))
    elif a[:1]==['make'] and len(a)==3:make(Path(a[1]),Path(a[2]))
    elif a[:1]==['check'] and len(a)==3:sys.exit(bool(check(Path(a[1]),Path(a[2]))))
    else:sys.exit(__doc__)
