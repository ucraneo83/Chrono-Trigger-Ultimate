"""The Extras' pages with what the DS's own encyclopedia says: enemies (values, elements, treasure, charm, where, techs), items (effects, power, who wears them, prices, where),
techs (kind, MP, who). v0.36's pages had only a part of it and shortened words. Laid out for one screen; the words are the DS's (msg/big: extra, zukan, ex_*, item_*).
install(rom) writes the new layouts into the ROM: first into the places of the old ones, then into free space."""
import sys,re,struct,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *;import foes,pages,text
from chips import overlay
from extras import LISTS,OV9
from pages import Page,wrap,f
A=foes.A;LABEL,NAME,PLAIN,GREY=4,8,0,12                                # colours of the letters, as in v0.36's pages
SIGN={'53':'(Fire)','58':'(Shadow)','5d':'(Light)','5e':'(Water)','72':'x','6f':'up','6a':'','3e':'','6b':'','62':'','38':'','70':'','76':'','7e':''}
HERO={'b7':'Crono','b8':'Marle','b9':'Lucca','ba':'Robo','bb':'Frog','bc':'Ayla','bd':'Magus'};HEROES=list(HERO.values())
def plain(t):
    """a DS text without its signs; line ends stay as they are"""
    t=re.sub(r'\{c5\}\{(b.)\}',lambda m:HERO[m[1]],t);return re.sub(r'\{(..)\}',lambda m:SIGN[m[1]],t)
M={}
def msg(file,i):
    if file not in M:M[file]=text.msgs(file)
    return plain(M[file][i]) if i<len(M[file]) else ''
lines=lambda t:[q for q in (' '.join(l.split()) for l in re.split(r' */ |\n|/$',t)) if q]            # ' / ' is the DS's end of a line
one=lambda t:' '.join(lines(t))
BASE={0:0,1:111,2:161,3:200,4:259,5:302}                       # where the kinds of items begin among the DS's item texts
number=lambda v:BASE[v>>12]+(v&0xfff)
# ---- the DS's texts, brought into lines
def listed(t):
    """' - Strike / Confuse / - Rain / Counters: / - Crush' -> parts: (heading or '', ['Strike: Confuse','Rain'])"""
    out=[['',[]]]
    for l in lines(t):
        if l.startswith('- '):out[-1][1].append(l[2:])
        elif l.endswith(':'):out.append([l,[]])
        elif out[-1][1]:out[-1][1][-1]+=(': ' if ': ' not in out[-1][1][-1] else ', ')+l
        else:out[-1][1].append(l)
    return [(h,L) for h,L in out if L]
def places(t):
    """'Present - Prison Towers / - Market' -> 'Present - Prison Towers, Market'"""
    out=[]
    for l in lines(t):
        if l.startswith('- ') and out:out[-1]+=', '+l[2:]
        elif l:out.append(l)
    return out
def sources(t):
    """'Shops: / Truce, etc. / Chest: / Lost Sanctum' -> [('Shops:','Truce, etc.'),('Chest:','Lost Sanctum')]"""
    out=[]
    for l in lines(t):
        if l.endswith(':'):out.append([l,''])
        elif out:q=out[-1][1];out[-1][1]+=('' if not q else ' ' if l[0]=='(' or q[-1]==',' else ', ')+l
        else:out.append(['',l])
    return out
class Writer:
    """lines from the top down, a label in its own colour and the text behind it, further lines set in"""
    def __init__(s,p,y,last):s.p=p;s.y=y;s.last=last;s.over=0
    def line(s,label,t,indent=1,x=1,width=30):
        if not t:return
        room=width-(len(label)+1 if label else 0)
        if label and len(t.split()[0])>room:L=['']+wrap(t,width-indent)
        else:L=wrap(t,width-indent,room)
        for i,q in enumerate(L):
            if s.y>s.last:s.over+=1;continue
            a=x
            if i==0 and label:a=s.p.put(x,s.y,label,GREY)+1
            elif i:a=x+indent
            if q:s.p.put(a,s.y,q,PLAIN)
            s.y+=1
LAVOS=231                                                              # the DS shows ??? for all of his values (219B1D8)
def enemy(p,k,rec):
    """page k of the bestiary: the DS's record gives the enemy, his texts stand under the page's number"""
    e=rec[2];i=k if k<158 else 159+rec[0];s=A[foes.STATS+24*e:foes.STATS+24*e+24];exp,gold,drop,charm,tp=struct.unpack_from('<5H',A,foes.REWARDS+10*e)
    name=[p.row(y)[12:].strip() for y in(4,5)];p.clear(4,23,12);p.clear(14,23);y=4
    for q in name:
        if q:p.put(12,y,q,NAME);y+=1
    y=6
    hp=s[0]|s[1]<<8
    for label,v in(('HP',hp),('Defense',s[15]),('Magic Defense',s[13]),('EXP',exp),('TP',tp),('G',gold)):
        x=p.put(12,y,label,GREY)+1;p.put(x,y,'???' if e==LAVOS else str(v));y+=1
    if k>=158:p.put(27,6,'BOSS',LABEL)                                        # the DS's second list (219AC28)
    it=lambda v:one(msg('item',number(v))) if v else '---'
    el=s[16:20];K=('Light','Shadow','Water','Fire');T=[]
    for word,test in(('Weak',lambda v:0<v<4),('Absorbs',lambda v:v&0x80),('Immune',lambda v:v==0)):                    # 219D358
        n=[a for a,v in zip(K,el) if test(v)]
        if n:T.append(word+' '+('All' if len(n)==4 else ', '.join(n)))
    below=max(12,(p.head[2]|p.head[3]<<8)//32+p.head[5])                    # the first free line below the picture
    for dense in range(4):                                                  # the longest pages leave out what says nothing, then write treasure and charm in one line, then begin beside the picture's foot
        p.clear(below,24);p.clear(12,13,12);w=Writer(p,below if dense<3 else below-1,24)
        if dense>1 and len(it(drop)+it(charm))<13:x=p.put(1,w.y,'Treasure:',GREY)+1;x=p.put(x,w.y,it(drop))+1;x=p.put(x,w.y,'Charm:',GREY)+1;p.put(x,w.y,it(charm));w.y+=1
        else:
            for label,v in(('Treasure:',drop),('Charm:',charm)):
                if v or not dense:w.line(label,it(v))
        if T or not dense:w.line('Elements:','???' if e==LAVOS else ' / '.join(T) or '---')
        for j,l in enumerate(places(msg('ex_monspot',i))):w.line('Locales:' if not j else '',l)
        for j,(h,L) in enumerate(listed(msg('ex_montec',i))):w.line('Techs:' if not j and not h else h,', '.join(L))
        if not w.over:break
    return w.over
O=overlay(9);SHOPS=[[struct.unpack_from('<H',O,0x2153138-OV9+0x50*s+2*k)[0] for k in range(40)] for s in range(29)];SOLD={c for s in SHOPS for c in s if c}      # the DS's own list of its 29 shops
RECORD={0:(0x60aa8,8),1:(0x606ec,8),2:(0x60450,8),3:(0x60588,6),4:(0x60110,6),5:(0x60214,6)};POWER={0:(0x6087c,5),1:(0x5fd74,3),2:(0x5fcfc,3)};JERKY=0x500c      # kinds of things: records (0 marks, 2 price, 4 who), attack or defense
def order():
    """the 259 things of the DS's encyclopedia in its order: consumables, weapons, helms, armor, accessories, key items (21421822; lists 204018C, 204019C)"""
    q=struct.unpack_from('<6I',A,0x5fb44);n=[struct.unpack_from('<H',A,0x5fb20+d)[0] for d in(0,6,10,2,4,8)];return [struct.unpack_from('<H',A,q[t]-0x2000000+2*i)[0] for t in(4,0,2,1,3,5) for i in range(n[t])]
def prices(code):
    """(to buy, to sell) as the DS shows them, 0: the line is not there (2134220, 2132EBC): a price only for what one of the shops has, and for the Jerky of the woman in Porre; half of it unless the thing cannot be sold"""
    t,k=code>>12,code&0xfff;(a,s)=RECORD[t];r=A[a+s*k:a+s*k+s];v=9900 if code==JERKY else r[0] if t==5 else r[2]|r[3]<<8
    return v if code in SOLD or code==JERKY else 0,0 if r[0]&4 else v>>1
def effects(t):
    """the DS writes several effects below each other: here they stand in a row, with commas"""
    return re.sub(r'(?<=\S) (?=Status immunity|Halves |Auto-|Counter rate|(?:Strength|Stamina|Magic Defense) \+)',', ',t.replace('+ ','+'))
def thing(p,code):
    """a page of the items"""
    t,k=code>>12,code&0xfff;i=number(code);e=effects(one(msg('item_sub',i)) or one(msg('item_mes',i)).rstrip('.'));buy,sell=prices(code)
    for dense in range(2):
        p.clear(6,22);w=Writer(p,6,22);w.line('',one(msg('item_mes2',i)),0);w.y+=1;top=w.y
        if e:w.line('Effects:',e)
        if t<4:
            a,s=RECORD[t];who=A[a+s*k+4]
            if t<3:b,q=POWER[t];w.line('Attack:' if t==0 else 'Defense:','???' if t==0 and not who&0xfb else str(A[b+q*k]))      # the DS: no number for what only Ayla or nobody can use (21331E8)
            L=[n for j,n in enumerate(HEROES) if who>>(7-j)&1]
            p.use=0                                                             # for extras.asm, UsableBy: who, the line, does it take two
            if L:y=w.y;w.line('Usable by:',', '.join(L) if len(L)<7 else 'All');p.use=0 if len(L)==7 else who&0xfe|(y|(w.y-y>1)<<5)<<8;assert w.y-y<3
        if dense and buy and sell and len(f'{buy}{sell}')<11:x=p.put(1,w.y,'Purchase:',GREY)+1;x=p.put(x,w.y,f'{buy} G')+1;x=p.put(x,w.y,'Sell:',GREY)+1;p.put(x,w.y,f'{sell} G');w.y+=1
        else:
            if buy:w.line('Purchase:',f'{buy} G')
            if sell:w.line('Sell:',f'{sell} G')
        w.y+=w.y>top
        for h,l in sources(msg('ex_itemget',i-10*(t==5))):w.line(h,l)                    # this file has no lines for ten unused consumables (2141816: key items from 292 on)
        if not w.over:break
    return w.over
def parts(t):
    """[(hero, tech, MP)] of a tech, 1 to 116, in the DS's order of heroes (2044B04). What a combination costs a hero has a number of its own: it is not always that of the tech it is made of"""
    mp=lambda n:A[0x60ef4+(n&0x7f)]
    if t<57:return [((t-1)//8,t,mp(t))]
    r=A[0x61420+15*t:0x6142f+15*t];who=A[0x60f3c+3*(r[0]&0x7f):0x60f3f+3*(r[0]&0x7f)];return sorted((who[i],r[11+i],mp(r[5+i])) for i in range(3) if who[i]!=0xff)
def tech(p,t):
    """a page of the techs: who, with which of his techs, MP of each. Gives the lines that found no room"""
    L=parts(t);p.clear(22,24);y=max(max(y for y in range(17,25) if p.row(y).strip())+1,22)
    for i,(h,n,mp) in enumerate(L):
        if y+i>24:return 1
        x=p.put(1,y+i,HEROES[h]+':',GREY)+1;x=p.put(x,y+i,one(msg('tech',n)));m=str(mp);assert x<26,(t,n);p.put(26,y+i,'MP',GREY);p.put(31-len(m),y+i,m)
    return 0
class Nowhere:
    """a page that keeps nothing: only what thing() finds out about the line 'Usable by'"""
    use=0
    def clear(s,*a):pass
    def put(s,x,y,t,colour=0):return x+len(t)
def useline(code):
    p=Nowhere();thing(p,code);return p.use
KIND=lambda t:one(msg('extra',25+len(parts(t))))                          # Single Techs, Dual Techs, Triple Techs
def codes():
    """our item number -> the DS's code"""
    out={}
    for v in [*foes.NEW_ITEMS,*(t<<12|k for t,(_,n) in foes.BASE.items() for k in range(n+1)),*range(0x5019,0x5025)]:
        n=foes.item(v)
        if n is not None:out.setdefault(n,v)
    return out
if __name__=='__main__':
    rom=bytearray((ROOT/'build'/'rooms.sfc').read_bytes());o=overlay(9);L=[struct.unpack_from('<10H',o,a-OV9+20*k) for a,n in LISTS for k in range(n)];bad=[]
    show=lambda p:print('\n'.join('|'+p.row(y)[1:31]+'|' for y in range(4,24))+'\n'+'='*32)
    for k,r in enumerate(L):
        p=Page(rom,0x1140+k);v=enemy(p,k,r)
        if v:bad.append((k,v))
        if k in(100,181,202,237):show(p)
    print('enemy pages with too many lines',len(bad),bad[:60]);bad=[]
    import encyclopages
    for k,(c,old) in enumerate(encyclopages.things(rom)):
        p=Page(rom,0x1236+k);v=thing(p,c)
        if v:bad.append((k,v))
        if k in(0,55,95,176,215,256):show(p)
    print('item pages with too many lines',bad);bad=[]
    for k in range(116):
        p=Page(rom,0x134d+k);v=tech(p,k+1)
        if v:bad.append((k,v))
        if k in(0,60,103):show(p)
    print('tech pages with too many lines',bad)
    for n in(0x110a,0x1114,0x1133,0x13c1,0x13cf,0x1414,0x1500,0x161a,0x161b,0x1805,0x1806,0x180d):
        try:p=Page(rom,n);print(hex(n),p.head.hex(' '),[p.row(y).strip() for y in range(28) if p.row(y).strip()])
        except Exception as x:print(hex(n),repr(x)[:80])
