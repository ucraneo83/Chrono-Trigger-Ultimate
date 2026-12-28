"""Python 3. Crea un guardado ampliado junto al original, sin sobrescribir."""
from pathlib import Path
import sys
def ampliar(src):
 src=Path(src)
 data=src.read_bytes()
 if len(data)!=8192:raise ValueError('Se requiere un archivo .srm de 8192 bytes.')
 dst=src.with_name(src.stem+'-128KiB.srm')
 with dst.open('xb') as f:f.write(data.ljust(131072,b'\0'))
 assert dst.read_bytes()==data.ljust(131072,b'\0')
 return dst
if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit('Uso: python AmpliarGuardado.py ChronoDS.srm')
 print(ampliar(sys.argv[1]))
