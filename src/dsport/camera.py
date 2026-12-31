"""The picture's place (command E7: its corner, column and row). The DS shows 12 rows, from the one below the given row on; the SNES shows 14, from the given row on.
Where the original game has the same order, its own place is used. In the DS's own rooms, and for orders only the DS has, the picture moves up or down by as little as
needed when the DS's rows lie inside the room and ours would not: else the map's other end or a strip of the neighbour room shows. (Row FF, which the DS uses for "row 0 at the very top", is the plainest case.)
Below the room only three lines of such a row are seen; where they are empty or go on like the row above, the picture stays (the Arena's hall; room 647, where the picture shakes).
The shapes of light (command FE) stand one dot lower on the DS; in the original's rooms they are the original's again."""
import sys,difflib;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from events import parse,JUMPS
TEXT={0xb8,0xbb,0xc0,0xc1,0xc2,0xc3,0xc4}
def _list(ev):
    n,ptr,c,at=parse(bytes(ev));P=sorted(at)
    return P,[bytes([c[p]]) if c[p] in TEXT or c[p] in(0xe7,0xfe) else bytes(c[p:p+at[p]-(c[p] in JUMPS)]) for p in P],c
def plain(layers,col,row):
    """nothing foreign in this row below a room? layers: (width, height, tile numbers)"""
    at=lambda L,r:[L[2][r%L[1]*L[0]+(col+i)%L[0]] for i in range(16)]
    return all(not any(at(L,row)) or at(L,row)==at(L,row-1) for L in layers if L[1]==layers[0][1])      # a smaller layer (haze, a pattern) repeats by itself
def inside(y,limits,col=0,layers=()):
    """the row for the SNES: y as the DS gives it, limits = the room's (left, top, right, bottom)"""
    top=y-256 if y>=0x80 else y
    if limits is None or limits[0]&128:return max(top,0)
    _,t,_,b=limits
    if b-t<13 or top+1<t or top+12>b:return max(top,0)                                # a room of fewer than 14 rows, or the DS too looks beyond the edge: a scene that means to
    if top+13>b and layers and plain(layers,col,top+13):return top
    return min(max(top,t),b-13)
def views(ev,original=None):
    """(position of the order in the script's bytes, column, row, the original's (column,row) or None)"""
    P,A,c=_list(ev);same={}
    if original is not None:
        Q,B,o=_list(original)
        for i,j,n in difflib.SequenceMatcher(None,B,A,autojunk=False).get_matching_blocks():
            for k in range(n):
                if A[j+k]==b'\xe7':q=Q[i+k];same[P[j+k]]=(o[q+1],o[q+2])
    return [(p+1,c[p+1],c[p+2],same.get(p)) for p,a in zip(P,A) if a==b'\xe7']
def lights(ev,original):
    """(position in the script's bytes, the original's 17 numbers) of every shape of light both games have there"""
    P,A,c=_list(ev);Q,B,o=_list(original)
    return [(P[j+k]+1,o[Q[i+k]+1:Q[i+k]+18]) for i,j,n in difflib.SequenceMatcher(None,B,A,autojunk=False).get_matching_blocks() for k in range(n) if A[j+k]==b'\xfe']
STILL=0x1a0      # the lift of the Ocean Palace: the DS moves the picture a row or two between its three fights; the original's stands still, and so does ours
def snes(ev,rooms,original=None,room=None):
    """the script with its camera places for the SNES; rooms: (limits, layers) of every room that runs it"""
    x=bytearray(ev)
    for p,col,row,o in views(ev,original):
        if o:x[p+1:p+3]=bytes(o)
        else:
            rows={inside(row,v,col,z) for v,z in rooms} or {inside(row,None)};near=row-256 if row>=0x80 else row
            x[p+2]=max(rows,key=lambda r:abs(r-near))
    if original is not None:
        for p,v in lights(ev,original):x[p+1:p+18]=v
        if room==STILL:
            first=next(o for _,_,_,o in views(ev,original) if o)
            for p,*_ in views(ev,original):x[p+1:p+3]=bytes(first)
    return bytes(x)
