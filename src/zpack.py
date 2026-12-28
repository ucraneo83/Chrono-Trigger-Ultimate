"""Reader for zpack.cjs streams (the check of the build; the game uses zpack.asm)."""
import subprocess,os,hashlib;from pathlib import Path
def unpack(z,p=0,dictionary=b''):
    """(bytes, position after the stream)"""
    o=bytearray(dictionary);k=len(o);mask=0;cur=0;last=1
    def bit():
        nonlocal mask,cur,p
        if not mask:cur=z[p];p+=1;mask=128
        b=1 if cur&mask else 0;mask>>=1;return b
    def gamma(first=None):
        v=1
        while not(bit() if first is None else first):first=None;v=v*2+bit()
        return v
    def copy(n):
        for _ in range(n):o.append(o[-last])
    lit=True
    while True:
        if lit:
            n=gamma();o+=z[p:p+n];p+=n
            if not bit():copy(gamma());lit=not bit();                # last distance again
            else:lit=None
            if lit:continue
        # new distance
        hi=gamma()
        if hi==256:return bytes(o[k:]),p
        b=z[p];p+=1;last=(hi-1)*128+127-(b>>1)+1;copy(gamma(b&1)+1);lit=not bit()
        while not lit:
            hi=gamma()
            if hi==256:return bytes(o[k:]),p
            b=z[p];p+=1;last=(hi-1)*128+127-(b>>1)+1;copy(gamma(b&1)+1);lit=not bit()
def pack(blocks,node='node',cache=None,dictionary=b''):
    if len(blocks)>300:                                          # parts, so that a changed picture repacks only its part
        return [z for i in range(0,len(blocks),300) for z in pack(blocks[i:i+300],node,cache,dictionary)]
    src=len(dictionary).to_bytes(2,'little')+dictionary+b''.join(len(b).to_bytes(2,'little')+b for b in blocks);js=Path(__file__).with_name('zpack.cjs')
    f=cache and Path(cache)/(hashlib.sha256(js.read_bytes()+src).hexdigest()+'.zpk')
    if f and f.exists():out=f.read_bytes()
    else:
        out=subprocess.run([str(node),str(js)],input=src,stdout=subprocess.PIPE,check=True,creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0)).stdout
        if f:f.write_bytes(out)
    r=[];p=0
    while p<len(out):n=int.from_bytes(out[p:p+2],'little');r.append(out[p+2:p+2+n]);p+=2+n
    assert len(r)==len(blocks);return r
