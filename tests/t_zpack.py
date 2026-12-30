"""Packer and reader of the Extras' pictures: awkward blocks, with and without a dictionary (no emulator)."""
import sys,random,shutil;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'));import zpack
random.seed(4);N=R/'toolchain'/'node'/'node.exe';N=N if sys.platform=='win32' and N.exists() else shutil.which('node');rnd=lambda n,k=256:bytes(random.randrange(k) for _ in range(n))
D=rnd(300,9)+bytes(500)+b'the end of the dictionary'
T=[b'a',b'ab',b'ab'*50,bytes(24576),rnd(300),b'abcabcabcabd'*9+bytes(range(256))*2,D,D[-40:],D[:77]+b'x'+D[100:400],rnd(5000,3),rnd(1000)*5]
for d in (b'',D):
    for a,z in zip(T,zpack.pack(T,N,None,d)):assert zpack.unpack(z,0,d)==(a,len(z)),(len(d),len(a))
print('PASS',2*len(T),'blocks')
