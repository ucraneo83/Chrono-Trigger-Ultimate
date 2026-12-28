"""Learn the tables from half of the shared rooms, test on the other half, and the reverse."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from convert import *
A=list(align());P=[[(a,b) for t,i,j,k,l in ops if t=='equal' for a,b in zip(S[i:j],D[k:l])] for r,S,D,ops in A]
for k in (0,1):
    T=Tables([p for i,q in enumerate(P) if i%2==k for p in q]);same=diff=need=0
    for i,q in enumerate(P):
        if i%2==k:continue
        for a,b in q:
            try:x=T(b)
            except Need:need+=1;continue
            if (x[:-1]==a[:-1] if a[0] in JUMPS else x==a):same+=1
            else:diff+=1
    n=sum(len(A[i][1]) for i in range(len(A)) if i%2!=k);print(f'unseen rooms {sum(i%2!=k for i in range(len(A)))}: SNES commands {n}, identical {same} ({100*same/n:.2f}%), different {diff}, entry not learned {need}')
