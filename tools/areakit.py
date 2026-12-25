# Turns a short description of an area (places, streets, services) into what net.py and build.py need. Real roads come from official_areas.py: each
# service's own line is cut at its places, in order. The timetable is an estimate: first and last trip, usual gaps and a usual speed.
import os,sys
from official_areas import A as _OFF
XTR=dict(TRIM={},TRIM1={},OVER=[],ALONG={},SH={},LOOP=None,HUBS={},COL={},HUBAT=[],PIN={},V={},ALSO={},ALIAS={},SLIM=[],SIDE={},TAGN={})      # SIDE: which side of its stop a name goes. TAGN: how many times a route's number shows
def fixlanes(lane):pass
def _ll(s):return [(174+int(a)/1e4,-36-int(b)/1e4) for a,b in(q.split() for q in s.split(','))]
def _cut(P,Z):         # where along a line each place is, keeping their order
    T=L(P);st=max(20,T/900);S=[];s=0
    for a,b in zip(P,P[1:]):
        l=d(a,b);n=max(1,int(l/st));S+=[(s+l*i/n,(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)) for i in range(n)];s+=l
    S.append((s,P[-1]));best=[(d(q,Z[0])**2+.02*x,None) for x,q in S];tr=[best]
    for z in Z[1:]:
        m_=None;row=[]
        for i,(x,q) in enumerate(S):
            if m_ is None or tr[-1][i][0]<tr[-1][m_][0]:m_=i
            row.append((tr[-1][m_][0]+d(q,z)**2,m_))
        tr.append(row)
    i=min(range(len(S)),key=lambda i:tr[-1][i][0]);o=[]
    for row in tr[::-1]:o.append(S[i][0]);i=row[i][1] if row[i][1] is not None else i
    return o[::-1]
def _between(P,a,b):
    s=0;o=[]
    for x,y in zip(P,P[1:]):
        s+=d(x,y)
        if a+30<s<b-30:o.append(y)
    return o
def _trips(first,last,gaps,mins,shift):
    B=[(0,420),(420,540),(540,900),(900,1080),(1080,1200),(1200,1800)];o=[];t=first+shift
    while t<=last:
        i=next(i for i,(a,b) in enumerate(B) if t<b);g=gaps[i]
        if not g:t=B[i][1]+shift;continue
        o.append([round(t),round(mins*(1.15 if i in(1,3) else 1))]);t+=g
    return o
def area(places,streets,services,colours):
    for l in places.strip().split('\n'):
        a=l.split(None,5)
        if len(a)<5:continue
        N[a[0]]=dict(p=(174+int(a[1])/1e4,-36-int(a[2])/1e4),x=float(a[3]),y=float(a[4]))
        if len(a)>5:NAMES.append((a[0],a[5].strip()))
    for l in streets.strip().split('\n'):
        for q in l.split(';'):
            if q.strip():k,_,b=q.strip().partition('|');E[k]=[[],[tuple(map(float,z.split())) for z in b.split(',') if z.strip()]]
    COL.update(colours)
    for c,g,seq,line,first,last,gaps,speed,shift,*w in services:
        s=seq.split();P=[m(q) for q in _ll(_OFF[line])];Z=[m(N[k]['p']) for k in s]
        if d(P[0],Z[0])+d(P[-1],Z[-1])>d(P[-1],Z[0])+d(P[0],Z[-1]):P=P[::-1]
        S=_cut(P,Z);km=(S[-1]-S[0])/1000
        for a,b,x,y in zip(s,s[1:],S,S[1:]):
            r=_between(P,x,y);k=f'{a}-{b}'
            if k not in E:k=f'{b}-{a}';r=r[::-1]
            if k not in E:raise SystemExit(f'{c}: no street {a}-{b}')
            r=[(q[0]/K+174.77,q[1]/M-36.885) for q in r];V[f'{c}:{k}']=r
            if not E[k][0]:E[k][0]=r
        far=[(k,round(min(d(z,q) for q in _dense(P)))) for k,z in zip(s,Z)];far=[f for f in far if f[1]>250]
        if far and __name__!='x':print(c,'place far from its line',far)
        G=[float(x) for x in gaps.split()];h=lambda t:int(t.split(':')[0])*60+int(t.split(':')[1]);mins=km/speed*60
        R.append((c,g,COL[g],seq,km));TT[c]=[_trips(h(first),h(last),G,mins,shift),_trips(h(first)+4,h(last)+4,G,mins,shift)]
        if w:LABEL[c]=w[0]
def _dense(P):
    o=[]
    for a,b in zip(P,P[1:]):n=max(1,int(d(a,b)/60));o+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    return o+[P[-1]]
