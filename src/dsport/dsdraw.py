"""Draws a DS room from the DS's own files (layers 1 and 2; no haze, no figures): the truth to compare the SNES picture with.
dsdraw.py room [x y] writes work/shots/ds_<room>.png (the part of 16 x 14 pieces from x, y, or all of it)"""
import sys,zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from chips import *;from restore import decode,dmap
def colours(room):
    z=ds(f'Map/Bg/BgPlt_{ds_room(room)[5]:04d}_ncl.bin')[8:];o=[]
    for i in range(0,352,2):v=int.from_bytes(z[i:i+2],'little');o.append(tuple((v>>s&31)*255//31 for s in (0,5,10)))
    return o
@lru_cache(None)
def layers(room):
    """per layer: (width, height in pixels, colour index per pixel with 0 = nothing, priority per pixel)"""
    d=ds_room(room);_,dims,L,C=decode(dmap(int.from_bytes(d[8:10],'little')));z=ds(f'PS_BIN/ChipTable/ChipTable_{chip_file(room):04d}.dat');out=[]
    for i in (0,1):
        w,h=dims[i];P=[bytearray(16*w) for _ in range(16*h)];Q=[bytearray(16*w) for _ in range(16*h)]
        for p,x in enumerate(L[i]):
            cx,cy=p%w,p//w;q=(cy%dims[0][1])*dims[0][0]+cx%dims[0][0];x+=256*(C[q][0]>>i&1)
            for k in range(4):
                b=z[12*x+3*k:][:3];t=tile(d[1],b[0]|(b[1]&3)<<8)
                if t==BLANK:continue
                r=(b[1]>>4)*16
                for yy in range(8):
                    ty=7-yy if b[1]&8 else yy;row=t[8*ty:8*ty+8]
                    if b[1]&4:row=row[::-1]
                    X=16*cx+8*(k&1);Y=16*cy+8*(k>>1)+yy;P[Y][X:X+8]=bytes(v and v+r for v in row);Q[Y][X:X+8]=bytes([b[2]&1]*8)
        out.append((16*w,16*h,P,Q))
    return out
def draw(room,x,y,w,h):
    """rows of RGB for the rectangle in pixels"""
    A,B=layers(room);c=colours(room);o=[]
    for Y in range(y,y+h):
        r=bytearray()
        for X in range(x,x+w):
            a=A[2][Y%A[1]][X%A[0]];b=B[2][Y%B[1]][X%B[0]];pa=A[3][Y%A[1]][X%A[0]];pb=B[3][Y%B[1]][X%B[0]]
            v=a if a and (pa or not(b and pb)) else b or a;r+=bytes(c[v] if v else (0,0,0))
        o.append(bytes(r))
    return o
def png(path,rows):
    import struct
    w,h=len(rows[0])//3,len(rows);k=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+k(b'IDAT',zlib.compress(b''.join(b'\0'+r for r in rows)))+k(b'IEND',b''))
if __name__=='__main__':
    r=int(sys.argv[1]);A=layers(r)[0];x,y=(int(v)*16 for v in sys.argv[2:4]) if len(sys.argv)>3 else (0,0);w,h=(256,224) if len(sys.argv)>3 else A[:2]
    png(ROOT/'work'/'shots'/f'ds_{r}.png',draw(r,x,y,w,h));print('drawn',r,w,h)
