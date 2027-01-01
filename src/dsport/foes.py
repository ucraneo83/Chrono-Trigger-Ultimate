"""The DS's new enemies for the SNES engine: number, stats, rewards, name, battle script, messages, picture, colours.
In the shared DS room number the engine reads its enemy tables from the copies made here (see dsrooms.asm)."""
import sys,struct,collections
from functools import lru_cache
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;from battle import parse as _p,narrow,ds_script,Bad as BadScript,ACT;from text import raw,msgs,CODES
A=arm9();STATS,REWARDS,ACTORS=403560,400228,0x58d48
NEW=range(251,333)
SHORT={252:'Steel Shade',253:'Alab. Shade',254:'Crims.Shade',264:'Deathcreep',266:'Ogan Chief',275:'Herc Beetle',279:'SoulStalker',
       292:'Arms Master',294:'King Dalton',295:'Eggstermin.',296:'DreamDevour'}
# The new battle scripts answer at bank CC addresses that can only mean "battle script": a stretch of the original's script
# area whose enemies never appear in a DS room. (Other addresses are read through the same instructions for equipment and techs.)
AI_WINDOW,AI_END=0xA6AC,0xC0D7
SIGNS={' ':0xEF,'!':0xDE,'?':0xDF,'/':0xE0,'\u201c':0xE1,'\u201d':0xE2,':':0xE3,'&':0xE4,'(':0xE5,')':0xE6,"'":0xE7,'.':0xE8,',':0xE9,'=':0xEA,'-':0xEB,'+':0xEC,'%':0xED}
def encode(t):
    """plain text in the SNES game's character codes (checked against its own battle messages)"""
    L='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
    return bytes(0xA0+L.index(c) if c in L else SIGNS[c] for c in t)
# ---- numbers
def ds_enemies_in(rooms):
    import events
    u=collections.defaultdict(set)
    for i in rooms:
        _,_,c,at=events.parse(ds_event(int.from_bytes(ds_room(i)[12:14],'little')),events.ds_len)
        for p in at:
            if c[p]==0x83:u[int.from_bytes(c[p+1:p+3],'little')].add(i)
    return u
NO_PICTURE={297,*range(298,305)}      # Magus's effect and the seven statues of room 652: picture number FFFF
@lru_cache(None)
def numbers():
    """DS enemy -> one-byte number inside the DS rooms. Heroes' pictures need numbers from F8 up (the engine reads them unpacked)."""
    use=ds_enemies_in(range(512,669));old={e for e in use if e<252};asked=set()
    for e in use:
        if ds_script_ok(e):
            for k,c in ds_script(e):
                if k=='c' and c[0]==4:asked.add(c[1]|c[2]<<8)
    old|={e for e in asked if e<252};m={e:e for e in range(251)};m.update({252:0xFC,253:0xFD,254:0xFE,258:0xF8})
    free=[i for i in range(1,0xF8) if i not in old]
    for e in sorted({e for e in use if e>250}|{e for e in asked if e>250}):
        if e not in m and e not in NO_PICTURE:m[e]=free.pop(0)
    taken={v for k,v in m.items() if k>250};return {k:v for k,v in m.items() if k>250 or v not in taken}
def ds_script_ok(e):
    try:ds_script(e);return True
    except Exception:return False
# ---- items
BASE={0:(0,89),1:(90,33),2:(123,25),3:(148,39),4:(188,19),5:(207,24)}      # type: first SNES number, how many the SNES has
# the DS's own items, where v0.36 put them (gear18.asm, badges18.asm, food18.asm)
NEW_ITEMS={0x005A:0x56,0x005B:0x1B,0x005C:0x2A,0x005D:0x57,0x005E:0x3A,0x005F:0x4A,0x0060:0x58,0x0061:0x1C,0x0062:0x2B,0x0063:0x49,0x0064:0x59,0x1023:0x5A,0x302A:0x94,
           0x1021:0x1D,0x1022:0x1E,0x1024:0xE8,0x1025:0xE9,0x1026:0xEA,0x1027:0xEB,0x2019:0x2C,0x201A:0x2D,0x201B:0xEC,0x201C:0xED,
           0x3028:0xF2,0x3029:0xF3,0x302B:0xEE,0x302C:0xEF,0x302D:0xF0,0x302E:0xF1,0x302F:0x7B,0x3030:0xBC,**{0x401C+k:0xF4+k for k in range(5)}}
QUEST=['GoldenSand','GoldHammer','Prismstone','Saintstone','Reptmark','Waystone','Godwood','SteelIngot','SturdyVine','HeartyMeal','RustyBlade','LumicShard']           # DS items 5019-5024, see quest.asm
def item(v):
    """DS item (type in the top nibble) -> SNES number; None when it has no slot"""
    if v in NEW_ITEMS:return NEW_ITEMS[v]
    b=BASE.get(v>>12);return b[0]+(v&0xfff) if b and (v&0xfff)<=b[1] else None
# ---- techs: the ten new ones take numbers no enemy script uses. Data and look are the DS's.
_ov={}
def ov0():
    if not _ov:
        import struct as s
        a=s.unpack_from('<I',NDS,80)[0];f=s.unpack_from('<I',NDS,72)[0];i,b,size,bss,_,_,fid,fl=s.unpack('<8I',NDS[a:a+32]);x,y=s.unpack_from('<II',NDS,f+8*fid);z=NDS[x:y]
        from roms import _blz
        _ov[0]=_blz(z[:fl&0xffffff] if fl&0xffffff else z)
    return _ov[0]
TECH={256+k:195+k for k in range(10)}
def tech_rows():
    """[(SNES address, bytes)] for property and control of each new tech"""
    out=[];o=ov0()
    for d,s in TECH.items():
        c=o[106161+20*d:106181+20*d];out.append((0xc7ac9+12*s,o[102968+12*d:102980+12*d]))
        out.append((0xc6fca+11*s,bytes([0,c[1],c[2],0,s,255,255,c[11],0,0,255])))
    return out
TECH_LOOK=0xd5526                      # 256 rows of 7 bytes, how an enemy's tech looks: block of commands (CD61F0), two packs, arrangement, two colour sets, the heroes' tech it calls
PICTURES={0x39:(0xe8,0xec,0x21),0x3a:(0xf1,0,0x22),0x3b:(0xd6,0,0x27),0x3e:(0xfc,0,8),0x40:(0x0a,0x0e,0x0e),0x44:(0xfc,0,0x25),0x45:(0xe1,2,0x1f),0x48:(0xf1,0,0x0a),0x4a:(0xeb,0,0x0b),0x97:(0xfc,0,0)}      # the DS's picture file -> the same in the SNES game (docs/TECHS.md)
BLOCKS={0xca:0xf9c0,0xc4:0,0xc3:0,0xc2:0,0xc9:0,0xc8:0x5d06,0xc7:0,0xc6:0,0xc5:0x6432}      # where the new blocks go in bank CD: free there; 0 = behind the one before
def weapon_sounds():
    """[(SNES address, byte)]: how the DS's new weapons sound when they swing and when they strike (its tables in overlay 3; the SNES's: CD6D4C, CD6DAC)"""
    from chips import overlay
    o=overlay(3);return [(t+n,o[d-0x21216e0+(v&0xfff)]) for t,d in ((0xd6d4c,0x2190dac),(0xd6dac,0x2190e1c)) for v,n in NEW_ITEMS.items() if v>>12==0]
def look_rows():
    """[(SNES address, bytes)]: the ten new techs look as on the DS. Pictures and colours are in the SNES game already; nine blocks of commands are new"""
    from chips import overlay
    w=lambda v:(v&0xffff).to_bytes(2,'little');u=lambda z,p:z[p]|z[p+1]<<8;o=ov0();O=0x20fd800;z=ds('PS_BIN/BattleAnimeDate/MonSeqDat.bin');out=[];at=0;tab=lambda t,k:u(o,t-O+2*k)
    ends=sorted({tab(t,k) for t in (0x2116224,0x2116424) for k in range(256)}|{len(z)})
    for b,p in BLOCKS.items():
        at=p or at;a=tab(0x2116224,b);e=min(v for v in ends if v>a);c=bytearray(z[a:e]);h=u(c,4)-a;assert 4<h<80,(hex(b),h)
        for k in range(4,h,2):assert a<=u(c,k)<e;c[k:k+2]=w(u(c,k)-a+at)
        out+=[(0xd0000+at,bytes(c)),(0xd61f0+2*b,w(at))];at+=len(c);assert at<=0x10000
    r=overlay(3);r=[r[0x2191988-0x21216e0+5*d:0x2191988-0x21216e0+5*d+5] for d in TECH]
    for (d,s),(b,f,c1,c2,x) in zip(TECH.items(),r):out.append((TECH_LOOK+7*s,bytes([b,*PICTURES[f],c1,c2,x])))
    for t,s,k in ((0x2116024,0xd6a2c,2),(0x2116624,0xd666e,3)):
        for c in sorted({q[k] for q in r}-{0}):out.append((s+2*c,w(tab(t,c))))
    return out
# ---- messages
SNES_MESSAGES=227
@lru_cache(None)
def messages():
    """DS message number -> (SNES number, text or None). Numbers up to 226 are the same in both games."""
    need=set();keep=set()
    for e in numbers():
        if not ds_script_ok(e):continue
        for k,c in ds_script(e):
            if k!='a':continue
            p=1
            for t in ACT[c[0]]:
                v=c[p] if t=='b' else c[p]|c[p+1]<<8;p+=1+(t!='b')
                if t=='m':(need if v>=SNES_MESSAGES else keep).add(v)
    free=[i for i in range(255,0,-1) if i not in keep];T=msgs('mon_tec');out={}
    for v in sorted(need):
        import re
        out[v]=(free.pop(0),re.sub(r'\s*\{..\}','',T[v]).replace(' / ',' ').strip())
    return out
def message(v):return messages()[v][0] if v>=SNES_MESSAGES else v
# ---- pictures and colours
def nclr(i):
    z=ds('Chara/ObjPlt_%04d.NCLR'%i);return [(v&31,v>>5&31,v>>10&31) for (v,) in struct.iter_unpack('<H',z[42:66])]
def snes_pal(i):return [(v&31,v>>5&31,v>>10&31) for (v,) in struct.iter_unpack('<H',SNES[0x240000+24*i:0x240018+24*i])]
@lru_cache(None)
def undim():
    """Square darkened the sprite colours for the DS screen. Median SNES value for each DS value, per channel, from the 256 shared sets."""
    t=collections.defaultdict(list)
    for i in range(256):
        a,b=nclr(i),snes_pal(i)
        if a[1]==(27,27,25):
            for x,y in zip(a,b):
                for c in range(3):t[c,x[c]].append(y[c])
    out={}
    for c in range(3):
        last=0
        for v in range(32):
            q=sorted(t.get((c,v),[]));m=q[len(q)//2] if len(q)>4 else min(31,v+2);last=max(last,m);out[c,v]=last
    return out
def colours(i):
    p=nclr(i)
    if p[1]==(27,27,25):
        U=undim();p=[tuple(U[c,x[c]] for c in range(3)) for x in p];p[0],p[1],p[11]=(5,5,2),(31,31,31),(7,7,5)
    return b''.join((r|g<<5|b<<10).to_bytes(2,'little') for r,g,b in p)
def actor(e):d=A[ACTORS+12*e:ACTORS+12*e+12];return bytes([d[0],d[1],0,d[4],*d[6:12]]),d[2]|d[3]<<8
# ---- tables
def check_window():
    from battle import parse,snes_at
    use=ds_enemies_in(range(512,669));todo={e for e in use if e<=250}|{c[1]|c[2]<<8 for e in numbers() if e>250 and ds_script_ok(e) for k,c in ds_script(e) if k=='c' and c[0]==4 and (c[1]|c[2]<<8)<=250};old=set(todo)
    while todo:                                               # an enemy can turn into another one
        e=todo.pop()
        try:s=parse(SNES,snes_at(e))[0]
        except Exception:s=ds_script(e)
        for k,c in s:
            if k=='a' and c[0]==7 and c[1]<=250 and c[1] not in old:old.add(c[1]);todo.add(c[1])
    for e in old:assert not AI_WINDOW<=snes_at(e)&0xffff<AI_END,('enemy of a DS room inside the window',e)
def build(pal_at=0xE000):
    check_window()
    N=numbers();inv={v:k for k,v in N.items()};names=msgs('monster');stats=bytearray(SNES[0xc4700:0xc4700+23*256]);nm=bytearray(SNES[0xc6500:0xc6500+11*256])
    ptr=bytearray(SNES[0xc8b08:0xc8b08+512]);act=bytearray(SNES[0x24f600:0x24f600+2560]);rew=bytearray(SNES[0xc5e00:0xc5e00+1792]);palp=bytearray(512);ai=bytearray();pal=bytearray();seen={};left={}
    for e,n in N.items():
        if e<251:continue
        try:z=b''.join(narrow(k,c,lambda t:TECH.get(t,t),message,lambda x:N[x]) for k,c in ds_script(e))
        except (BadScript,KeyError,IndexError) as x:left[e]=f'battle script: {x}';continue
        if z not in seen:seen[z]=AI_WINDOW+len(ai);ai+=z
        ptr[2*n:2*n+2]=seen[z].to_bytes(2,'little');stats[23*n:23*n+23]=A[STATS+24*e:STATS+24*e+23]
        t=SHORT.get(e,names[e].strip())[:11];nm[11*n:11*n+11]=encode(t).ljust(11,b'\xef')
        r,p=actor(e);act[10*n:10*n+10]=r
        if p<256:act[10*n+2]=p
        else:
            q=colours(p);k=pal.find(q)
            while k>=0 and k%24:k=pal.find(q,k+1)
            if k<0:k=len(pal);pal+=q
            palp[2*n:2*n+2]=(pal_at+k).to_bytes(2,'little')
        d=A[REWARDS+10*e:REWARDS+10*e+10];drop,charm=(item(d[i]|d[i+1]<<8) or 0 for i in (4,6));tp=d[8]|d[9]<<8;assert tp<256
        rew[7*n:7*n+7]=d[:4]+bytes([drop,charm,tp])
    assert len(ai)<=AI_END-AI_WINDOW,len(ai);M=messages();mp=bytearray(512);ms=bytearray()
    for v,(s,t) in M.items():mp[2*s:2*s+2]=(len(ms)).to_bytes(2,'little');ms+=encode(t)+b'\0'
    return dict(stats=stats,names=nm,ai_ptr=ptr,ai=ai,actors=act,rewards=rew,pal_ptr=palp,pal=pal,msg_ptr=mp,msg=ms,msg_set={s for s,_ in M.values()}),N,left
if __name__=='__main__':
    t,N,left=build();print('new enemies given a number',sum(k>250 for k in N),'left out',left);print({k:len(v) for k,v in t.items()});print('colour correction',[undim()[0,v] for v in range(32)])
    names=msgs('monster');print({names[k]:f'{v:02X}' for k,v in N.items() if k>250});print('messages',{k:v for k,v in list(messages().items())[:60]})
