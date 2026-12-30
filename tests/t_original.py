"""Original enemies in an original room must fight as before: t_original.py rom enemy ...
Our hooks sit in instructions every fight uses, so a mistake there shows up here first (it did: tech 83 froze).
First the heroes only stand there, then they strike back, so that the rules for an enemy that is hit run too. Some enemies
wait quietly until then (Schist, Red Mudbeast; in the original as well), so only the second half must never fall silent."""
import sys;from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tests'),str(R/'src'/'dsport')]
from onefoe import patched
from emu import *
bad=0
for n in map(int,sys.argv[2:]):
    rom=ROOT/'work'/'control.sfc';rom.write_bytes(patched(sys.argv[1],n))
    e=Emu(rom,ROOT/'work'/'seed08.srm') if n==int(sys.argv[2]) else e
    if n!=int(sys.argv[2]):e.reload(rom,ROOT/'work'/'seed08.srm')
    e.field();w=e.w;W=lambda x:w[x]|w[x+1]<<8
    for p in range(3):w[0x2603+0x50*p:0x2607+0x50*p]=(999).to_bytes(2,'little')*2
    e.warp(0x7e,8,11,300);last=None;quiet=0;worst=[0,0];acts=[set(),set()];struck=0;foe=[0x5e30+0x80*k for k in range(3,11)]
    top={a:W(a) for a in foe if W(a) and w[a+2]|w[a+3]<<8==W(a)}
    for i in range(260):
        half=i>=130
        if i==130:quiet=0
        if half and i%2:e.tap('A');e.run(3)
        else:e.run(9)
        t=(W(0xb1d2),w[0xb18c],tuple(W(0x5e30+0x80*k) for k in range(11)));quiet=0 if t!=last else quiet+1
        worst[half]=max(worst[half],quiet);acts[half].add(w[0xb18c])
        for p in range(3):
            if W(0x5e30+0x80*p)<300:w[0x5e30+0x80*p:0x5e32+0x80*p]=(999).to_bytes(2,'little')
        for a,v in top.items():
            if W(a)<v:struck+=1;w[a:a+2]=v.to_bytes(2,'little')                                             # it stays alive
        last=(W(0xb1d2),w[0xb18c],tuple(W(0x5e30+0x80*k) for k in range(11)))
    ok=w[0xaf0d]==n and worst[1]<60 and struck>1;bad+=not ok
    print('PASS' if ok else 'FAIL','enemy',n,'alone',sorted(map(hex,acts[0])),'silent for',worst[0],'; struck',struck,'times',sorted(map(hex,acts[1])),'silent for',worst[1],flush=True)
sys.exit(bad)
