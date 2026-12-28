"""Two fights that begin only when the party walks to them: 609 (a place in the corridor), 603 (an enemy that is there once in sixteen times). From the entrance on foot, by the pad; the fight won, the controls back.
t_walkfights.py [rom]"""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from play import *
p=Play(sys.argv[1] if len(sys.argv)>1 else 'build/rooms.sfc',R/'work'/'seed08.srm');e=p.e;w=e.w;e.field();w[0x2830:0x2850]=bytes([8]*7+[255]*0x19);bad=[]
for q in range(7):w[0x2603+0x50*q:0x260b+0x50*q]=(999).to_bytes(2,'little')*2+(99).to_bytes(2,'little')*2;w[0x2612+0x50*q]=w[0x260f+0x50*q]=w[0x2632+0x50*q]=99
base=e.save()
def fight(n):
    """the enemies are left with one point, the rest is done with A"""
    e.run(50);e.keep()
    for i in range(400):
        if w[0x12000]==n:return True
        for q in range(8):
            if w[0xaf0d+q]!=0xff and 1<p.W(0x5fb0+0x80*q)<65000:w[0x5fb0+0x80*q]=1;w[0x5fb1+0x80*q]=0
        for q in range(3):
            if 0<p.W(0x5e30+0x80*q)<700:w[0x5e30+0x80*q:0x5e32+0x80*q]=(999).to_bytes(2,'little')
        e.tap('A',wait=16)
    return False
def go(r,start,goals,scene,before=None):
    """walks to one of the cells (goals: cell -> the directions to push there, towards the enemy); scene: where the script puts the leader for the fight"""
    e.load(base);e.warp(r,*start,200);p.enter();n=w[0x12000];seen=[];ok=p.room()==r
    if before:before()
    def calm():
        for i in range(300):
            if w[0x12000]!=n:seen.append(p.cell());assert fight(n),(r,'a fight without end')
            elif p.control():return True
            else:e.tap('A',wait=12)
        return False
    for t in range(14):
        if not calm():ok=False;break
        if scene in seen:break
        way=p.floor().way(p.pos(),lambda q,i:(q[0]>>8,q[1]>>8) in goals)
        if way is None:ok=False;break
        for d,g in way:
            dx,dy=DIR[d];z=g[0] if dx else g[1];s=dx or dy;st=0
            while (z-(p.pos()[0] if dx else p.pos()[1]))*s>8 and st<30 and w[0x12000]==n and p.control():o=p.pos()[:2];e.run(1,d);st=st+1 if p.pos()[:2]==o else 0
            if not p.control() or w[0x12000]!=n or st>=30:break
        for d in goals[p.cell()] if not way and p.cell() in goals else ():e.run(12,d)
    ok=ok and scene in seen and p.control();e.keep();print('PASS' if ok else 'FAIL',r,'from',start,'fights with the leader at',seen,'controls',p.control(),'at',p.cell(),flush=True)
    if not ok:bad.append(r)
def show():
    c=bytes(w[0x12001:0x13800]);q=c.index(bytes.fromhex('90ac07b2'),p.W(0x12001+32*16));w[0x1180+32]=q&255;w[0x1181+32]=q>>8;e.run(20)      # the line that shows the rare enemy
go(609,(11,8),{(14,25):('UP','DOWN')},(14,26));go(603,(6,30),{(19,8):['UP']*2,(18,7):['RIGHT']*2,(20,7):['LEFT']*2},(19,5),show)
e.contact('t_walkfights',4);sys.exit(bool(bad))
