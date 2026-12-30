"""The tables of extras.asm as they stand in a finished ROM, found through the code that reads them: for t_encyclo.py."""
import re
f=lambda a:a-0xc00000 if a>=0xc00000 else a
def _marks(rom):
    m=re.search(rb'\xc2\x20\xa5\x02\x0a\xaa\xbf(...)\xaa\xe2\x20\xbf(...)\xd0\x01\x6b',rom,re.S);assert m,'code of the marks not found';return [f(int.from_bytes(q,'little')) for q in m.groups()]
def marks(rom):
    """per room page the marks' upper left corners"""
    of,L=_marks(rom);out=[]
    for n in range(518):a=L+int.from_bytes(rom[of+2*n:of+2*n+2],'little');out.append([(rom[a+1+2*k],rom[a+2+2*k]) for k in range(rom[a])])
    return out
def era(rom):
    """per room page its era: .room in PageOpen"""
    m=re.search(rb'\xaa\xbf(...)\x29\xff\x00\x8f...\xa6\x1a\xbf',rom,re.S);assert m,'code of the eras not found';a=f(int.from_bytes(m.group(1),'little'));return list(rom[a:a+518])
