from grid29 import expand,encode

def battlefield(z,n):
 if n not in (564,570):return z
 # Two extra rows of floor under the party. Keep the centre of the exit at x=8.
 layers=bytearray(z[:12294]);props=expand(z)
 for y,src in ((12,10),(13,11),(14,12),(15,13),(16,14)):
  a=y*64+4;b=src*64+4
  for base in (6,4102,8198):
   layers[base+a:base+a+25]=z[base+b:base+b+25]
  props[a:a+25]=expand(z)[b:b+25]
 return bytes(layers+encode(props))
