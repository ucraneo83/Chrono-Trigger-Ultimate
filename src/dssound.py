"""The DS's own instruments on the SNES's sound chip: reads banks and samples of sound_data.sdat in the player's copy, lowers their rate, shortens loops and packs them as BRR. Pure Python; used by music09.py.
Our own program; the formats: SDAT/SBNK/SWAR of Nintendo's NITRO-Composer, BRR of the S-DSP. Nothing of the game is in this file."""
import math,struct,sys
from functools import lru_cache
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'dsport'))
STEP=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,
      3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
@lru_cache(None)
def sdat():
    from roms import ds;return ds('sound/sound_data.sdat')
def u(f,p):return struct.unpack_from('<'+f,sdat(),p)
def rec(kind,n,f):l=u('I',0x18)[0];t=l+u('I',l+8+4*kind)[0];return u(f,l+u('I',t+4+4*n)[0])
def file(i):o,s=u('II',u('I',0x20)[0]+12+16*i);return sdat()[o:o+s]
@lru_cache(None)
def bank(n):
    """({instrument: [(lowest key, highest key, kind, (sample, archive, root, attack, decay, sustain, release, pan))]}, archives)"""
    fid,_,*war=rec(2,n,'6H');b=file(fid);P={};one=lambda q:struct.unpack_from('<HH6B',b,q)
    for p in range(struct.unpack_from('<I',b,0x38)[0]):
        t,off,_=struct.unpack_from('<BHB',b,0x3c+4*p)
        if 1<=t<=5:P[p]=[(0,127,t,one(off))]
        elif t==16:lo,hi=b[off],b[off+1];P[p]=[(lo+i,lo+i,b[off+2+12*i],one(off+4+12*i)) for i in range(hi-lo+1)]
        elif t==17:ks=[k for k in b[off:off+8] if k];P[p]=[(ks[i-1]+1 if i else 0,k,b[off+8+12*i],one(off+10+12*i)) for i,k in enumerate(ks)]
    return P,war
@lru_cache(None)
def sample(war,n):
    """(16-bit dots, rate, where the loop begins or None)"""
    b=file(rec(3,war,'HH')[0]);o=struct.unpack_from('<I',b,0x3c+4*n)[0];kind,loop,_,timer,ls,ln=struct.unpack_from('<BBHHHI',b,o);rate=16756991/timer;d=b[o+12:o+12+4*(ls+ln)]      # the rate itself does not fit its field where it is above 65535: the timer is what the DS plays by
    if kind==0:x=[(c-256 if c>127 else c)<<8 for c in d];k=4*ls
    elif kind==1:x=list(struct.unpack('<%dh'%(len(d)//2),d));k=2*ls
    else:
        v,i=struct.unpack_from('<hh',d);i&=127;x=[];k=8*ls-8
        for c in d[4:]:
            for q in(c&15,c>>4):
                s=STEP[i];e=(s>>3)+(s>>2 if q&1 else 0)+(s>>1 if q&2 else 0)+(s if q&4 else 0);v=max(-32767,v-e) if q&8 else min(32767,v+e);i=max(0,min(88,i+(-1,-1,-1,-1,2,4,6,8)[q&7]));x.append(v)
    return x,rate,k if loop else None
def resample(x,ratio,n):
    """n dots, each `ratio` dots of x further on; below half the new rate (a sinc of 12 dots either side, in the coarser of the two rates)"""
    w=max(1.,ratio);half=12*w;o=[];L=len(x);table=[];M=64                          # the filter at 64 places between two dots
    for m in range(M+1):
        f=m/M;t=[]
        for k in range(-int(half)-1,int(half)+2):
            d=(k-f)/w;t.append(0. if abs(k-f)>=half else ((math.sin(math.pi*d)/(math.pi*d) if d else 1.)*(.5+.5*math.cos(math.pi*(k-f)/half))/w))
        q=sum(t);table.append([v/q for v in t])
    r=int(half)+1
    for i in range(n):
        p=i*ratio;c=int(p);t=table[int((p-c)*M+.5)];s=0.;a=c-r
        if a>=0 and a+len(t)<=L:
            for v,y in zip(t,x[a:a+len(t)]):s+=v*y
        else:
            for k,v in enumerate(t):
                if 0<=a+k<L:s+=v*x[a+k]
        o.append(s)
    return o
def short_loop(x,rate,loop,cycle,most):
    """a loop of at most `most` seconds in place of a longer one: whole cycles of the tone, the place where the two ends are most alike, blended over a quarter. (dots, loop)"""
    L=len(x)-loop
    if L<=most*rate:return x,loop
    n=max(1,int(most*rate/cycle));best=None
    for c in range(max(1,n-int(n*.35)),n+1):
        l=int(round(c*cycle));b=max(l,4)
        for end in range(loop+l+l//4,len(x),max(1,(len(x)-loop-l)//12 or 1)):
            s=end-l;m=min(l//4,1200);e=sum((x[s-k]-x[end-k])**2 for k in range(0,m,3));z=sum(x[end-k]**2 for k in range(0,m,3))+1
            if best is None or e/z<best[0]-.01:best=(e/z,s,end,l)
    if best is None:return x,loop
    _,s,end,l=best;y=list(x[:end]);m=l//4
    for k in range(m):a=(k+1)/m;y[end-m+k]=y[end-m+k]*(1-a)+x[s-m+k]*a                # the end becomes what comes before the loop
    return y,s
def cycle(x,rate,root):
    """dots of one cycle of the tone near what its root says (or an octave of it)"""
    want=rate/(440*2**((root-69)/12));y=x[-min(len(x),8192):];m=sum(y)/len(y);y=[v-m for v in y];best=(0,want)
    for f in(.25,.5,1,2,4):
        t=want*f
        if t<8 or 3*t>len(y):continue
        for d in range(int(t*.94),int(t*1.06)+2):
            a=y[:len(y)-d:2];b=y[d::2];p=sum(u_*v for u_,v in zip(a,b));q=(sum(v*v for v in a)*sum(v*v for v in b))**.5+1;c=p/q-.02*abs(math.log2(f))
            if c>best[0]+.005:best=(c,d)
    return best[1]
def brr(x,loop):
    """dots (16 bits) -> BRR: for each block the range and filter with the least error; the first block and the one the loop begins with need nothing from before"""
    x=[max(-32000,min(32000,int(round(v)))) for v in x]+[0]*(-len(x)%16);n=len(x)//16;p1=p2=0;out=bytearray()
    for b in range(n):
        t=x[16*b:16*b+16];best=None;fs=(0,) if b==0 or loop is not None and b==loop//16 else (0,1,2,3)
        for f in fs:
            for sh in range(0,13):
                a,c=p1,p2;e=0;ns=[]
                for v in t:
                    h=c>>1;q=0 if f==0 else (a>>1)+((-a)>>5) if f==1 else a-h+(h>>4)+((a*-3)>>6) if f==2 else a-h+((a*-13)>>7)+((h*3)>>4)
                    k=int(((v>>1)-q)*2/(1<<sh)+(.5 if (v>>1)>=q else -.5));k=-8 if k<-8 else 7 if k>7 else k;s=((k<<sh)>>1)+q;s=32767 if s>32767 else -32768 if s<-32768 else s;s=(s*2+32768)%65536-32768
                    e+=(s-v)*(s-v);c,a=a,s;ns.append(k&15)
                    if best is not None and e>=best[0]:break
                else:best=(e,f,sh,ns,a,c)
        _,f,sh,ns,p1,p2=best;out.append(sh<<4|f<<2|(2 if loop is not None else 0)|(b==n-1));out+=bytes(ns[i]<<4|ns[i+1] for i in range(0,16,2))
    return bytes(out)
def lift(y,loop):
    """more treble, by as much as the chip's interpolation between four dots takes away (a three-dot filter); never louder than the chip can. (dots, factor)"""
    a=.25;n=len(y);z=[(1+2*a)*y[i]-a*((y[i-1] if i else 0.)+(y[i+1] if i+1<n else y[loop] if loop is not None else 0.)) for i in range(n)];m=max(map(abs,z));k=min(1.,31000/m) if m else 1.;return [v*k for v in z],k
def convert(war,n,root,rate,most_start=9.,most_loop=9.,gain=1.):
    """a DS sample as the SNES's: (BRR, loop in bytes, its own rate at the root, factor of its loudness). rate: about how many dots a second at the root"""
    x,r,loop=sample(war,n);x=[float(v)*gain for v in x]
    if loop is not None:
        c=cycle(x[loop:] if len(x)-loop>4000 else x,r,root);x,loop=short_loop(x,r,loop,c,most_loop);L=len(x)-loop
        if loop>most_start*r:                                                       # a long beginning is cut to whole cycles: blended into the loop
            k=int(most_start*r);d=loop-k;d=int(round(d/c)*c);m=min(k,int(.03*r));y=x[:loop-d]
            for i in range(m):a=(i+1)/m;y[len(y)-m+i]=y[len(y)-m+i]*(1-a)+x[loop-m+i]*a
            x=y+x[loop:];loop=len(y)
        rate=min(rate,r);m=max(1,round(L*rate/r/16));q=L/(16*m);s=max(1,math.ceil(loop/q/16))*16;pad=s*q-loop                 # the loop is whole blocks, and so is what stands before it
        z=[0.]*int(math.ceil(pad)+1)+x+x[loop:loop+64] if pad else x+x[loop:loop+64];off=(int(math.ceil(pad)+1)-pad) if pad else 0
        y,k=lift(resample(z[int(off):] if off==int(off) else [z[i]*(1-off%1)+z[i+1]*(off%1) for i in range(int(off),len(z)-1)],q,s+16*m),s);return brr(y,s),s//16*9,r/q,k
    k=int(most_start*r)
    if len(x)>k:x=x[:k];m=int(.02*r);x[-m:]=[v*(1-(i+1)/m) for i,v in enumerate(x[-m:])]
    rate=min(rate,r);q=r/rate;y,k=lift(resample(x,q,int(len(x)/q)),None);return brr(y,None),0,rate,k
def envelope(a,d,s,r):
    """the DS's attack, decay, sustain as the S-DSP's two bytes. Falling tones: the slow exponential fall (the DS falls by decibels too); held ones: down to the nearest level"""
    PER=[0,2048,1536,1280,1024,768,640,512,384,320,256,192,160,128,96,80,64,48,40,32,24,20,16,12,10,8,6,5,4,3,2,1]
    level=40*math.log10(max(1,s)/127);speed=(1e9 if d==127 else 0x3c00 if d==126 else d*2+1 if d<50 else 0x1e00/(126-d))*.15                      # decibels, decibels a second
    AR={127:15,126:15}.get(a) or max(6,min(15,15-int((127-a)/2.2)));near=lambda db:min(range(1,32),key=lambda i:abs(math.log(db/(1088/PER[i]))))
    if s>=122 or d==127 and s>=100:return bytes([0x80|7<<4|AR,0xe0])
    if level>-18.5:return bytes([0x80|min(7,max(0,round(speed/12)))<<4|AR,min(7,max(0,round(8*10**(level/20))-1))<<5])
    return bytes([0x80|7<<4|AR,0xe0|near(max(.6,min(1000,speed)))])
def tuning(rate,root):
    """(semitones between the DS's key and the engine's note, the engine's word): note 69 plays a sample 32000 dots a second, times 1 + word/65536"""
    t=69-root+12*math.log2(rate/32000);n=round(t);return n,round((2**((t-n)/12)-1)*65536)&0xffff
