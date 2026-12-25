# Compares the board's streets with Auckland Transport's own route lines (official.py). Prints any corner point more than 150 m away
import sys,math,json,re
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from net import *
from official import P as OFF
def sd(z,a,b):
    l=d(a,b);t=0 if l==0 else max(0,min(1,((z[0]-a[0])*(b[0]-a[0])+(z[1]-a[1])*(b[1]-a[1]))/l/l));return d(z,(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
tot=bad=0
for r in R:
    c=r[0]
    if c not in OFF:continue
    q=r[3].split();G=[]
    for a,b in zip(q,q[1:]):
        k,o=edge(a,b);g=real(k,c);G.append(([tuple(x) for x in(g if o>0 else g[::-1])],k))
    out=[]
    for s in OFF[c].split(','):
        x,y=s.split();z=m((174+int(x)/1e4,-36-int(y)/1e4));e,k=min((min(sd(z,a,b) for a,b in zip(g,g[1:])),k) for g,k in G);tot+=1
        if e>150:out.append((round(e),s,k));bad+=1
    if out:print(c,out)
print('official points',tot,'more than 150 m off',bad)
