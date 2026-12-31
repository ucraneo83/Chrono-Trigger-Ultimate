"""New equipment that protects or strikes back, seen in real fights (docs/GEAR.md): the Elemental Aegis against an element, the seven tenths of the Regal Gown, which mirror answers which
attack, and Nu Arcana's last hit point. t_shields.py [rom]"""
import sys,time;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from onefoe import patched
from emu import *
SRC=R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc');CONTROL=R/'work'/'control.sfc';SAVE=R/'work'/'seed08.srm';bad=0;e=None
def check(ok,what,*more):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',what,*more,flush=True)
def fight(foe,gear,seconds,each=None,strike=False,hp=20000,enough=None):
    """gear: person -> (helmet, armour, weapon, accessory). Gives what each person loses per hit, and what the enemies lose: (who struck, damage, points left)"""
    global e;t0=time.time()
    CONTROL.write_bytes(patched(SRC,foe))
    if e is None:e=Emu(CONTROL,SAVE)
    else:e.reload(CONTROL,SAVE)
    e.field();w=e.w;W=lambda a:w[a]|w[a+1]<<8
    for c in range(3):
        w[0x2612+0x50*c]=60
        for k,v in enumerate(gear.get(c,(0x7c,0x5b,(1,0x11,0x1f)[c],0x95))):w[0x2627+0x50*c+k]=v
        for a,v in ((3,999),(5,999),(7,99),(9,99)):w[0x2600+a+0x50*c]=v&255;w[0x2601+a+0x50*c]=v>>8
    e.warp(0x7e,8,11,300);assert w[0xaf0d]==foe,(hex(w[0xaf0d]),foe)
    foes=[q for q in range(3,11) if w[0xaf0d+q-3]!=0xff];assert len(foes)==2;taken={0:[],1:[],2:[]};given=[]
    def full():
        for q in range(3):w[0x5e30+0x80*q]=999&255;w[0x5e31+0x80*q]=999>>8
        for q in foes:
            for a in(0x5e30,0x5e32):w[a+0x80*q]=hp&255;w[a+1+0x80*q]=hp>>8
    full();e.run(2)
    for f in range(60*seconds):
        if each:each(w)
        e.run(1,*(['A'] if strike and f%14<3 else []));hit=False
        for q in range(3):
            h=W(0x5e30+0x80*q)
            if h<999:taken[q].append(999-h);hit=True
        for q in foes:
            h=W(0x5e30+0x80*q)
            if h<hp:given.append((W(0xb1f4)>>7,hp-h,h));hit=True
        if hit:full()
        if enough and enough(given):break
    e.keep();print(f'     fight with {foe}: {f//60} s of the game in {time.time()-t0:.0f} s, hits taken {[len(taken[q]) for q in range(3)]}, given {len(given)}',flush=True);return taken,given
# "Flea?" (240) does nothing but one magic attack with element 10; Schist (98) one blow with element 10 that is no magic
def ordinary(w):                                                                        # the same people with the Aegis's and the Gown's work undone
    for k in range(4):w[0x5e6c+k]=4
    w[0x5ed3]&=0xbb
def always(w):                                                                          # the mirrors strike back every time instead of one time in four
    for q in range(3):
        if w[0x5e7b+0x80*q]==25:w[0x5e7b+0x80*q]=100
G={0:(0x7c,0xea,1,0xf1),1:(0x7c,0xe9,0x11,0xef),2:(0x7c,0x5b,0x1f,0xbc)}                 # Aegis + Promethean Mirror (10) | Gown + Uranian Mirror (80) | Aresian Mirror (magic)
a,given=fight(240,G,240,always);b,_=fight(240,G,240,ordinary);who=lambda g:[sum(x[0]==q for x in g) for q in range(3)];mean=lambda l:sum(l)/max(1,len(l))
check(not a[0] and len(b[0])>5,'Elemental Aegis: magic with an element does nothing; hits without the zeros:',len(b[0]),b[0][:6])
check(len(a[1])>5 and len(b[1])>5 and set(a[1])<={d//10*7 for d in range(min(b[1])-2,max(b[1])+3)},'Regal Gown: seven tenths of magic, the tenth without its fraction as in both games',a[1][:6],b[1][:6])
n=who(given);check(n[0]==0 and n[1]>2 and n[2]>2,'mirrors against magic with element 10: that of its own element is silent, two answer',n,'hits taken',len(b[0]),len(a[1]),len(a[2]))
H={0:(0x7c,0x5b,1,0xf0),1:(0x7c,0x5b,0x11,0xf1),2:(0x7c,0x5b,0x1f,0xbc)}                 # Pontic (20) | Promethean (10) | Aresian (magic)
a,given=fight(98,H,240,always);n=who(given);check(n[0]>5 and n[1]==0 and n[2]==0 and min(map(len,a.values()))>5,'mirrors against a blow with element 10: the other element answers, its own and the one for magic do not',n,'hits taken',[len(a[q]) for q in range(3)])
def open_(w):
    for q in range(3,5):w[0x5e47+0x80*q]&=0xfc
def safe(w):
    for q in range(3,5):w[0x5e47+0x80*q]|=1
N={q:(0x7c,0x5b,(1,0x11,0x1f)[q],0xee) for q in range(3)}
_,g=fight(98,N,600,open_,True,9000,lambda g:len(g)>30 and any(x[2]==1 for x in g));one=[x for x in g if x[2]==1];own=[x for x in g if x[0]<3];check(len(one)>0 and len(one)<len(own)/2,'Nu Arcana: now and then the enemy is left with 1 point',len(one),'of',len(own))
_,g=fight(98,N,900,safe,True,9000,lambda g:len(g)>50);check(not [x for x in g if x[2]==1] and len(g)>30,'Nu Arcana: never when the enemy is safe from it',len(g),'blows')
e.contact('shields',3);sys.exit(bad>0)
