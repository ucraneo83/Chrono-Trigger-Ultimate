"""Reading and writing the SNES game's dialogue strings."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from roms import *
L='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
G={0xA0+i:c for i,c in enumerate(L)};G.update({0xDE:'!',0xDF:'?',0xE0:'/',0xE1:'“',0xE2:'”',0xE3:':',0xE4:'&',0xE5:'(',0xE6:')',0xE7:"'",0xE8:'.',0xE9:',',0xEA:'=',0xEB:'-',0xEC:'+',0xED:'%',0xEF:' ',0xF1:'…',0xF2:'*'})          # F2: our own sign (dialog.font), the original never uses it
ARGS={3:1,4:1,0x10:1,0x12:1}   # ours: 04 nn, centre a line with an item's name in it (names.asm, CentreItem; nn: how wide the rest is), and 10 nn, a line in condensed letters (condensed.py)
def word_table():
    """127 substrings for codes 21-9F: pointers at $DEFA00, each length + characters"""
    out=[]
    for i in range(127):
        p=0x1e0000+word(0x1efa00+2*i);out.append(SNES[p+1:p+1+SNES[p]])
    return out
WORDS=word_table()
def read(p,rom=SNES):
    """bytes of the string at p, without the end"""
    q=p
    while rom[q]:q+=1+ARGS.get(rom[q],0)
    return rom[p:q]
def show(b):
    o='';i=0
    while i<len(b):
        c=b[i]
        if 0x21<=c<=0x9f:o+=show(WORDS[c-0x21])
        elif c in G:o+=G[c]
        else:
            n=ARGS.get(c,0);o+='{'+b[i:i+1+n].hex(' ')+'}';i+=n
        i+=1
    return o
def table(ptr):
    """ptr: 24-bit address of a string table; [strings] up to the first pointer's target"""
    a=ptr&0x3fffff;n=(word(a)-(a&0xffff))//2;b=a&0x3f0000;return [b+word(a+2*i) for i in range(n)]
