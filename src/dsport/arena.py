"""The Arena of the Ages by the DS's rules (docs/ARENA.md): tables, letters and texts for arena.asm, and where all of it goes.
The room it takes is that of v0.36's own Arena (pre-drawn pages), which this one replaces."""
import struct,pickle,sys,subprocess,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *
import foes,narrow,names,chips,dsobj,arenafx as fx
from arenafx import le
OV=0x21216e0;_z={}
def ov(a,n):
    if not _z:_z[0]=bytes(chips.overlay(13));_z[1]=bytes(arm9())
    z,b=(_z[0],OV) if a>=OV else (_z[1],0x2000000);return z[a-b:a-b+n]
w16=lambda a,n:struct.unpack(f'<{n}H',ov(a,2*n))
s16=lambda a,n:struct.unpack(f'<{n}h',ov(a,2*n))
ORDER=(2,5,8,7,3,4,6,9)                 # columns of the DS's tables -> strength, speed, evasion, magic defense, accuracy, magic, stamina, trust
TRAIN=[0x4014+k for k in range(8)]
# ---- where v0.36's Arena lies
def old_arena(r):
    """stretches of the finished v0.36 ROM that only its Arena's pages use (positions as in extend36.py)"""
    S=ROOT/'src';P=lambda n:pickle.loads((S/n).read_bytes());flat={};own={}
    for n in ('main','monsters','other','plans','arena'):
        d=P(n+('16' if n=='arena' else '11')+'.romdata');flat.update(d);own.update({k:n=='arena' for k in d})
    d=P('front11.romdata');flat.update(d);own.update({k:False for k in d});_,forms,training=P('forms22.romdata');flat.update(training);own.update({k:True for k in training})
    for i in range(16):flat[0x17b0+i]=[b''];own[0x17b0+i]=True
    use={};arena=0x413200;reserve=0x417800
    def add(p,n,who):
        for k in range(n):use.setdefault(int.from_bytes(r[p+3*k:p+3*k+3],'little'),set()).add(who)
    for pg,items in sorted(flat.items()):
        if pg<0x1710 or pg>=0x1800:p=0x410000+6*(pg-0x1100)
        elif 0x17f0<=pg<=0x17ff:p=(0x412480 if pg<0x17f8 else 0x412b00)+(pg&7)*99
        elif 0x17dc<=pg<=0x17ef:p=reserve;reserve+=len(items)*3
        else:p=arena;arena+=len(items)*3
        add(p,len(items),own[pg])
    for at,items in forms.items():add(at,len(items),True)
    add(0x4127a0,165,True);ks=sorted(use);out=[]
    sys.path.insert(0,str(S));from zpack import unpack
    end=lambda r,a:a+unpack(r[a:a+0x9000],0,bytes(65536))[1]
    for a in ks:
        if use[a]=={True}:
            b=min(end(r,a),next((k for k in ks if k>a),0x800000))
            if out and out[-1][1]==a and a&0xffff:out[-1][1]=b
            else:out.append([a,b])
    return out
# ---- tables
def tables():
    out={};forms=[w16(0x2149628+24*k,12) for k in range(60)];F=bytearray();B=bytearray();pal={};P=bytearray()
    def pal_no(name,row=0):
        z=fx.palette(name,row)
        if z not in pal:pal[z]=len(pal);P.extend(z)
        return pal[z]
    def signs():
        """one row for the torches (colours 2 3 5 6) and the signs over the monsters (7 8 10 11 12, their 6 as 9)"""
        z=bytearray(fx.palette('wireless/obj/ObjPlt_0173.NCLR',0));g=fx.palette('chara/ObjPlt_0218.NCLR',0);n=len(z)//16
        for to,of in ((7,7),(8,8),(10,10),(11,11),(12,12),(9,6)):z[n*to:n*to+n]=g[n*of:n*of+n]
        z=bytes(z)
        if z not in pal:pal[z]=len(pal);P.extend(z)
        return pal[z]
    for k in range(1,60):
        f=forms[k];st=s16(0x2149128+20*f[4],10);assert f[0]==k and 1<=f[1]<=22 and st[0]==f[4],(k,f)
        F+=bytes([f[1],pal_no(f'chara/ObjPlt_{f[2]:04d}.NCLR'),f[5]&255,f[5]>>8,f[6],f[9],f[10],f[8],f[7],f[11]&255]);B+=le(st[1])+bytes(st[c] for c in ORDER)          # techs: strike, then kinds 0-3
    out['forms'],out['base']=bytes(F),bytes(B)
    out['efpal']=bytes(pal_no(f'wireless/obj/obj_efe_cmu_{f:02d}.NCLR') if dsobj.there(f'wireless/obj/obj_efe_cmu_{f:02d}.NCLR') else 0 for f in range(40))
    out['heropal']=bytes(pal_no(f'chara/ObjPlt_{h:04d}.NCLR') for h in range(7));out['flamepal']=bytes([signs(),pal_no('chara/ObjPlt_0218.NCLR'),pal_no('wireless/obj/obj_efe_cmu_01.NCLR')])
    out['palettes']=bytes(P)
    out['grades']=b''.join(le(s16(0x2148b44+20*g,10)[1])+b''.join(le(s16(0x2148b44+20*g,10)[c],1) for c in ORDER) for g in range(9))
    out['chances']=b''.join(ov(0x2148aa4+10*c+2,8) for c in range(16))
    t=bytearray(28*4)
    for k in range(28):
        r=ov(0x2148bf8+12*k,12);st,ti=r[2]-1,r[4];t[4*(7*st+ti):4*(7*st+ti)+4]=bytes([r[6],r[8],r[9],r[10]])
    out['tiers']=bytes(t)
    q=[ov(0x2148d48+8*k,8) for k in range(124)];out['techs']=b''.join(bytes([r[4],r[5],r[6]]) for r in q)
    out['train']=ov(0x205d42c,36)+ov(0x205d540,45)+ov(0x205d66c,72)            # by stage, era, item: nine changes each
    out['evolve']=ov(0x205d35c,20)+ov(0x205d320,20)+ov(0x205d264,5)+ov(0x205d334,20)+ov(0x205d348,20)
    out['affinity']=ov(0x205db38,180);out['trust']=ov(0x205d248,8)
    L=bytearray();heads=[]
    def lst(p):
        r=b''
        while True:
            n,i=struct.unpack('<HH',ov(p,4));p+=4
            if n==0xffff:break
            s=foes.item(i);r+=bytes([n,i-0x4014 if s is None else s,1 if s is None else 0])
        return r+b'\0'
    for p in [struct.unpack('<I',ov(0x20650dc+4*k,4))[0] for k in range(20)]+[struct.unpack('<I',ov(0x20650ac+4*k,4))[0] for k in range(6)]+[0x205d624,0x205d2de]:
        z=lst(p);i=bytes(L).find(z);heads.append(i if i>=0 else len(L));L+=z if i<0 else b''
    out['lists']=b''.join(le(2*len(heads)+h) for h in heads)+bytes(L)
    H=bytearray();O=bytearray()
    for k in range(24):
        p=struct.unpack('<I',ov(0x206512c+4*k,4))[0];n=ov(p,1)[0];H+=bytes([24+len(O)]);O+=ov(p,n+1)
    assert len(O)+24<256;out['foes']=bytes(H+O)
    pr=[item_price(v) for v in TRAIN];out['prices']=b''.join(map(le,pr))
    return out
def item_price(v):
    """from the DS's item data in the main program: found once by the prices of shop 24 (docs/ARENA.md)"""
    return PRICES[v-0x4014]
PRICES=[struct.unpack_from('<H',arm9(),0x60112+6*(0x14+k))[0] for k in range(8)];assert PRICES[0]==100 and PRICES[7]==500
# ---- texts
CODES={'{38}':'','{7e}':' ','{7a}':' ','{56}':'-'}
def clean(t):return re.sub(r'\{..\}','',t.replace('{56}','-')).replace('\n','~').strip()
def split(t):return [q.strip() for q in clean(t).replace(' / ','~').split('~')]
def texts():
    """number -> lines. % stands for a name, # for a number"""
    A,B=foes.msgs('wireless1'),foes.msgs('wireless2');T={}
    one=lambda n:' '.join(split(A[n]))
    T['title']=one(21);T['wins']=one(22);T['hp']=one(23)
    for k,n in enumerate((26,28,30,32,27,29,31,58)):T[f'ab{k}']=one(n)                          # in the memory's order
    T.update(item=one(33),train=one(34),toggle=one(35),free=one(36),pick1=split(A[37])[0],pick2=split(A[37])[1],sure1=split(A[43])[0],sure2=split(A[43])[1],yes=one(44),no=one(45),buy=one(47),sell=one(48),funds=one(50),price=one(51),g=one(57),unknown=one(59),techs=one(60),away=one(67),
        won1=split(A[76])[0],won2=split(A[76])[1],lost1=split(A[77])[0],lost2=split(A[77])[1],none=one(78),htrain=one(81),htoggle=one(82),hfree=one(83),prepare=one(85),congrats=one(86),luck=one(87),prize=one(19),back=one(14))
    for k in range(5):T[f'era{k}']=one(38+k);T[f'hera{k}']=one(96+k)
    for k in range(8):T[f'htr{k}']=one(88+k)
    back=split(A[68])[0];T['returned']=back
    for k,n in ((3,68),(4,69),(9,74)):T[f'res{k}']=split(A[n])[1]
    T['res5']=split(A[70])[1].replace('became','became %').replace('% !','%!') if '%' not in A[70] else ''
    T['res11']='Obtained %!'
    for k,e in enumerate(('Fire','Water','Shadow','Light','')):T[f'el{k}']=e
    T.update(step1a="%'s % steps into the Pit",step1b='on the side of Player 1.',step2b='on the side of Player 2.',crit='Critical hit!',miss='Miss!',damage='# damage!',won="%'s % has won the battle!",blind="%'s % is blinded!",conf="%'s % is confused!",slow="%'s % is slowed!",quiet="%'s % has fallen quiet.",npc=clean(B[25]),p1=clean(B[21]),p2=clean(B[22]),arrow='>',tech='%!',slash='/',sold='Out of stock.')
    for k,n in ((0,14),(1,15),(2,17),(3,16)):T[f'no{k}']=' '.join(split(B[n])).replace("'s  knows","'s % knows").replace("'s knows","'s % knows");T[f'no{k}']="%'s % knows no "+('fire','water','shadow','light')[k]+'-based techs.';assert T[f'no{k}'].split('% knows')[1] in clean(B[n]).replace('~',' '),clean(B[n])
    E=foes.msgs('start');X=foes.msgs('ex_ending')                      # the end of the game (arena4.asm)
    T.update(edone=clean(E[93]),ecount=clean(E[94]),evortex=clean(E[110]),eno=clean(E[96]),esave=clean(E[99]),eover=clean(E[100]),esaved=clean(E[103]),etitle=clean(E[101]),edream=clean(E[113]),eoption=clean(E[97]),elog=clean(foes.msgs('extra')[15]))
    T['earena1'],T['earena2']=split(E[51])
    for k in range(13):T[f'end{k}']=clean(X[26+k])
    check={'step1a':B[0],'step1b':B[0],'step2b':B[1],'crit':B[7],'miss':B[11],'damage':B[8],'won':B[10],'blind':B[18],'conf':B[19],'slow':B[20],'quiet':B[12]}
    for k,b in check.items():                                          # the sentences above are the DS's own words
        for part in re.split('[%#]',T[k]):assert part.strip(" '")=='' or part.strip() in clean(b).replace('~',' ').replace("  "," "),(k,part,clean(b))
    return T
def mixed(t):return t
class Letters:
    def __init__(s):
        s.ix={' ':1};s.g=[(narrow.SPACE,bytes(16))]
    def add(s,c):
        if c not in s.ix:
            if c=='>':w,g=ARROW
            else:w,g=narrow.glyph(c)
            assert w<=8;s.g.append((w,b''.join(bytes([sum((g[y][x]&1)<<(7-x) for x in range(w)),sum((g[y][x]>>1)<<(7-x) for x in range(w))]) for y in range(8))));s.ix[c]=len(s.g)
        return s.ix[c]
    def put(s,t):return bytes(253 if c=='%' else 252 if c=='#' else s.add(c) for c in t)+b'\0'
_a=['.......','...#...','...##..','######.','...##..','...#...','.......','.......']
ARROW=(8,[[3 if x<7 and r[x]=='#' else 1 if (0<x<8 and r[x-1]=='#') or (y and x<7 and _a[y-1][x]=='#') else 0 for x in range(8)] for y,r in enumerate(_a)])
def words():
    """(defines: offsets in the block, block): letters, all texts, names of monsters (two lists), techs, training items, prize items"""
    L=Letters();[L.add(c) for c in '0123456789'+'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'];out=bytearray();D={}
    def put(t):a=len(out);out.extend(L.put(t));return a
    T=texts()
    for k,t in T.items():D['t_'+k]=put(t)
    M,M2=[[clean(t) for t in foes.msgs(n)] for n in ('wireless_mon','wireless_mon2')];TN=[clean(t) for t in foes.msgs('wireless_tec')];I=[clean(t) for t in foes.msgs('item')]
    q=[w16(0x2148d48+8*k,4) for k in range(124)]
    lists={'n_mon':[put(M[k-1]) for k in range(1,60)],'n_low':[put(M2[k-1]) for k in range(1,60)],'n_tec':[put(TN[r[1]]) if r[1]<len(TN) and k else put('') for k,r in enumerate(q)],
           'n_trn':[put(I[259+0x14+k]) for k in range(8)]}
    full,_=names.items();lists['n_item']=[put(full[n]) if n in full else 0 for n in range(256)]
    lists['abwords']=[D[f't_ab{k}'] for k in range(8)];lists['elwords']=[D[f't_el{k}'] for k in range(5)];lists['erawords']=[D[f't_era{k}'] for k in range(5)];lists['herawords']=[D[f't_hera{k}'] for k in range(5)]
    wide=lambda t:sum(L.g[c-1][0] for c in L.put(t)[:-1])
    for k in ('edone','earena1','earena2','evortex','esave','eover','esaved','etitle','edream','eoption','elog'):D['x_'+k]=(256-wide(T[k]))//2;assert D['x_'+k]>=16,(k,T[k])
    n=wide(T['eno']);D['x_eno']=(256-n-20)//2;D['x_enoend']=D['x_eno']+n+20;lists['n_end']=[D[f't_end{k}'] for k in range(13)];lists['n_endx']=[(256-wide(T[f'end{k}']))//2 for k in range(13)]
    lists['hwords']=[D[f't_htr{k}'] for k in range(8)];lists['nowords']=[D[f't_no{k}'] for k in range(4)];W=[clean(t) for t in foes.msgs('item_mes')];assert W[279].startswith('Restores a small');lists['duelwords']=[put(W[279+k].replace('4','4x') if k==7 else W[279+k]) for k in range(8)]
    for k,l in lists.items():D[k]=len(out);out.extend(b''.join(map(le,l)))
    D['widths']=len(out);out.extend(bytes([0])+bytes(w for w,_ in L.g));D['letters']=len(out);out.extend(bytes(16)+b''.join(g for _,g in L.g));D['digit0']=L.ix['0'];D['space']=1
    # hero names use the game's own letter codes A0-FF
    D['gamecodes']=len(out);t=bytearray(96)
    for c in L.ix:
        try:v=foes.encode(c)[0]
        except Exception:continue
        if v>=0xa0:t[v-0xa0]=L.ix[c]
    out.extend(t);return D,out,L
def ui():
    """32 tiles for the last places: the game's own hand, white and green digits, "Miss" """
    t=[bytes(32)]*32
    for k,n in ((0,0),(1,1),(16,2),(17,3)):t[k]=SNES[0x3f9cf0+32*n:0x3f9d10+32*n]
    def draw(rows,ink):
        o=bytearray(32)
        for y in range(8):
            for x in range(8):
                v={0:0,1:1,3:ink}[rows[y][x]] if x<len(rows[y]) else 0
                for q in range(4):o[(16 if q>1 else 0)+2*y+(q&1)]|=(v>>q&1)<<(7-x)
        return bytes(o)
    for d in range(10):
        g=narrow.glyph(str(d))[1];g=[[0]*(1 if d==1 else 0)+r for r in g];t[2+d]=draw(g,2);t[18+d]=draw(g,3)
    line=[[] for _ in range(8)]
    for c in 'Miss':
        for y,r in enumerate(narrow.glyph(c)[1]):line[y]+=r
    line=[(r+[0]*24)[:24] for r in line]
    for k in range(3):t[12+k]=draw([r[8*k:8*k+8] for r in line],2)
    return b''.join(t)
def pieces():
    """name -> bytes, and the numbers the program needs"""
    B,S,most=fx.sets();W,words_,L=words();T=tables();N={'s_hero':fx.HERO,'s_flame':fx.FLAME,'s_state':fx.STATES,'s_heal':fx.HEAL}
    cache=ROOT/'build'/'arena_back.bin'
    if cache.exists():bg=pickle.loads(cache.read_bytes())
    else:bg={n:fx.background(f(),5,2) for n,f in (('pit',fx.pit),('prize',fx.prize))};cache.write_bytes(pickle.dumps(bg))
    P={'frames':fx.sets_blob(S),'actions':fx.actions(),'words':bytes(words_),'uitiles':ui()}
    for n,(t,m,c,_) in bg.items():t+=bytes(32);P[n+'tiles'],P[n+'map'],P[n+'colours']=t,m,c;N[n+'size']=len(t);N[n+'blank']=len(t)//32-1
    for k,v in T.items():P[k]=v
    import math;P['arc']=bytes(int(16*math.sin(i*math.pi/128)) if i<129 else 0 for i in range(256));P['sine']=b''.join(struct.pack('<h',round(math.sin(i*math.pi/128)*32767)) for i in range(256))
    G=len(B)//16+1;blocks=[b''.join(B[16*k:16*k+16]) for k in range(G)];return P,N,W,blocks
def script(z):
    """room 667's script: the Pit Boss does not ask for the kind of battle, there is only one"""
    a=bytes.fromhex('c01a00071a0106');assert z.count(a)==1;return z.replace(a,bytes.fromhex('10060000000000'))
def longer(z,T):
    """commands of the hall that need more on the SNES: the smidges wait just below the DS's screen; ours is taller, so they are hidden there"""
    from events import parse,ds_len
    n,ptr,c,at=parse(z,ds_len);out={};k=0
    for p,l in at.items():
        if c[p]==0x8d and c[p+3:p+5]==b'\xf0\x18':out[p]=T(c[p:p+l])+b'\x91';k+=1
    for o in range(16,20):                                              # smidges to choose from: only while there is no monster (the graphics memory would not do for both)
        p=next(q for q in sorted(at) if q>=ptr[16*o] and c[q]==0x83);x=T(c[p:p+4]);out[p]=bytes([0x16,0x0b,0,0x80,len(x)+1])+x
    p=next(q for q in sorted(at) if q>=ptr[16*20+5] and c[q:q+3]==b'\x3a\x00\x0b');p=next(q for q in sorted(at) if q>p and c[q]==0xda);assert p<ptr[16*20+6]
    out[p]=T(b'\xe3\x01')+T(bytes.fromhex('e09b02011011'))                             # set free: walking allowed again, the hall anew (E0: DD does nothing when the room is the same), with the smidges
    p=next(q for q in sorted(at) if q>=ptr[16*14] and c[q]==0x84);out[p]=T(c[p:p+at[p]])+b'\x87\x01'      # the rug that leads out: looks at the pad in every picture, a short press was missed
    walk=ptr[16*16+3];assert k>=9 and all(ptr[16*o+3]==walk for o in range(16,20)) and c[walk]==0xa6;out[walk]=b'\x90'+T(c[walk:walk+2]);return out
def helper(x):
    """one more object in the hall's converted script: it hands out the sprite colours (command FD 20) in every picture"""
    n=x[0];ptr=struct.unpack_from(f'<{16*n}H',x,1);code=x[1+32*n:];end=32*(n+1)+len(code);own=bytes.fromhex('00fd201103')+b'\0'      # an object's code runs to the first 00 while the room loads, the rest from then on
    return bytes([n+1])+struct.pack(f'<{16*(n+1)}H',*(p+32 for p in ptr),end,*[end+5]*15)+code+own
def install(rom,out,extra=()):
    """puts everything into the room of the old Arena, assembles; returns what is left of that room"""
    old=old_arena(rom)
    for a,b in old:rom[a:b]=b'\xff'*(b-a)
    space=[list(s) for s in old]+[list(s) for s in extra]
    P,N,W,blocks=pieces();D={}
    def fit(n):
        q=min((s for s in space if s[1]-s[0]>=n),key=lambda s:s[1]-s[0]);a=q[0];q[0]+=n;return a
    small=[k for k in P if len(P[k])<1200 and k not in('uitiles',)]                      # the short tables in one piece
    big=sorted([k for k in P if k not in small],key=lambda k:-len(P[k]));code=fit(CODESIZE);D['code']=code;D['codesize']=CODESIZE
    for k in big:D[k]=fit(len(P[k]));rom[D[k]:D[k]+len(P[k])]=P[k]
    a=fit(sum(len(P[k]) for k in small))
    for k in small:D[k]=a;rom[a:a+len(P[k])]=P[k];a+=len(P[k])
    ch=b''
    for z in blocks:p=fit(len(z));assert p>>16==(p+len(z)-1)>>16;rom[p:p+len(z)]=z;ch+=p.to_bytes(3,'little')
    z=rom[0x1cf51e:0x1cf54f];i=z.index(0x5c);D['menuenter']=int.from_bytes(z[i+1:i+4],'little')          # v0.36's way into the Extras
    import re as _re;m=_re.search(rb'\x48\xa9\x00\x20..\x20..\x68\x20..\x20..\xa9\xff\x20..\x6b',rom[0x5f000:0x60000],_re.S);D['playfilm']=0xc5f000+m.start();m=_re.search(rb'\x48\x20..\x68\x90.\x48\x0a\x0a\x8d\x00\x20',rom[0x5f000:0x60000],_re.S);D['checkfilm']=0xc5f000+m.start()          # v0.36's film player
    D['dreamseeker']=next(k for k,v in names.items()[0].items() if v=='Dreamseeker')
    D['hallptr']=HALL['at']=fit(3);D['chunks']=fit(len(ch));rom[D['chunks']:D['chunks']+len(ch)]=ch
    for k in('letters','widths','gamecodes'):W[k]+=D['words']
    D.update(N);D.update(W);tmp=out.parent/'arena.sfc';tmp.write_bytes(rom);here=Path(__file__).parent
    defs=''.join(f'!{k} = ${v:X}\n' for k,v in D.items());src=(here/'arena.asm').read_text(encoding='utf8').replace('exhirom\n','exhirom\n'+defs,1);w=out.parent/'rooms';w.mkdir(exist_ok=True);(w/'arena.asm').write_text(src,encoding='utf8')
    for n in ('arena2.asm','arena3.asm','arena4.asm'):(w/n).write_text((here/n).read_text(encoding='utf8'),encoding='utf8')
    r=subprocess.run([str(ROOT/'toolchain'/'asar'/'asar.exe'),'--symbols=wla',str(w/'arena.asm'),str(tmp)],capture_output=True,text=True)
    if r.returncode:print((r.stdout+r.stderr)[:3000]);raise SystemExit('arena.asm')
    new=tmp.read_bytes();rom[:]=new
    left=[(a,b) for a,b in space if b-a>=64];print('arena: blocks',len(blocks)*16,'data',sum(map(len,P.values()))+2048*len(blocks),'bytes; old room',sum(b-a for a,b in old),'left',sum(b-a for a,b in left));return left
CODESIZE=0x4400;HALL={}
if __name__=='__main__':
    rom=bytearray((ROOT/'build'/'rooms.sfc').read_bytes());print(install(rom,ROOT/'build'/'arena_test.sfc')[:3])
