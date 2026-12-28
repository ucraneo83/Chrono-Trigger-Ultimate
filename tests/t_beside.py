"""Contact sheet of rooms at given spots: t_beside.py name rom room:x:y ..."""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from emu import *
e=Emu(sys.argv[2],ROOT/'work'/'seed08.srm');e.field();b=e.save()
for a in sys.argv[3:]:
    r,x,y=(int(v,0) for v in a.split(':'));e.load(b);e.warp(r,x,y,150);e.keep()
e.contact(sys.argv[1],6)
