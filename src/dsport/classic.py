"""What the SNES game itself calls its things. The user's decision of 2026-12-31: everything the SNES had keeps the SNES's script and names; only what the DS added has the DS's. One place for all of it."""
import sys,collections
from functools import lru_cache
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import SNES
import snestext as st
LETTER={c:t for c,t in st.G.items() if c>=0xa0}
def name(a,n=11):
    """a name of the original's lists: letters only, without the little picture in front"""
    return ''.join(' ' if c==0xef else LETTER.get(c,'') for c in SNES[a:a+n] if c>=0xa0 and c!=0xff).strip()
ITEMS,TECHS,ENEMIES=0xc0b5e,0xc15c4,0xc6500
@lru_cache(None)
def items():return {k:t for k in range(1,0xf2) if (t:=name(ITEMS+11*k))}
@lru_cache(None)
def techs():return {k:t for k in range(117) if (t:=name(TECHS+11*k))}
@lru_cache(None)
def enemies():return {k:t for k in range(251) if (t:=name(ENEMIES+11*k))}
def word(a):return SNES[a]|SNES[a+1]<<8
def plain(a):
    """a text of the original, its words written out"""
    o=b'';z=st.read(a);i=0
    while i<len(z):
        c=z[i];n=1+st.ARGS.get(c,0)
        o+=st.WORDS[c-0x21] if 0x21<=c<=0x9f and n==1 else z[i:i+n];i+=n
    return o
PLACES,OLDPLACES=0x6f400,(0,91)              # names of places on the maps; the DS added 91 (Lost Sanctum) and 92 (Dimensional Vortex)
def place(i):return plain(0x60000|word(PLACES+2*i))
def letters(z):return ''.join(' ' if c==0xef else LETTER.get(c,'') for c in z)
# DS words for classic things, in texts that are new. (Checked one by one against all 1,055 new texts on 2026-12-31; "Monster" and "Raise" are ordinary words there.)
TERMS={'Megalixirs':'MegaElixirs','Megalixir':'MegaElixir','Haste Helm':'HasteHelm','Nova Armor':'NovaArmor','Frog Squash':'FrogSquash','Tyranno Lair':'Tyrano Lair','Site 32':'Lab 32','Primeval Blade':'AeonBlade','Mammoth Tusk':'FlintEdge',
       'Red Plate':'RedMail','Ruby Gun':'RubyGun','Ozzie the Great':'Great Ozzie','Electrocute':'Shock','Dark Matter':'DarkMatter','Dino Tail':'DinoTail','Melphyx':'Retinite','Strength Capsules':'PowerTabs','Magic Capsules':'MagicTabs',
       'Speed Capsules':'SpeedTabs','The Fiendlord, a hero':'Magus, a hero'}
@lru_cache(None)
def _patterns():
    import re;from text import CODES
    inv={v:k for k,v in CODES.items()};z=lambda t:b''.join(b'[\x11'+re.escape(bytes([inv[' ']]))+b']' if c==' ' else re.escape(bytes([inv[c]])) for c in t)
    return [(re.compile(z(a)),bytes(inv[c] for c in b)) for a,b in sorted(TERMS.items(),key=lambda q:-len(q[0]))]
def rename(b):
    """a new DS text (its own bytes) with the SNES's words for classic things"""
    for a,c in _patterns():b=a.sub(c,b)
    return b
clean=lambda t:__import__('re').sub(r'\{..\}','',t).strip()
def _swap(t,new):
    """a DS name with its codes, other letters"""
    old=clean(t);return t.replace(old,new,1) if old and old in t else t
@lru_cache(None)
def ds_items():
    """number in the DS's item list -> SNES item number, for the classic ones"""
    import foes;base={0:0,1:111,2:161,3:200,4:259,5:302};size={0:111,1:50,2:39,3:59,4:43,5:45};new=set(foes.NEW_ITEMS.values());out={}
    for t in range(6):
        for k in range(size[t]):
            n=foes.item(t<<12|k)
            if n is not None and n not in new and n in items() and n not in out.values():out[base[t]+k]=n
    return out
@lru_cache(None)
def words():
    """DS name -> SNES name of everything classic with a name of its own (no common words, none that stands for two things): for descriptions in the Extras"""
    import collections;from text import raw,show
    K=collections.defaultdict(set);L=lambda f:[clean(show(b)) for b in raw(f)]
    N=L('item');[K[N[i]].add(items()[n]) for i,n in ds_items().items() if i<len(N)];N=L('tech');[K[N[k]].add(t) for k,t in techs().items()];N=L('monster');[K[N[k]].add(t) for k,t in enemies().items()]
    N=[clean(show(b).replace(' / ',' ')) for b in raw('w_map')];[K[N[i]].add(letters(place(i))) for i in range(*OLDPLACES) if N[i] and not N[i].startswith("'")]
    return {a:next(iter(b)) for a,b in K.items() if a and len(b)==1 and a not in b and (' ' in a or len(a)>=7) and a not in COMMON}|TERMS
COMMON={'Monster','Servant','Soldier','Warrior','Guardian','Provoke','Confuse','Residence','Market','Tavern','Small Cave','Protect','Lightning','Gate Key','Mammon Machine','Chrono Trigger','Prehistoric Frog'}
@lru_cache(None)
def _say():
    import re
    return re.compile(r'(?<![A-Za-z])('+'|'.join(re.escape(a).replace(r'\ ','(?: | / )') for a in sorted(words(),key=len,reverse=True))+r')(?![A-Za-z])')
def say(t):
    """a text of the Extras with the SNES's names"""
    return _say().sub(lambda m:words()[m[1].replace(' / ',' ')],t)
DESCRIBE={'item_mes','item_mes2','tec_mes','ex_monspot','ex_montec','ex_itemget','ex_ending','ex_illust','ex_music','ex_movie','ex_map','atlas','start','extra','mon_tec'}
def over(name,L):
    """the texts of a DS file as the SNES version says them: text.msgs asks here. Lists of names by number, descriptions by their words"""
    L=list(L)
    if name=='item':
        for i,n in ds_items().items():
            if i<len(L):L[i]=_swap(L[i],items()[n])
    elif name=='tech':
        for k,t in techs().items():L[k]=_swap(L[k],t)
    elif name=='monster':
        for k,t in enemies().items():L[k]=_swap(L[k],t)
    elif name=='ex_mon':
        import struct,re,collections;from chips import overlay
        o=bytes(overlay(9));E={i:struct.unpack_from('<H',o,126328+20*i if i<158 else 124568+20*(i-160))[0] for i,t in enumerate(L) if t};N={i:enemies()[n] for i,n in E.items() if n in enemies()};C=collections.Counter(N.values())
        for i,t in N.items():
            old=clean(L[i]);m=re.search(r' \(.*\)$| \+ .*$',old);L[i]=L[i].replace(old,t+(m[0] if m and C[t]>1 else ''),1)
    elif name.startswith('ex_') or name in DESCRIBE:L=[say(t) for t in L]
    return L
if __name__=='__main__':
    print(len(items()),list(items().items())[:6],list(items().items())[-20:]);print(len(techs()),list(techs().values())[:12],list(techs().values())[-8:]);print(len(enemies()),list(enemies().values())[:10],list(enemies().items())[-10:])
