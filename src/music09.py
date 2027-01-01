"""The DS's four new songs (its numbers 92 to 95, ours 86 and 83 to 85) for the SNES's sound engine, with the DS's own instruments (dssound.py). Everything is read from the player's copy of the DS game.
Until 2026-12-31 they were played with instruments of the SNES game; the user found them too different."""
from pathlib import Path
import pickle,struct
import dssound
def u(n):return struct.pack('<H',n)
def ptr(n):return n.to_bytes(3,'little')
ROOM=39000                                                                      # bytes for a song's samples: from 4901 in the chip's memory to the echo (one step of 2048 below F100)
# Bytes for a song: from 2000. Behind 2F00 lie the sound effects; a song that is longer takes their place, and the engine (C7053C) loads them again with the next song, as for the original's credits (song 3F, 4820 bytes). No sound
# effect may be played meanwhile: the Extras and the staff roll have none.
NOTES=7400
QUALITY=[(r,s,l) for r,s,l in ((18000,9,9),(16000,9,.5),(16000,.6,.4),(14000,.6,.35),(14000,.45,.25),(12600,.45,.22),(12600,.35,.18),(11200,.35,.18),(11200,.28,.14),(10000,.28,.14),(9000,.25,.12),(8000,.25,.12),(7000,.22,.1))]
LENGTHS=[192,96,64,72,48,32,36,24,16,12,8,6,4,3]
def play(n,dt):
    """a note (0-11), or a rest (13), for dt ticks: the engine's lengths, tied with 12"""
    a=[]
    while dt:
        d=max(i for i in LENGTHS if i<=dt and dt-i not in(1,2,5));a.append(n*14+LENGTHS.index(d));dt-=d
        if n!=13:n=12
    return a
def grid(L):
    """the coarsest grid (ticks) the notes of a track lie on: triplets and straight notes have their own"""
    best=None
    for s in(24,16,12,8,6,4,3):
        e=sum(min(abs(x[0]-round(x[0]/s)*s),s)**.5 for x in L)/len(L)+.012*(24/s)**.5
        if best is None or e<best[0]:best=(e,s)
    return best[1]
def parts(j):
    """({(track, line): [(tick, key, length, loudness, (sample, archive, root, attack, decay, sustain, release, pan))]}, {track: grid}, tempos, end). A track that plays chords becomes several lines; the eight lines
    with the most energy are kept, the SNES has eight voices. A note's instrument is the one its key has in the bank"""
    from notes09 import music
    _,_,b,vol=dssound.rec(0,j,'HHHB');P,war=dssound.bank(b);tempos,tr=music(j,full=True);half=2 if j==93 else 1;out={};steps={};force={};loud={}
    for t,(n,notes) in enumerate(tr):
        L=[]
        for at,key,d,prog,V,pan in notes:
            r=next((r for r in P.get(prog,()) if r[0]<=key<=r[1] and r[2]==1),None);v=max(y for _,y in V)
            if r and v>=6:L.append((at/half,key,d/half,v,(r[3][0],war[r[3][1]],*r[3][2:7],max(0,min(127,pan+r[3][7]-64))),[(x/half,y) for x,y in V]))
        if not L:continue
        steps[t]=s=grid(L);at={}
        for x in L:at.setdefault(round(x[0]/s)*s,[]).append(x)
        drum=len({x[4][:2] for x in L})>2 and max(x[1] for x in L)-min(x[1] for x in L)<13
        for k,c in sorted(at.items()):
            c.sort(key=lambda x:(-x[3]*(1 if not drum else 1),-x[1]) if drum else -x[1]);seen=set();i=0
            for x in c:
                if x[1] in seen:continue
                seen.add(x[1]);out.setdefault((t,i),[]).append((k,*x[1:]));i+=1
    for k,L in out.items():
        e=0
        for at,key,d,v,o,_ in L:
            if o[:2] not in loud:x=dssound.sample(o[1],o[0])[0][:30000:5];loud[o[:2]]=(sum(a*a for a in x)/len(x))**.5
            e+=(loud[o[:2]]*(v/127)**2)**2*min(d,72)
        force[k]=e
    keep=sorted(force,key=lambda k:-force[k])[:8];print('   lines',len(out),'kept',keep,'with %.1f %% of the energy'%(100*sum(force[k] for k in keep)/sum(force.values())),'grids',{t:steps[t] for t in sorted({k[0] for k in keep})})
    return {k:out[k] for k in keep},steps,{t/half:v/half for t,v in tempos.items()},max(x[0] for x in tr)/half
def instruments(j,tracks,least=0):
    """(samples that fit, {sample: its number among them}): each sample once, with the envelope of its most important part; a sample hardly heard gives way to its neighbour"""
    use={}
    for L in tracks.values():
        for at,key,d,v,o,_ in L:e=(v/127)**4*min(d,96);q=use.setdefault(o[:2],{});q[o]=q.get(o,0)+e
    for start in range(least,len(QUALITY)):
        rate,a,l=QUALITY[start];S=[];ix={}
        for s,(k,q) in enumerate(sorted(use.items(),key=lambda x:-sum(x[1].values()))):
            o=max(q,key=q.get);x,r,loop=dssound.sample(k[1],k[0]);top=max(map(abs,x));z,lb,own,f=dssound.convert(k[1],k[0],o[2],rate*(.62 if o[2]<56 and loop is not None else 1),a,l,30000/top);t,w=dssound.tuning(own,o[2])
            ix[k]=len(S);S.append(dict(brr=z,loop=lb,tune=w,shift=t,env=dssound.envelope(*o[3:7]),peak=top/30000/f,sample=k,rate=own))
        size=sum(len(s['brr']) for s in S)
        if size<=ROOM:return S,ix,(rate,a,l,size),start
    raise AssertionError(('samples do not fit',j,size))
def voice(L,S,ix,end,step,first,scale,swell,tempos={}):
    """one track as the engine's bytes: bars of 192 ticks that begin with all they need, so that bars that come again are played by the engine's repeat"""
    ev={}
    for at,key,d,v,o,V in L:
        t=round(at/step)*step
        if t<end and (t not in ev or ev[t][2]<v):ev[t]=(key,max(step,round(d/step)*step),v,o,V)
    T=sorted(ev);seq=[];clock=0
    for t,n in zip(T,T[1:]+[end]):
        if t>clock:seq.append((clock,t-clock,None))
        key,d,v,o,V=ev[t];d=min(d,n-t);d=n-t if n-t-d<=step and n-t<=4*step else d;clock=t+d;cut=[(t,V[0][1])]
        for a,y in V[1:]:                                                       # louder or softer while it sounds: on the engine's finest grid that is worth it
            a=round(a/12)*12
            if a<=cut[-1][0]:cut[-1]=(cut[-1][0],y)
            elif a<clock and max(y,cut[-1][1])>min(y,cut[-1][1])*max(1.1,swell**.5):cut.append((a,y))
        for m,((a,y),b) in enumerate(zip(cut,[c[0] for c in cut[1:]]+[clock])):seq.append((a,b-a,(key,y,o,m>0)))
    if clock<end:seq.append((clock,end-clock,None))
    bars=[[] for _ in range(-(-end//192))]
    for t,d,x in seq:                                                           # what each bar holds: (ticks, note or None, goes on from before)
        going=bool(x and x[3])
        while d:b=t//192;q=min(d,192*(b+1)-t);bars[b].append((q,x and (x[0],x[1],x[2][:2],x[2][7]),going));t+=q;d-=q;going=x is not None
    for t,v in tempos.items():bars[round(t)//192].insert(0,(0,round(v),None))      # a new tempo, with the bar it falls in
    def write(bar,st):
        """a bar's bytes; st: what the voice has been told so far, changed here"""
        o=[]
        for q,x,going in bar:
            if not q:o+=[0xf0,x];continue
            if x is None:o+=play(13,q);continue
            key,v,k,pan=x;s=S[ix[k]];g=min(127,max(1,round(scale*s['peak']*(v/127)**2)))
            if going:
                if 'g' not in st or max(g,st['g'])>=min(g,st['g'])*swell:o+=[0xc4,g];st['g']=g
                o+=play(12,q);continue
            a,c=divmod(key+s['shift'],12);assert 0<=a<=8,(key,s['shift'])
            if st.get('i')!=ix[k]:o+=[0xdc,0x20+ix[k]];st['i']=ix[k]
            if 'g' not in st or max(g,st['g'])>=min(g,st['g'])*swell:o+=[0xc4,g];st['g']=g
            if st.get('p')!=pan:o+=[0xc6,max(0,min(127,pan))];st['p']=pan
            if st.get('o')!=a:o+=[0xd7] if st.get('o')==a-1 else [0xd8] if st.get('o')==a+1 else [0xd6,a];st['o']=a
            o+=play(c,q)
        return o
    out=[];i=0;st={}
    while i<len(bars):                                                          # bars that come again at once: the engine's repeat (E2 times-1 ... E3); only their first needs to be told everything
        best=(0,1,1,None,None)
        for g in(1,2,4,8,16):
            n=1
            while bars[i+n*g:i+n*g+g]==bars[i:i+g] and i+n*g+g<=len(bars) and n<200:n+=1
            if n>1:
                s1={};z=sum((write(b,s1) for b in bars[i:i+g]),[]);s2=dict(st);plain=sum(len(write(b,s2)) for b in bars[i:i+g]*n);best=max(best,(plain-len(z)-3,g,n,z,s1),key=lambda q:q[0])
        gain,g,n,z,s1=best
        if gain>0:out+=[0xe2,n-1]+z+[0xe3];st=s1;i+=g*n
        else:out+=write(bars[i],st);i+=1
    return bytes(first+out+[0xeb])
def build():
    sounds=[];P={j:parts(j) for j in (93,94,95,92)};same=6                                                                       # which QUALITY: three songs share nine samples, which in one quality lie in the ROM once. 72 KB in all is what the ROM has left
    for j in (93,94,95,92):
        tracks,steps,tempos,end=P[j];end=round(end/24)*24;S,ix,q,_=instruments(j,tracks,3 if j==93 else same);top=max(S[ix[o[:2]]]['peak']*(v/127)**2 for L in tracks.values() for _,_,_,v,o,_ in L);scale=120/top
        for swell in(1.06,1.1,1.15,1.2,1.3,1.5,2,4):
            chans=[]
            for n,k in enumerate(tracks):
                first=([0xf0,round(tempos[0]),0xf2,0,0xf7,0,0,0xf8,0,0] if not n else [])+[0xfd,100,0xd5]                                            # tempo; no echo
                chans.append(voice(tracks[k],S,ix,end,steps[k[0]],first,scale,swell,{} if n else {t:v for t,v in tempos.items() if t}))
            if sum(map(len,chans))+38<NOTES:break
        else:raise AssertionError(('too many notes',j,sum(map(len,chans))))
        size=sum(map(len,chans))+38;offsets=[];p=0x2000+38
        for c in chans:offsets.append(u(p));p+=len(c)
        offsets+=[u(p)]*(8-len(chans));song=u(size-2)+u(0x2026)+u(p)+b''.join(offsets)*2+b''.join(chans);assert len(song)==size
        print('Score',j,'swell',swell,size,'| samples',len(S),'at',q,'| loudest',round(top,2));sounds.append((j,song,S))
    Path('songs09.bin').write_bytes(pickle.dumps(sounds))
# The engine's tables. Songs: addresses, 32 bytes of instruments, 36 of drums, and a line of two bytes, steps of echo and loudness (until build 9 that one was not made longer and the new songs read what lies behind it).
# Samples (62 in the original): addresses, loops, tunings, envelopes.
LEVEL={93:202,94:207,95:255,92:185};LEVELS=0x418120;SAMPLES=0x417800
def install(r,place):
    """place(n): an address with n free bytes in one bank"""
    def poke(off,d):assert all(x==255 for x in r[off:off+len(d)]) or off<0x400000,hex(off);r[off:off+len(d)]=d
    def put(d):a=place(len(d)+2);poke(a,d);return a
    ptrs=bytearray(r[0x70d18:0x70e11]);inst=bytearray(r[0x70e11:0x71871]);drums=bytearray(r[0x71871:0x71871+83*36]);level=bytearray(r[0x7241d:0x7241d+2*83]);old=62
    tab=[bytearray(r[a:a+n*old]) for a,n in ((0x70aea,3),(0x70ba4,2),(0x70c20,2),(0x70c9c,2))];seen={};data={};many=old
    for j,song,S in pickle.loads(Path('songs09.bin').read_bytes()):
        line=b''
        for s in S:
            key=(s['brr'],s['loop'],s['tune'],s['env'])
            if key not in seen:
                many+=1;seen[key]=many;a=data[s['brr']]=data.get(s['brr']) or put(u(len(s['brr']))+s['brr']);tab[0]+=ptr(a);tab[1]+=u(s['loop']);tab[2]+=struct.pack('>H',s['tune']);tab[3]+=s['env']
            line+=u(seen[key])
        assert len(S)<=16;ptrs+=ptr(put(song));inst+=line.ljust(32,b'\0');drums+=bytes(36);level+=bytes([1,LEVEL[j]])
    print('samples',many-old,'of ours,',sum(map(len,data)),'bytes')
    for a,d in ((0x418000,ptrs),(0x418200,inst),(0x418e00,drums),(LEVELS,level)):poke(a,bytes(d))
    assert r[0x70ae9]==83;r[0x70ae9]=87
    for p0,new in ((0x701ea,0x418200),(0x7050f,0x418000),(0x70515,0x418001),(0x7051b,0x418002)):assert r[p0]==0xbf;r[p0+1:p0+4]=ptr(new)
    r[0x705b3]=0;r[0x705b7]=0x8e;r[0x705bb]=0x41
    assert r[0x70a45:0x70a49]==b'\xbf\x1e\x24\xc7' and r[0x70a4b:0x70a4f]==b'\xbf\x1d\x24\xc7';r[0x70a46:0x70a49]=ptr(LEVELS+1);r[0x70a4c:0x70a4f]=ptr(LEVELS)
    at=SAMPLES
    for (a,n),d in zip(((0xc70aea,3),(0xc70ba4,2),(0xc70c20,2),(0xc70c9c,2)),tab):
        poke(at,bytes(d));hits=0
        for k in range(n):
            for op in(0xbf,0x7f):
                p=r.find(bytes([op])+ptr(a+k),0x70000,0x70ae9)
                while p>=0:r[p+1:p+4]=ptr(at+k);hits+=1;p=r.find(bytes([op])+ptr(a+k),p+1,0x70ae9)
        assert hits>=(6 if n==3 else 1),(hex(a),hits);at+=len(d)
    assert at<=0x418000
if __name__=='__main__':build()
