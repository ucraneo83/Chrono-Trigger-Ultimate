"""The files of a build for the maintainer's private store: the patch (BPS against the original ROM), the films in parts of 44 MB, a list with checksums. pack_kit.py <build number>
Writes release/store (not in git). Nothing here is uploaded."""
import sys,zlib,hashlib,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'release'/'store';NAME='Chrono Trigger - Ultimate';PART=44_000_000
def num(n):
    o=bytearray()
    while True:
        x=n&127;n>>=7
        if n==0:o.append(x|128);return bytes(o)
        o.append(x);n-=1
def bps(a,b):
    """what is the same at the same place is read from the original, everything else stands in the patch"""
    o=bytearray(b'BPS1'+num(len(a))+num(len(b))+num(0));p=0;run=[];S=64
    same=lambda p:a[p:p+S]==b[p:p+S] and len(b[p:p+S])==S and p+S<=len(a)
    while p<len(b):
        q=p;k=same(p)
        while q<len(b) and same(q)==k:q+=S
        q=min(q,len(b));o+=num((q-p-1)<<2|(0 if k else 1))
        if not k:o+=b[p:q]
        p=q
    o+=zlib.crc32(a).to_bytes(4,'little')+zlib.crc32(b).to_bytes(4,'little');o+=zlib.crc32(o).to_bytes(4,'little');return bytes(o)
def apply(a,z):
    p=4;out=bytearray()
    def rd():
        nonlocal p
        d=0;s=1
        while True:
            x=z[p];p+=1;d+=(x&127)*s
            if x&128:return d
            s<<=7;d+=s
    n,m,k=rd(),rd(),rd();p+=k
    while p<len(z)-12:
        v=rd();l=(v>>2)+1
        if v&3==0:out+=a[len(out):len(out)+l]
        elif v&3==1:out+=z[p:p+l];p+=l
        else:raise ValueError('not made here')
    return bytes(out)
if __name__=='__main__':
    build=sys.argv[1];O.mkdir(parents=True,exist_ok=True);a=(R/'originals'/'Chrono Trigger (USA).sfc').read_bytes();rom=R/'release'/'kit'/f'{NAME}.sfc';b=rom.read_bytes()
    z=bps(a,b);assert apply(a,z)==b;(O/f'{NAME}.bps').write_bytes(z);L=[(f'{NAME}.bps',z)]
    m=(R/'build'/'msu'/f'{NAME}.msu').read_bytes();parts=[m[k:k+PART] for k in range(0,len(m),PART)]
    for k,q in enumerate(parts,1):(O/f'{NAME}.msu.{k:03d}').write_bytes(q);L.append((f'{NAME}.msu.{k:03d}',q))
    for k in range(1,11):q=(R/'build'/'msu'/f'{NAME}-{k}.pcm').read_bytes();(O/f'{NAME}-{k}.pcm').write_bytes(q);L.append((f'{NAME}-{k}.pcm',q))
    line=lambda n,q:f'{zlib.crc32(q):08X}  {len(q):>10}  {n}'
    t=[f'CHRONO TRIGGER - ULTIMATE (SNES), build {build}','','Private store of the maintainer. Do not share the ROM, the films or the patch in public.','',
       'Tester kit/','    '+line(f'{NAME}.sfc',b),'      the ROM, ready to play; CTU-README.txt and CTU-TESTING.md beside it','','This folder (CRC32, bytes, name)',*('    '+line(n,q) for n,q in L),'',
       f'PATCH  {NAME}.bps makes the ROM from the original "Chrono Trigger (USA)"','    '+line('original, without header',a),'    '+line('result',b),'',
       'FILMS  the .msu and the ten .pcm files belong beside the ROM, with the same names. Without them the game goes on where a film would start.',
       f'    The .msu comes in {len(parts)} parts. Join them: open the .001 with 7-Zip and extract, or on Windows:',f'    copy /b "{NAME}.msu.001"'+''.join(f' + "{NAME}.msu.{k:03d}"' for k in range(2,len(parts)+1))+f' "{NAME}.msu"','    '+line(f'{NAME}.msu, joined',m),'    SHA-256 '+hashlib.sha256(m).hexdigest(),'']
    (O/'CTU-FILES.txt').write_text('\r\n'.join(t),encoding='utf-8',newline='');print('\n'.join(t))
