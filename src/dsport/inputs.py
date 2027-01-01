"""The inputs of the v0.36 part (src/*.py) that are cuts from the two games, made from the player's own copies instead of being kept in the repository.
The DS's four songs are made by src/music09.py with src/notes09.py.
inputs.py check: compares each with the file in src/, where one lies there; inputs.py write <folder>: writes them."""
import sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from roms import *
from chips import lz10
u=lambda v:struct.pack('<H',v)
A=arm9
# ---- records of equipment and techs. What they are: docs/GEAR.md
def gear(k):p,q=(392669+3*(k-146),395268+8*(k-146)) if k<162 else (0x5fcff+3*(k-162),0x60458+8*(k-162));return A()[p:p+3]+A()[q:q+8]
def ds3():a=A();return b''.join(a[x:y] for x,y in((395838,395893),(396664,396752),(409824,410616),(392669,392672),(395268,395276),(392084,392138)))
def ds12():return b''.join(map(gear,(144,145,186,187)))
def ds13():return b''.join(map(gear,(147,148,149,150,188,189)))+A()[392138:392142]
def ds14():return b''.join(A()[0x60028+4*n:0x6002c+4*n]+A()[0x6058e+6*n:0x60594+6*n] for n in range(42,48))
def ds17():return b''.join(A()[0x60024+4*i:0x60028+4*i]+A()[0x60690+6*(i-44):0x60696+6*(i-44)] for i in(40,41))
def ds18():return b''.join(A()[0x5feb4+4*i:0x5feb8+4*i]+A()[0x60116+6*i:0x6011c+6*i] for i in range(27,32))
def shades():return A()[409608:410664]
def dream():return A()[410664:410688]
# ---- figures of enemies: SNES slot, slot whose animations fit, number on the DS, its record, twelve colours
def ink(i):p=ds(f'Chara/ObjPlt_{i:04d}.NCLR');p=lz10(p) if p[0]==16 else p;assert p[:4]==b'RLCN' and len(p)>=72;return p[42:66]
def shadectl():return b''.join(ink(256+i) for i in range(3))
def actors20():
    sys.path.insert(0,str(ROOT/'src'));from roster20 import roles
    foe=lambda i:A()[0x58d48+12*i:0x58d54+12*i];gfx=lambda i:ds(f'Chara/Chara_{263+i:04d}.NCGR');old=lambda j:SNES[0x24f600+10*j:0x24f60a+10*j];out=bytearray()
    for n,(slot,i) in enumerate(roles):
        row=foe(i);pal,anim=struct.unpack_from('<HH',row,2);like=[j for j in range(252) if old(j)[:2]==row[:2] and gfx(j)==gfx(i)]
        if n<29:ref=next((j for j in like if old(j)[3]==anim),like[0])
        else:ref={0x72:0x74,0x73:0x74}.get(slot,slot);assert ref in like
        assert old(ref)[3]==anim;out+=struct.pack('BBH',slot,ref,i)+row+ink(pal)
    return bytes(out)
# ---- DS rooms v0.36 already used: record, length and map
def rooms32():
    return b''.join(ds_room(n)+u(len(m))+m for n in(564,570,572,536,548,553,569) for m in [ds(f'PS_BIN/MapTable/MapTable_{n:04d}.dat')])
# ---- letters of the original, as tiles of 16 colours for the pages of the Extras
def font11():
    g=SNES[0x3f8e60:0x3f9e60];m={c:i+128 for i,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!?/')};out=bytearray()
    m.update({"'":0xc7,'.':0xc8,',':0xc9,':':0x3f,'-':0xcb,'+':0xcc,'(':0xc5,')':0xc6,'=':0xca,'%':0xd0,'#':0xce,'&':0xc4,'<':0x3b,'>':0x3c,'"':0xc1})
    for k in range(128):
        i=0x40+k if k in(2,3) else m.get(chr(k),None if k<33 else 0xbf);out+=(bytes(16) if i is None else g[16*i:16*i+16])+bytes(16)
    return bytes(out)
# ---- tables of our own: numbers, no data of the games
def item18():
    """the things of the Extras in the DS's order of texts -> number in the bag here, 0 = none"""
    import re
    from text import msgs
    T=[(i,t) for i,t in enumerate(msgs('item')) if t.startswith('{3e}') and re.sub(r'\{..\}','',t).strip()];x={i:i for i,_ in T if i<=85};x.update(enumerate(bytes.fromhex('561b2a573a4a581c2b4959'),90))
    for a,z,to in((112,143,0x5b),(162,185,0x7c),(201,239,0x95),(260,278,0xbd),(303,326,0xd0)):x.update({i:to+i-a for i in range(a,z+1)})
    x.update({242:0x94,146:0x5a});m=bytearray(x.get(i,0) for i,_ in T)
    for at,v in((117,(29,30)),(148,(44,45)),(120,range(232,236)),(150,(236,237)),(194,(238,239,240,241,123,188)),(191,(242,243)),(227,range(244,249))):m[at:at+len(v)]=bytes(v)      # the DS's own things
    return bytes(m)
def hint11():return b''.join(u(0x2100 if c==' ' else 0x30a0+'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'.index(c)) for c in 'X  Extras   Y  Arena')
def songs09():return bytes((48,24,15,30,1,6,66,31,2,43,8,69,12,37,16,36,60,41,42,27,23,35,22,5,46,51,45,13,38,39,44,14,10,81,28,62,21,61,47,78,56,11,4,54,72,64,40,82,70,29,3,9,20,59,49,7,19,68,80,57,50,73,77,63,79,*range(83,87)))      # the Extras' order of songs -> the SNES's number; 83-86 are the DS's own four
def pages():return b''.join(map(u,(0x1100,0x110a,0x1114,0x1133,0x1140,0x1236,0x134d,0x13c1,0x13cf,0x1414,0x161a)))                 # first page of each section
def video():
    """the films in the .msu: where each begins, pictures, number of its .pcm"""
    out=b'';at=0
    for i,n in enumerate((2345,335,545,965,695,530,350,786,2390,470),1):out+=struct.pack('<IHH',at,n,i);at+=30208*n
    return out
def window(w,h):
    """a window in the manner of the original's, drawn by us: rows of numbers of GREY. A frame of two light lines, inside a fall from light to dark with a fine grain"""
    grain=((0,8,2,10),(12,4,14,6),(3,11,1,9),(15,7,13,5));fall=lambda y,top:top*max(0.,1-max(0,y-4)/(h-8))**.55;o=[]
    for y in range(h):
        edge=lambda top,least:max(least,min(top,round(fall(y,top)+top*.25)));r=[]
        for x in range(w):v=fall(y,11.2)-.5+(grain[y&3][x&3]/16-.47)*1.1;r.append(max(0,min(11,int(v+.5))))
        l,m=edge(9,0),edge(12,7);r[:4]=[l,m,min(13,m+1),l];r[-4:]=[l,max(2,m-1),max(1,m-2),l]
        if y==0:r=[10]+[13]*(w-3)+[12,10]
        if y==1:r=[10,12]+[15]*(w-5)+[13,12,10]
        if y==2:r[4:-4]=[9]*(w-8)
        if y==3:r[4:-4]=[13]*(w-8)
        if y==h-3:r[2:-2]=[8]*(w-4)
        if y in(h-4,h-2,h-1):r=[0]*w
        o.append(r)
    return o
GREY=((0,0,0),(7,11,15),(11,16,23),(17,23,31),(22,29,37),(28,34,42),(34,41,49),(42,49,59),(51,58,68),(62,69,80),(76,83,95),(90,99,110),(117,126,134),(154,162,167),(194,205,209),(247,247,247))
def back11():
    """background of the pages of the Extras: tiles, sixteen colours, three maps (windows for title, page and keys; keys alone; a note)"""
    T={};maps=b''
    for l in(((0,0,256,24),(0,24,256,176),(0,200,256,24)),((0,192,256,32),),((8,56,240,112),)):
        S=[[0]*256 for _ in range(256)]
        for x,y,w,h in l:
            for k,r in enumerate(window(w,h)):S[y+k][x:x+w]=r
        for c in range(1024):
            t=bytes(sum((S[c//32*8+y][c%32*8+x]>>b&1)<<7-x for x in range(8)) for p in(0,2) for y in range(8) for b in(p,p+1));maps+=u((T.setdefault(t,len(T))+7*1024) if c<896 else 0)
    assert len(T)<=255,len(T);return b''.join(T).ljust(0x1fe0,b'\0')+b''.join(u(sum(((v*31+127)//255)<<5*i for i,v in enumerate(c))) for c in GREY)+maps
MAKE={'ds3.bin':ds3,'ds12.bin':ds12,'ds13.bin':ds13,'ds14.bin':ds14,'ds17.bin':ds17,'ds18.bin':ds18,'shades.bin':shades,'dream.bin':dream,'shadectl.bin':shadectl,'actors20.bin':actors20,'rooms32.bin':rooms32,'font11.bin':font11,
      'item18.tbl':item18,'hint11.bin':hint11,'songs09.tbl':songs09,'pages.tbl':pages,'video.tbl':video,'back11.bin':back11}
def songs(folder):
    """the DS's four songs with its instruments (songs09.bin), converted by src/music09.py and dssound.py; that takes two minutes, so the result is kept in build/ as long as those programs are the same"""
    import os,hashlib,shutil
    k=hashlib.sha256(b''.join((ROOT/'src'/n).read_bytes() for n in('music09.py','dssound.py','notes09.py'))).hexdigest()[:16];kept=ROOT/'build'/f'songs09_{k}.bin'
    if kept.exists():shutil.copy2(kept,Path(folder)/'songs09.bin');return
    sys.path.insert(0,str(ROOT/'src'));from music09 import build;was=os.getcwd();os.chdir(folder)
    try:build()
    finally:os.chdir(was)
    shutil.copy2(Path(folder)/'songs09.bin',kept)
def compare(name,b):
    """with the file an earlier version kept in src/ (work/old_inputs)"""
    p=next((q for q in (ROOT/'src'/name,ROOT/'work'/'old_inputs'/name) if q.exists()),None);ok=p and p.read_bytes()==b
    print(f'{name:14}{len(b):8}  {"the same" if ok else "nothing to compare with" if not p else "OTHER: the file has %d"%p.stat().st_size}');return bool(p) and not ok
if __name__=='__main__':
    bad=0
    if sys.argv[1:2]==['write']:songs(sys.argv[2])
    for n,f in MAKE.items():
        b=f()
        if sys.argv[1:2]==['write']:(Path(sys.argv[2])/n).write_bytes(b);continue
        bad+=compare(n,b)
    if sys.argv[1:2]!=['write']:
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            songs(t)
            for q in sorted(Path(t).iterdir()):bad+=compare(q.name,q.read_bytes())
    sys.exit(bad>0)
