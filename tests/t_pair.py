"""Same spot in two rooms or ROMs, party hidden or not: t_pair.py name rom room:x:y"""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
n,rom,a=sys.argv[1:4];r,x,y=(int(v,0) for v in a.split(':'))
e=Emu(rom,ROOT/'work'/'seed08.srm');e.field();e.warp(r,x,y,170);print(n,hex(e.room()));e.shot(n)
