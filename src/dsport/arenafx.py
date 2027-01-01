"""The Arena of the Ages, its pictures and timelines: DS files -> data for arena.asm (see docs/ARENA.md).
Sprites are cut into blocks of 16 x 16 dots, each kept once; a frame is a list of blocks with their places."""
import struct,pickle,hashlib,sys,math
from pathlib import Path
from functools import lru_cache
sys.path[:0]=[str(Path(__file__).parent),str(Path(__file__).resolve().parents[1])]
import dsobj
from roms import ds,FILES,ROOT
le=lambda v,n=2:(int(v)&(1<<8*n)-1).to_bytes(n,'little')
END=0x1234
def snes4(px):
    """16 x 16 dots (rows of colour numbers 0-15) -> four SNES tiles: the upper two, then the lower two"""
    o=bytearray()
    for ty in (0,8):
        for tx in (0,8):
            for lo in (0,2):
                for y in range(8):
                    for b in (lo,lo+1):
                        v=0
                        for x in range(8):v=v<<1|px[ty+y][tx+x]>>b&1
                        o.append(v)
    return bytes(o)
class Blocks:
    def __init__(s):s.ids={};s.data=[]
    def add(s,px):
        """(number, flips as the SNES sprite attribute has them)"""
        for f in range(4):
            q=[r[::-1] if f&1 else r for r in (px[::-1] if f&2 else px)];k=tuple(map(tuple,q))
            if k in s.ids:return s.ids[k],f<<6
        s.ids[tuple(map(tuple,px))]=len(s.data);s.data.append(snes4(px));return len(s.data)-1,0
def cut(p):
    """dots {(x,y): colour} -> [(x, y, 16 x 16 rows)], on the grid that needs the fewest blocks"""
    if not p:return []
    small={(x>>1,y>>1) for x,y in p};best=min(((len({((x-a)>>3,(y-b)>>3) for x,y in small}),a,b) for a in range(8) for b in range(8)))
    a,b=2*best[1],2*best[2];c={}
    for (x,y),v in p.items():c.setdefault(((x-a)>>4,(y-b)>>4),[[0]*16 for _ in range(16)])[(y-b)&15][(x-a)&15]=v&15
    return [(16*i+a,16*j+b,q) for (i,j),q in sorted(c.items(),key=lambda e:(e[0][1],e[0][0]))]
MONSTERS=range(1,23)
def effect_files():return sorted({(int(k.lower().split('cmu_')[1][:2]),int(k.lower().split('cmu_')[1][3])) for k in FILES if 'obj_efe_cmu_' in k.lower() and k.lower().endswith('.ncgr') and k.lower().split('cmu_')[1][2]=='_'})
EFFECTS=effect_files()
HEROES=range(7)
def set_files():
    """number of a sprite set -> (files, animations kept or None = all). Sets: 1-22 monsters, then effects, heroes, flame, states"""
    s=[None]+[(f'chara_trans/obj_cmu_mon_{n:02d}',None) for n in MONSTERS]+[(f'wireless/obj/obj_efe_cmu_{f:02d}_{d}',(0,)) for f,d in EFFECTS]
    s+=[(f'chara_trans/Chara_{h:04d}',HERO_MOVES) for h in HEROES]+[('wireless/obj/Chara_0121',(0,)),('chara_trans/Chara_0180',(0,1,2,3,4,5)),('wireless/obj/obj_efe_cmu_01',None)]
    return s
HERO_MOVES=(0,11)          # standing; glad after a victory

effect_set={e:23+i for i,e in enumerate(EFFECTS)};HERO=23+len(EFFECTS);FLAME=HERO+7;STATES=FLAME+1;HEAL=STATES+1
def sets():
    """(blocks, sets as bytes: [animations: pointer][frames]) ; pointers count from the start of the whole"""
    key=hashlib.sha256(Path_bytes()+repr((HERO_MOVES,'signs share a row')).encode()).hexdigest()[:16];cache=ROOT/'build'/f'arena_sets_{key}.bin'
    if cache.exists():return pickle.loads(cache.read_bytes())
    B=Blocks();out=[];most=0
    for q in set_files():
        if q is None:out.append(None);continue
        base,keep=q;t=dsobj.tiles(base+'.NCGR');F=dsobj.frames(base+'.NCER');M=dsobj.moves(base+'.NANR');fr={};an=[]
        for a,(mode,l) in enumerate(M):
            if keep is not None and a not in keep:
                if a>max(keep):break
                an.append([]);continue
            r=[]
            for k,ticks,dx,dy in l:
                if (k,dx,dy) not in fr:
                    p=dsobj.picture(t,F[k])
                    if len(out)==STATES:p={q:9 if v==6 else v for q,v in p.items()}      # the signs share the torches' colour row (arena.py, signs())
                    c=cut(p);L=[]
                    for x,y,px in c:n,f=B.add(px);L.append((x+dx,y+dy,f,n))
                    fr[k,dx,dy]=L;most=max(most,len(L))
                r.append(((k,dx,dy),max(1,min(ticks,255))))
            an.append(r)
        out.append((an,fr))
    r=(B.data,out,most);cache.write_bytes(pickle.dumps(r));return r
def Path_bytes():return open(__file__,'rb').read().split(b'# ---- timelines')[0]
def sets_blob(S):
    """set table (words), then per set: animation pointers, animations (frame pointer, ticks ... 0), frames (n, then x y flips number-word)"""
    heads=bytearray(2*len(S));body=bytearray();at=lambda:len(heads)+len(body);seen={}
    for i,q in enumerate(S):
        if q is None:continue
        an,fr=q;pos={}
        for k,L in fr.items():
            z=bytes([len(L)])+b''.join(le(x,1)+le(y,1)+bytes([f])+le(n) for x,y,f,n in L)
            if z not in seen:seen[z]=at();body+=z
            pos[k]=seen[z]
            assert all(-128<=x<128 and -128<=y<128 for x,y,_,_ in L)
        ap=[]
        for r in an:
            z=b''.join(le(pos[k])+bytes([t]) for k,t in r)+b'\0\0'
            if z not in seen:seen[z]=at();body+=z
            ap.append(seen[z])
        heads[2*i:2*i+2]=le(at());body+=b''.join(map(le,ap))
    assert at()<0x10000;return bytes(heads+body)
# ---- timelines
HOME,FOE=64,192                 # where the attacker (seen as the left one) and the other stand
EV={'end':0,'move':2,'stop':4,'sound':6,'hurt':8,'effect':10,'flash':12,'turn':14,'level':16}
# A sound is number + 100 for the second channel (20445F0: 18 or 19 as on the SNES); in the fight all are of the battle's set (arena3.asm, SoundSet). Six of those used sound on until they are stopped on the SNES,
# or until the next one on their channel; so do the DS's recordings that jump back to their start (94), but one, A2, ends by itself there (tests/t_pitsounds.py).
ENDLESS=(0x48,0x54,0x56,0x9e,0xa2,0xb1)
@lru_cache(None)
def sound_length(n):
    """how long the DS's recording of battle sound n lasts, in pictures; one that begins again and again: without end"""
    import dssound,notes09
    q=notes09.sequence(dssound.sdat(),100+0x100+n);p=k=0
    while k!=0xff:
        k,_,p=notes09.event(q,p)
        if k==0x94:return 1<<14
    f,_,b,_=dssound.rec(0,100+0x100+n,'HHHB');P,war=dssound.bank(b);s=P.get(1,next(iter(P.values())))[0][3];x,rate,_=dssound.sample(war[s[1]],s[0]);return max(2,round(len(x)/rate*60/2**((60-s[2])/12)))
def fx8(v):r=int(round(v*256));assert -32768<=r<32768,v;return le(r)
def action(d,a):
    """one action of a monster's file as a list of (time, bytes)"""
    W=struct.unpack(f'<{len(d)//2}h',d);E=[]
    def entries(p,step,most):
        n=0
        while W[p]!=END and n<most:yield W[p:p+step];p+=step;n+=1
    x,y,w=float(HOME),0.0,0.0;last=0;until=-1;arc=0.0;home=(float(HOME),0.0,0.0)
    for m in entries(100*a,10,10):
        kind,t0,t1,n,_,anim,flags,to,dx,dy=m;n=max(1,n);jump=0;end=None;t0=max(t0,until+1);until=t1;assert t0<=t1,(m,'never begins')     # one after the other
        if kind in (1,2):
            X,Y,V=(x+dx,y+dy,w) if to==0 else (FOE+dx,float(dy),1.0) if to==1 else (0.0,0.0,0.0);jump=kind==2;goal=(X,Y,V)
        elif kind==3:
            far=FOE-x+dx if FOE>=x else FOE-x-dx;k=far/(FOE-x);goal=(x+far,y+(0-y)*k,w+(1-w)*k)
        elif kind in (0xb,0xc,0xd,0xe):goal=end=home;jump=kind==0xd
        else:goal=(x,y,w)
        if kind==0xe:goal=(home[0],y,w)
        v=[(g-q)/n for g,q in zip(goal,(x,y-arc if kind else y,w))]                              # the DS reckons from the height shown, a jump's last arc included
        if kind==0xc:E.append((t0,2,bytes([EV['turn']])))
        E.append((t0,3,bytes([EV['move'],anim,flags])+b''.join(map(fx8,v))+(le(0x8000//n) if jump else le(0xffff) if kind==0 else le(0))))      # a jump: half a circle over its length
        te=min(t1,t0+n-1);steps=max(0,te-t0-1);x,y,w=(q+c*steps for q,c in zip((x,y,w),v))
        if kind:arc=16*math.sin(math.pi*(te-t0)/n) if jump and te>t0+1 else 0.0
        if kind==0xe:E.append((t1,0,bytes([EV['level']])))
        if end:x,y,w=end;arc=0.0
        assert 0<=x<256 and -128<=y<128
        E.append((te,1,bytes([EV['stop']])+le(int(x*256))+le(int(y*256)&0xffff)+fx8(w)+bytes([end is not None])));last=max(last,t1)
    t=[q[0] for q in entries(0x4b0//2+20*a,1,20)]
    for i,q in enumerate(t):E.append((q,4,bytes([EV['hurt'],1-i%2])))
    S=[(q[0],q[1]&255,0x18+(q[1]>>8)) for q in entries(0x5a0//2+20*a,2,10)];halt=[]
    for t,n,c in S:
        E.append((t,5,bytes([EV['sound'],n,c])))
        if n in ENDLESS:halt.append((min([t+sound_length(n)]+[u for u,_,v in S if u>t and v==c]),c))
    files=[]
    if a>1:
        for e in entries(0x690//2+320*(a-2),16,20):
            if e[0]==50:E.append((e[3],6,bytes([EV['flash'],e[10]*0+16,e[7]-e[3]+1])));continue
            f=(e[0],e[1])
            if e[0] not in files:files.append(e[0])
            path,t0,m0,m1,t1,layer,to=e[2],e[3],e[4],e[6],e[7],e[8]&3,e[9];p0,p1,x0,y0,x1,y1=e[10:16];n=max(1,m1-m0);ox=HOME if to==0 else FOE;an=speed=rad=0;vx=vy=0.0
            if path in (1,2):vx,vy=(x1-x0)/n,(y1-y0)/n
            if path==2:speed=p0*0x8000/n;rad=p1
            if path==3:                                            # round the point (y0, x1), radius x0
                an=p0*0x2000;speed=p1*0x10000/n;rad=x0;ox+=y0;x1_=x0;x0=0;y0=x1
                assert y1 in (0,1)
                if y1:vx=x1_/n
            E.append((t0,7,bytes([EV['effect'],effect_set[f],files.index(e[0]),path,2*layer|to,1 if path==3 and y1==1 else 0])+le(t1-t0+1)+le(max(0,m0-t0))+le(max(0,m1-max(m0,t0)-1))+le(ox+x0)+le(y0)+fx8(vx)+fx8(vy)+le(int(an)&0xffff)+le(int(speed)&0xffff)+le(rad)))
    for t,c in sorted(set(halt)):E.append((min(t,last+1),4.5,bytes([EV['sound'],0xff,c])))
    E.append((last+1,9,bytes([EV['end']])));E.sort(key=lambda q:q[:2]);assert len(files)<=5
    return bytes([len(files)])+bytes(files)+b''.join(le(t)+b for t,_,b in E)
def actions():
    """(table: 59 x 6 words, the actions)"""
    seen={};T=[];O=bytearray()
    for n in range(1,60):
        d=dsobj.data(f'wireless/MonsDat/wMD_{n:04d}.dat')
        for a in range(6):
            z=action(d,a)
            if z not in seen:seen[z]=2*6*59+len(O);O+=z
            T.append(seen[z])
    r=b''.join(map(le,T))+bytes(O);assert len(r)<0x10000;return r
# ---- backgrounds
def picture8(ncg,nsc,ncl,rows):
    g=dsobj.data(ncg)[8:];s=dsobj.data(nsc)[12:];c=struct.unpack('<128H',dsobj.data(ncl)[8:264]);m=struct.unpack(f'<{len(s)//2}H',s);T=[]
    for i in range(32*rows):
        e=m[i];t=[g[64*(e&1023)+k] if 64*(e&1023)+k<len(g) else 0 for k in range(64)];r=[t[8*k:8*k+8] for k in range(8)]
        if e&1024:r=[q[::-1] for q in r]
        if e&2048:r=r[::-1]
        T.append([c[v&127]&0x7fff for q in r for v in q])
    return T
def near(a,b):return sum((((a>>s&31)-(b>>s&31))**2)*w for s,w in ((0,3),(5,4),(10,2)))
def background(T,palettes,first):
    """tiles of 64 colours -> (SNES tiles, map words, palettes of 16 colours, dots changed)"""
    import collections,random
    sets_=[collections.Counter(t) for t in T];kinds=collections.Counter(tuple(sorted(c.items())) for c in sets_);K=list(kinds.items());best=None;R=random.Random(5)
    D={(v,q):near(v,q) for v in set().union(*sets_) for q in set().union(*sets_)}
    for _ in range(40):                                                # groups of tiles, each with the fifteen colours that serve it best
        groups=[{v for v,_ in R.choice(K)[0]} for _ in range(palettes)];old=None
        for _ in range(12):
            part=[collections.Counter() for _ in groups];total=0
            for k,n in K:
                e,i=min((sum(m*min(D[v,q] for q in g) for v,m in k),i) for i,g in enumerate(groups));total+=n*e
                for v,m in k:part[i][v]+=n*m
            if best is None or total<best[0]:best=(total,[set(g) for g in groups])
            if total==old:break
            old=total;groups=[]
            for c in part:
                g=set(c) or {next(iter(sets_[0]))}
                while len(g)>15:                                       # drop the colour whose dots lose least by taking the next one
                    v=min(g,key=lambda v:sum(m for q,m in c.items() if min(g,key=lambda x:D[q,x])==v)*min(D[v,q] for q in g if q!=v));g.remove(v)
                groups.append(g)
    groups=best[1];groups=[set(sorted(g)[:15]) for g in groups]
    P=[sorted(g) for g in groups];tiles={};maps=[];lost=0
    for t,c in zip(T,sets_):
        def cost(p):return sum(n*min(near(v,q) for q in p) for v,n in c.items())
        k=min(range(len(P)),key=lambda i:cost(P[i]));p=P[k];ix={v:1+min(range(len(p)),key=lambda i:near(v,p[i])) for v in c};lost+=sum(n for v,n in c.items() if v not in p);px=[ix[v] for v in t]
        for f in range(4):
            q=[px[8*(7-y if f&2 else y)+(7-x if f&1 else x)] for y in range(8) for x in range(8)]
            if tuple(q) in tiles:break
        else:f=0;tiles[tuple(px)]=len(tiles)
        q=[px[8*(7-y if f&2 else y)+(7-x if f&1 else x)] for y in range(8) for x in range(8)];maps.append(tiles[tuple(q)]|(first+k)<<10|f<<14)
    o=bytearray()
    for q in tiles:
        for lo in (0,2):
            for y in range(8):
                for b in (lo,lo+1):o.append(sum((q[8*y+x]>>b&1)<<(7-x) for x in range(8)))
    return bytes(o),b''.join(map(le,maps)),b''.join(b'\0\0'+b''.join(map(le,(p+[0]*15)[:15])) for p in P),lost
def pit():return picture8('wireless/bg/bridge_battle_ncg.bin','wireless/bg/bridge_Battle_nsc.bin','wireless/bg/wireless_battle_ncl.bin',16)
def prize():return picture8('menu/bg/bg_cmu_result_ncg.bin','menu/bg/bg_cmu_result_nsc.bin','menu/bg/bg_cmu_result_ncl.bin',20)
def palette(name,row=0):
    c=dsobj.colours(name)[16*row:16*row+16];return b''.join(le(v&0x7fff) for v in c).ljust(32,b'\0')
if __name__=='__main__':
    import time;t=time.time();B,S,most=sets();z=sets_blob(S);A=actions();print('blocks',len(B),len(B)*128,'bytes; most in a frame',most,'; frames',len(z),'bytes; actions',len(A),'bytes;',round(time.time()-t,1),'s')
    for n,T,p,f in (('pit',pit(),5,2),('prize',prize(),5,2)):
        t,m,c,l=background(T,p,f);print(n,len(t)//32,'tiles, map',len(m),'palettes',len(c)//32,'dots with another colour',l,'of',64*len(T))
