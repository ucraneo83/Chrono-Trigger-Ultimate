"""What the DS's new equipment does in a real fight (docs/GEAR.md): the marks at the start, 777 of the Venus Bow, the MP digit of the Spellslinger, the quarter more of Master's Crown. t_gearfx.py [rom]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from emu import *
e=Emu(R/(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc'),R/'work'/'seed08.srm');e.field();w=e.w;W=lambda a:w[a]|w[a+1]<<8;base=e.save();bad=0
def check(ok,what,*more):
    global bad
    bad+=not ok;print('PASS' if ok else 'FAIL',what,*more,flush=True)
def fight(gear,mp=99,seconds=0):
    """gear: person -> (helmet, armour, weapon, accessory). Into the first fight of room 629; then blows for some seconds. Gives the hits: (who, damage)"""
    e.load(base)
    for c in range(3):
        w[0x2612+0x50*c]=60
        for k,v in enumerate(gear.get(c,(0x7c,0x5b,(1,0x11,0x1f)[c],0x95))):w[0x2627+0x50*c+k]=v
        for a,v in ((3,999),(5,999),(7,mp),(9,99)):w[0x2600+a+0x50*c]=v&255;w[0x2601+a+0x50*c]=v>>8
    e.warp(629,5,62,170)
    for k in ['UP']*6+['RIGHT']*5+['UP']*30:
        e.run(18,k,'B')
        if all(0<W(0x5e30+0x80*q)<=999 for q in range(3)):break
    else:check(False,'a fight begins');return []
    e.run(60);start=[bytes(w[0x5e2d+0x80*q:0x5ead+0x80*q]) for q in range(3)];hits=[]
    foes=[q for q in range(3,11) if w[0xaf0d+q-3]!=0xff and W(0x5e30+0x80*q)>9]
    for q in foes:                                                                      # they last long enough, and hit nobody dead
        for a in(0x5e30,0x5e32):w[a+0x80*q]=20000&255;w[a+1+0x80*q]=20000>>8
    e.run(4);last={q:W(0x5e30+0x80*q) for q in foes}
    for f in range(60*seconds):
        for q in range(3):w[0x5e30+0x80*q]=999&255;w[0x5e31+0x80*q]=999>>8;w[0x5e34+0x80*q]=mp;w[0x5e35+0x80*q]=0
        e.run(1,*(['A'] if f%14<3 else []))
        for q in foes:
            h=W(0x5e30+0x80*q)
            if h<last[q]:hits.append((W(0xb1f4)>>7,last[q]-h))
            last[q]=h
    return start,hits
at=lambda r,a:r[a-0x5e2d]
plain,_=fight({});N={0:(0xec,0xe9,1,0x94),1:(0xed,0xea,0x1c,0x95),2:(0x7c,0x5b,0x1f,0xf2)}
new,_=fight(N)
check(at(new[0],0x5e72)==min(95,at(plain[0],0x5e72)+20) and at(new[2],0x5e72)==min(95,at(plain[2],0x5e72)+20),"Dragon's Tear and Valor Crest: 20 more critical blows in a hundred",at(plain[0],0x5e72),at(new[0],0x5e72),at(new[2],0x5e72))
check(at(new[0],0x5e53)&0x44==0x44 and not at(plain[0],0x5e53)&0x44,'Regal Gown: both shields')
check(not any(at(new[1],a) for a in range(0x5e6c,0x5e70)) and at(plain[1],0x5e6c)==4,'Elemental Aegis: the four elements do nothing')
check(at(new[1],0x5e52)&0x80 and not at(plain[1],0x5e52)&0x80,"Angel's Tiara: Haste")
_,h=fight({1:(0x7c,0x5b,0x1c,0x95)},seconds=80);v=[d for q,d in h if q==1];check(len(v)>=3 and set(v)=={777},'Venus Bow: every blow 777',v)
low=[d for q,d in fight({2:(0x7c,0x5b,0x2b,0x95)},90,80)[1] if q==2];high=[d for q,d in fight({2:(0x7c,0x5b,0x2b,0x95)},95,80)[1] if q==2]
check(len(low)>=3 and len(high)>=3 and min(low)>0 and 5<sum(high)/len(high)/(sum(low)/len(low))<20,'Spellslinger: last digit 0 the plain damage, digit 5 ten times as much (critical blows double some)',low,high)
crown=[d for q,d in fight({2:(0xec,0x5b,0x2b,0x95)},90,80)[1] if q==2];check(len(crown)>=3 and sorted(crown)[0]>=sorted(low)[0]*1.1,"Master's Crown: a quarter more",crown)
sys.exit(bad>0)
