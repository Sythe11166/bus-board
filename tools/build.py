# Draws the lines (parallel, true round corners), places the lights, names and route numbers, and writes busboard/network.js.
import itertools,json,math,re
from net import *
from timetable import trips,LATE
ST=.42;PITCH=.8;R0=1.15
lane=json.load(open(LANES));keys=list(E);KI={k:i for i,k in enumerate(keys)}
fixlanes(lane)
P={k:[p for i,p in enumerate(drawn(k)) if i==0 or p!=drawn(k)[i-1]] for k in E}
var=[(r[0],r[1],[edge(a,b) for a,b in zip(r[3].split(),r[3].split()[1:])]) for r in R]
def offline(segs):     # exact parallel lines: move each straight, then meet the next one where they cross
    out=[];L_=[]
    for a,b,o in segs:
        l=d(a,b);n=(-(b[1]-a[1])/l,(b[0]-a[0])/l);q=(a[0]+n[0]*o,a[1]+n[1]*o);w=(b[0]+n[0]*o,b[1]+n[1]*o);L_.append((q,w))
    pts=[L_[0][0]]
    for (p,q),(r,s) in zip(L_,L_[1:]):
        x1,y1=q[0]-p[0],q[1]-p[1];x2,y2=s[0]-r[0],s[1]-r[1];c=x1*y2-y1*x2
        if abs(c)<1e-6:
            assert d(q,r)<1e-6,('shift',q,r);continue
        t=((r[0]-p[0])*y2-(r[1]-p[1])*x2)/c;pts.append((p[0]+t*x1,p[1]+t*y1))
    return pts+[L_[-1][1]]
def arcs(p,offs):      # true circular corners, concentric for lines side by side; also the straights and corners as separate pieces
    o=[p[0]];pc=[]
    for i in range(1,len(p)-1):
        a,c,b=p[i-1],p[i],p[i+1];u=[(a[j]-c[j])/d(a,c) for j in(0,1)];v=[(b[j]-c[j])/d(b,c) for j in(0,1)]
        cr=(-u[0])*v[1]-(-u[1])*v[0];A=math.acos(max(-1,min(1,u[0]*v[0]+u[1]*v[1])));side=1 if cr>0 else -1
        r=max(.5,R0-side*offs[i-1]);t=min(r/math.tan(A/2),.46*d(a,c) if i>1 else .9*d(a,c),.46*d(b,c) if i<len(p)-2 else .9*d(b,c));r=t*math.tan(A/2)
        p0=[c[j]+u[j]*t for j in(0,1)];w=[u[j]+v[j] for j in(0,1)];h=math.hypot(*w);q=[c[j]+w[j]/h*r/math.sin(A/2) for j in(0,1)];a0=math.atan2(p0[1]-q[1],p0[0]-q[0]);tn=(math.pi-A)*side
        k=[(q[0]+r*math.cos(a0+tn*k/12),q[1]+r*math.sin(a0+tn*k/12)) for k in range(13)];pc+=[(0,[o[-1],k[0]]),(1,k)];o+=k
    return o+[p[-1]],pc+[(0,[o[-1],p[-1]])]
def trim(p,a,b):       # shorten a line at its start and end
    T=L(p);s=0;o=[at(p,a)[:2]]
    for x,y in zip(p,p[1:]):
        s+=d(x,y)
        if a+1e-6<s<T-b-1e-6:o.append(y)
    return o+[at(p,T-b)[:2]]
def near(p,z):
    b=(9,z,(1,0))
    for a,c in zip(p,p[1:]):
        l=d(a,c)
        if l<1e-9:continue
        t=max(0,min(1,((z[0]-a[0])*(c[0]-a[0])+(z[1]-a[1])*(c[1]-a[1]))/l/l));q=(a[0]+t*(c[0]-a[0]),a[1]+t*(c[1]-a[1]));e=d(q,z)
        if e<b[0]:b=(e,q,((c[0]-a[0])/l,(c[1]-a[1])/l))
    return b
def at(p,s):
    for a,b in zip(p,p[1:]):
        l=d(a,b)
        if s<=l and l:return(a[0]+s/l*(b[0]-a[0]),a[1]+s/l*(b[1]-a[1]),(b[0]-a[0])/l,(b[1]-a[1])/l)
        s-=l
    return(*p[-1],(p[-1][0]-p[-2][0])/d(p[-1],p[-2]),(p[-1][1]-p[-2][1])/d(p[-1],p[-2]))
NODES={r[0]:r[3].split() for r in R}
paths={};pieces={}
for c,g,s in var:
    segs=[]
    for k,o in s:
        p=P[k] if o>0 else P[k][::-1];off=lane[k][g]*ST*o
        segs+=[(a,b,off) for a,b in zip(p,p[1:])]
    if c==LOOP:(a,b,o)=segs[0];mid_=((a[0]+b[0])/2,(a[1]+b[1])/2);segs=[(mid_,b,o)]+segs[1:]+[(a,mid_,o)]      # a closed loop
    raw=offline(segs);dirs=[];offs=[]
    for a,b,f in segs:
        h=round(math.atan2(b[1]-a[1],b[0]-a[0]),4)
        if not dirs or dirs[-1]!=h:dirs.append(h);offs.append(f)
    assert len(raw)==len(offs)+1,(c,len(raw),len(offs))
    p,q=arcs(raw,offs);p=trim(p,*TRIM1[c]) if c in TRIM1 else trim(p,TRIM.get((g,NODES[c][0]),0),TRIM.get((g,NODES[c][-1]),0))
    paths[c]=(g,p);pieces[c]=q
groups=list(dict.fromkeys(r[1] for r in R));lights=[]
# LIGHTS. 1: one grid for the whole board, so lines side by side have their lights in step. 2: one in the middle of a corner.
# 3: never where another route's line crosses. 4: never two of one route closer than SMIN
CLEAR=.5;SMIN=.6
def crossed(g,z,h):
    for c,(q,p) in paths.items():
        if q==g:continue
        e,_,w=near(p,z)
        if e<CLEAR and (abs(w[0]*h[0]+w[1]*h[1])<.93 or e<.36):return True
    return False
# ENDS. Every line finishes on a grid spot, at least ENDC clear of any line crossing it, level with the lines beside it that finish at
# the same place, so its round end always shows whole
ENDC=.68;ENDS=[]
for c,(g,p) in paths.items():
    if c==LOOP:continue
    for e in(0,1):
        q=p if e==0 else p[::-1];l=d(q[0],q[1]);u=((q[1][0]-q[0][0])/l,(q[1][1]-q[0][1])/l);f=-1 if u[0]<-.01 or abs(u[0])<.01 and u[1]<0 else 1
        ENDS.append(dict(c=c,g=g,e=e,z=q[0],u=u,f=f,l=l,n=NODES[c][0 if e==0 else -1]))
def spot(E,k):         # the k-th grid spot inwards from the tip
    v=(E['u'][0]*E['f'],E['u'][1]*E['f']);s=(E['z'][0]*v[0]+E['z'][1]*v[1])/PITCH;n=(math.ceil(s-.001)+k) if E['f']>0 else (math.floor(s+.001)-k);t=(n-s)*PITCH*E['f'];return n,t,(E['z'][0]+t*E['u'][0],E['z'][1]+t*E['u'][1])
def clear(E,z):
    for c,(g,p) in paths.items():
        if g==E['g']:continue
        a,q,h=near(p,z);same=abs(h[0]*E['u'][0]+h[1]*E['u'][1])>.93
        if a<ENDC and (not same or a<.415):return False
        if same and a<.47 and min(d(q,p[0]),d(q,p[-1]))>.05 and crossed(g,q,h):return False      # the line beside it must be able to have a light there too
    return True
FULL={c:p for c,(g,p) in paths.items()}
def cut_():
    for E in ENDS:
        T=L(E['p0']);z=d(E['z'],E['now']);g,p=paths[E['c']];E['t']=z
    for c in {E['c'] for E in ENDS}:
        a={E['e']:E['t'] for E in ENDS if E['c']==c};paths[c]=(paths[c][0],trim(next(E['p0'] for E in ENDS if E['c']==c),a[0],a[1]))
for E in ENDS:E['p0']=paths[E['c']][1];E['k']=0;E['now']=spot(E,0)[2]
cut_()
for _ in range(4):
    for E in ENDS:
        while not clear(E,spot(E,E['k'])[2]):
            E['k']+=1
            if spot(E,E['k'])[1]>E['l']:print('no room to finish',E['c'],E['n']);E['k']-=1;break
    for E in ENDS:     # level with its neighbours
        for F in ENDS:
            if E is F or E['n']!=F['n'] or abs(E['u'][0]*F['u'][0]+E['u'][1]*F['u'][1]-1)>.01:continue
            w=(F['z'][0]-E['z'][0],F['z'][1]-E['z'][1])
            if abs(w[0]*E['u'][1]-w[1]*E['u'][0])<1.3:
                while (spot(E,E['k'])[0]-spot(F,F['k'])[0])*E['f']<0:E['k']+=1
    for E in ENDS:E['now']=spot(E,E['k'])[2]
    cut_()
# INTERCHANGES at places where lines only pass each other: worked out here. Each line gets a stop, side by side or in one straight run
def onpath(g,z):return min((near(p,z) for c,(q,p) in paths.items() if q==g),key=lambda a:a[0])
def meets(g,z,v):      # where a route crosses the straight through z heading v, and the spot one step along it from z
    o=[]
    for c,(q,p) in paths.items():
        if q!=g:continue
        for a,b in zip(p,p[1:]):
            l=d(a,b)
            if l<.3:continue           # straights only, never on a corner
            h=((b[0]-a[0])/l,(b[1]-a[1])/l);k=v[0]*h[1]-v[1]*h[0]
            if abs(k)<1e-6:
                if abs((z[0]-a[0])*h[1]-(z[1]-a[1])*h[0])<.01:o+=[(z[0]+v[0]*f,z[1]+v[1]*f) for f in(ST,-ST) if near([a,b],(z[0]+v[0]*f,z[1]+v[1]*f))[0]<.01]
                continue
            t=((a[0]-z[0])*h[1]-(a[1]-z[1])*h[0])/k;y=(z[0]+t*v[0],z[1]+t*v[1])
            if near([a,b],y)[0]<.005:o.append(y)
    return o
DIR=[(1,0),(0,1),(.5**.5,.5**.5),(.5**.5,-.5**.5)]
busy=lambda z,gs:sum(max(0,.42-e) for e in (min(near(p,z)[0] for q,p in paths.values() if q==g) for g in groups if g not in gs))
def over_(a,b,gs):     # other lines a link would run across
    n=0
    for g in groups:
        if g not in gs and any(near(p,(a[0]+(b[0]-a[0])*t/10,a[1]+(b[1]-a[1])*t/10))[0]<.12 for q,p in paths.values() if q==g for t in range(1,10)):n+=1
    return n
for k,gs in MEET.items():
    c0=(N[k]['x'],N[k]['y']);best=None;taken=[m_[1:] for M_ in HUBS.values() for m_ in M_]
    for first in gs:
        for q,p in paths.values():
            if q!=first:continue
            T=L(p)
            for i in range(int(T/.1)):
                X,Y,hx,hy=at(p,i*.1)
                if d((X,Y),c0)>2.6 or min(abs(hx),abs(hy),abs(abs(hx)-abs(hy)))>.01:continue
                have=[(first,(X,Y))];cst=.35*d((X,Y),c0)+6*busy((X,Y),gs);left_=[g for g in gs if g!=first]
                while left_:
                    o=[]
                    for g in left_:
                        for _,z in have:
                            for v in DIR:
                                for y in meets(g,z,v):
                                    l=d(z,y)
                                    if l>2.8 or any(d(y,w)<ST-.005 for _,w in have):continue
                                    o.append((l+.35*d(y,c0)+6*busy(y,gs)+3*over_(z,y,gs)+(2 if .43<l<.55 else 0),g,y))
                    if not o:break
                    w_,g,y=min(o);cst+=w_;have.append((g,y));left_.remove(g)
                    if best and cst>best[0]:break
                if left_ or any(d(y,t)<.7 for _,y in have for t in taken):continue
                if best is None or cst<best[0]-1e-9:best=(cst,have)
    if not best:print('no straight way to join',k,gs);continue
    HUBS[k]=[(g,round(y[0],4),round(y[1],4)) for g,y in best[1]];print('joined',k,round(best[0],2),HUBS[k])
for E in ENDS:
    B_=[q for q in HUBS.get(E['n'],[]) if q[0]==E['g']]
    for g,x,y in sorted(B_,key=lambda q:d(q[1:],E['z']))[:1]:
        q=paths[E['c']][1];q=q if E['e']==0 else q[::-1];w=(x-q[0][0],y-q[0][1]);t=w[0]*E['u'][0]+w[1]*E['u'][1];off_=abs(w[0]*E['u'][1]-w[1]*E['u'][0])
        if off_>.02:print('stop off its line',E['n'],g,'is at',[round(a,3) for a in q[0]],'heading',[round(a,2) for a in E['u']],'off by',round(off_,3));continue
        if t<0:pieces[E['c']].append((0,[(x,y),q[0]]))
        q=[(x,y)]+(q if t<-1e-6 else trim(q,t,0)[1:]);paths[E['c']]=(g,q if E['e']==0 else q[::-1]);E['now']=(x,y)
for k,M_ in HUBS.items():     # the stops of lines that pass through sit exactly on them
    for i,(g,x,y) in enumerate(M_):
        e,q,_=min((near(p,(x,y)) for a,p in paths.values() if a==g),key=lambda a:a[0]);M_[i]=(q[0],q[1],g)
        if e>.02:print('stop off its line',k,g,round(e,3),q)
CAPS=[]
for E in ENDS:
    if any(q==E['g'] and c!=E['c'] and near(p,E['now'])[0]<.1 and min(d(E['now'],p[0]),d(E['now'],p[-1]))>.05 for c,(q,p) in paths.items()):continue   # another branch of the same route carries on
    if not any(k[0]==groups.index(E['g']) and d(k[1:],E['now'])<.05 for k in CAPS):CAPS.append([groups.index(E['g']),round(E['now'][0],3),round(E['now'][1],3)])
isend=lambda w:any(k[0]==groups.index(w[1]) and d(k[1:],w[0])<.02 for k in CAPS) or any(g==w[1] and d((x,y),w[0])<.02 for M_ in HUBS.values() for x,y,g in M_)
# LIGHTS. Every line has one about every STEP, all the way along, so a bus always has a light close by. Lines side by side share rows, and a
# crossing falls midway between two lights. Corners get theirs first; the straights between are then filled as evenly as they can be
STEP=.8;BLOCK=.4
heads=lambda a,b:(lambda l,u:(u,1) if not(u[0]<-.01 or abs(u[0])<.01 and u[1]<0) else ((-u[0],-u[1]),-1))(d(a,b),((b[0]-a[0])/d(a,b),(b[1]-a[1])/d(a,b)))
links_=[(M_[a][:2],M_[b][:2]) for M_ in HUBS.values() for a in range(len(M_)) for b in range(a) if .5<d(M_[a][:2],M_[b][:2])<3.5 and not any(d(M_[a][:2],m[:2])+d(m[:2],M_[b][:2])<d(M_[a][:2],M_[b][:2])+.01 for m in M_ if m not in(M_[a],M_[b])) and min(abs(M_[a][0]-M_[b][0]),abs(M_[a][1]-M_[b][1]),abs(abs(M_[a][0]-M_[b][0])-abs(M_[a][1]-M_[b][1])))<.01]
stops_=[(m[:2],m[2]) for M_ in HUBS.values() for m in M_]
def blocked(g,z,h):    # another line, an interchange link or another line's stop is in the way
    for c,(q,p) in paths.items():
        if q==g:continue
        e,_,w=near(p,z);same=abs(w[0]*h[0]+w[1]*h[1])>.93
        if e<(.36 if same else BLOCK):return True
    return any(near(k,z)[0]<.3 for k in links_) or any(q!=g and d(z,m)<.4 for m,q in stops_)
FIX=[]                                                 # lights that are set: ends, interchange stops, then corners  [spot, route, service, corner?, heading]
def fix(z,g,c,k,h):
    if not any(w[1]==g and d(w[0],z)<.02 for w in FIX):FIX.append([tuple(z),g,c,k,h])
for M_ in HUBS.values():
    for x,y,g in M_:
        c,p=next((c,p) for c,(q,p) in paths.items() if q==g and near(p,(x,y))[0]<.02);fix((x,y),g,c,0,near(p,(x,y))[2])
for E in ENDS:
    g,p=paths[E['c']]
    if [groups.index(g),round(E['now'][0],3),round(E['now'][1],3)] in CAPS:fix(E['now'],g,E['c'],0,near(p,E['now'])[2])
cor=[]
for c,(g,p) in paths.items():
    for corner,k in pieces[c]:
        if not corner or L(k)<.3 or near(p,k[6])[0]>.02 or any(w[1]==g and d(w[0],k[6])<.05 for w in cor):continue
        cor.append([k[6],g,c,1,near(p,k[6])[2],k])
def forked(w):         # another branch of the same route carries straight on here
    return any(q==w[1] and .03<near(p,w[0])[0]<.6 for q,p in paths.values())
alone=lambda w:not any(v is not w and v[1]!=w[1] and d(v[0],w[0])<.75 and abs(v[4][0]*w[4][0]+v[4][1]*w[4][1])>.9 for v in cor)
ok=[w for w in cor if not blocked(w[1],w[0],w[4]) and not forked(w) and not any(v[1]==w[1] and d(v[0],w[0])<.62 for v in FIX)]
for w in sorted(ok,key=lambda w:-L(w[5])):
    if not any(v[1]==w[1] and d(v[0],w[0])<.62 for v in FIX):fix(w[0],w[1],w[2],1,w[4])
# the straights: [route, service, heading, sideways place, from, to, distance back to the light before it, distance on to the light after it]
RUN=[]
for c,(g,p) in paths.items():
    for n,(corner,k) in enumerate(pieces[c]):
        if corner:continue
        a,b=k
        if d(a,b)<.02:continue
        v,f=heads(a,b);T=d(a,b);w=v[0]*a[1]-v[1]*a[0]
        # only the part that is still drawn
        ts=[t/200 for t in range(201) if near(p,(a[0]+t/200*(b[0]-a[0]),a[1]+t/200*(b[1]-a[1])))[0]<.012]
        if not ts:continue
        lo,hi=ts[0],ts[-1];a,b=[(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])) for t in(lo,hi)]
        def beyond(m):     # how far past this straight the next set light is, round the corner
            if not 0<=m<len(pieces[c]) or not pieces[c][m][0]:return None
            q=pieces[c][m][1];return L(q)/2 if any(w_[1]==g and d(w_[0],q[6])<.05 for w_ in FIX) else L(q)/2+.4
        A_,B_=beyond(n-1),beyond(n+1);u0=a[0]*v[0]+a[1]*v[1];u1=b[0]*v[0]+b[1]*v[1]
        if f<0:u0,u1,A_,B_=u1,u0,B_,A_
        RUN.append([g,c,v,w,u0,u1,A_,B_])
M=[]                                                   # one entry for a route even when several of its services share the straight
for r in RUN:
    for y_ in M:
        if y_[0]==r[0] and abs(y_[2][0]-r[2][0])+abs(y_[2][1]-r[2][1])<.01 and abs(y_[3]-r[3])<.02 and r[4]<y_[5]+.05 and y_[4]<r[5]+.05:
            if r[4]<y_[4]-.01:y_[4],y_[6]=r[4],r[6]
            if r[5]>y_[5]+.01:y_[5],y_[7]=r[5],r[7]
            break
    else:M.append(list(r))
SEG=[]                                                 # split at the lights already set on it
for g,c,v,w,u0,u1,A_,B_ in M:
    at_=sorted({round(z[0]*v[0]+z[1]*v[1],4) for z,q,_,_,_ in FIX if q==g and abs(v[0]*z[1]-v[1]*z[0]-w)<.03 and u0-.03<=z[0]*v[0]+z[1]*v[1]<=u1+.03});cutp=[u0]+at_+[u1]
    for n,(x,y) in enumerate(zip(cutp,cutp[1:])):
        if y-x>.01:SEG.append(dict(g=g,c=c,v=v,w=w,lo=x,hi=y,a=(0 if n>0 else A_ if A_ is not None else .4),b=(0 if n<len(cutp)-2 else B_ if B_ is not None else .4)))
left=set(range(len(SEG)));BUN=[]                       # straights that run side by side
while left:
    q=[left.pop()];b=[]
    while q:
        i=q.pop();b.append(SEG[i]);s_=SEG[i]
        for k in [k for k in left if abs(SEG[k]['v'][0]-s_['v'][0])+abs(SEG[k]['v'][1]-s_['v'][1])<.01 and abs(SEG[k]['w']-s_['w'])<.47 and SEG[k]['lo']<s_['hi']+(.01 if SEG[k]['g']==s_['g'] else -.05) and s_['lo']<SEG[k]['hi']+(.01 if SEG[k]['g']==s_['g'] else -.05)]:left.discard(k);q.append(k)
    BUN.append(b)
def cost(g):return 60+200*(.55-g) if g<.55 else ((g-STEP)/STEP)**2*(4 if g<STEP else 6)+(8*(g-1.15) if g>1.15 else 0)
G_=.04;S=list(FIX)
for b in BUN:
    lo,hi=min(s_['lo'] for s_ in b),max(s_['hi'] for s_ in b);us=sorted({round(lo+i*G_,4) for i in range(int((hi-lo)/G_)+1)}|{s_[k] for s_ in b for k in('lo','hi') if (s_['a'] if k=='lo' else s_['b'])==0})
    pos=lambda s_,u:(u*s_['v'][0]-s_['w']*s_['v'][1],u*s_['v'][1]+s_['w']*s_['v'][0])
    BL=[[(u<s_['lo']-1e-6 or u>s_['hi']+1e-6) or blocked(s_['g'],pos(s_,u),s_['v']) for u in us] for s_ in b]
    INF=1e9;n=len(us);best=[INF]*(n+1);back=[None]*(n+1)
    def step(u0,u1,i1):   # the cost of going from one row to the next, over every line
        t=0
        for s_,B_ in zip(b,BL):
            L0=s_['lo']-s_['a'];H=s_['hi']+s_['b'];p_=u0 if u0 is not None and u0>=s_['lo']-1e-6 else L0
            if u0 is not None and u0>s_['hi']+1e-6:continue
            if u1 is None or u1>s_['hi']+1e-6:     # it ends before the next row
                g=H-p_
                if g<.02:continue
                t+=cost(g) if g>.02 else 0
            elif u1>=s_['lo']-1e-6:
                on=(s_['a']==0 and u1-s_['lo']<.02) or (s_['b']==0 and s_['hi']-u1<.02)
                if on:t+=-.3 if s_['a']==0 and u1-s_['lo']<.02 else cost(u1-p_)
                else:t+=cost(u1-p_)+(2.5 if B_[i1] else 0)
        return t
    for i in range(n):
        best[i]=step(None,us[i],i)
        for k in range(i-1,-1,-1):
            if us[i]-us[k]>4:break
            if us[i]-us[k]<.4 :continue
            v_=best[k]+step(us[k],us[i],i)
            if v_<best[i]:best[i]=v_;back[i]=k
    e_=min(range(n),key=lambda i:best[i]+step(us[i],None,None))
    if step(None,None,None)<=best[e_]+step(us[e_],None,None):continue
    while e_ is not None:
        for s_,B_ in zip(b,BL):
            if not B_[e_]:
                z=pos(s_,us[e_])
                c_=next((c for c,(q,p) in paths.items() if q==s_['g'] and near(p,z)[0]<.02),None)
                if c_ and not any(d(w_[0],z)<(.5 if w_[1]==s_['g'] else .41) for w_ in S):S.append([z,s_['g'],c_,0,s_['v']])
        e_=back[e_]
# any stretch still too long gets a light of its own wherever there is room for one, as near the middle as it can be
def along(p,z):
    s_=0
    for a,b in zip(p,p[1:]):
        if d(a,b)>1e-9 and abs(d(a,z)+d(z,b)-d(a,b))<.004:return s_+d(a,z)
        s_+=d(a,b)
def room(g,z,h):       # how far the nearest thing in the way is
    e=min([near(p,z)[0]*(1 if abs(near(p,z)[2][0]*h[0]+near(p,z)[2][1]*h[1])<.93 else 1.15) for q,p in paths.values() if q!=g]+[near(k,z)[0]+.1 for k in links_]+[d(z,m_)-.05 for m_,q in stops_ if q!=g]+[9]);return e
def gaps_(p,g):
    q=sorted(t for t in (along(p,w[0]) for w in S if w[1]==g) if t is not None);return list(zip(q,q[1:]))
for _ in range(4):
    for c,(g,p) in paths.items():
        for x,y in gaps_(p,g):
            if y-x<1.25:continue
            o=[]
            for i in range(int((y-x)/.04)):
                t=x+i*.04
                if t-x<.62 or y-t<.62:continue
                X,Y,hx,hy=at(p,t);r_=room(g,(X,Y),(hx,hy))
                if r_<.345 or any(d(w[0],(X,Y))<(.6 if w[1]==g else .415) for w in S):continue
                n=max(2,round((y-x)/STEP));o.append((min(abs(t-x-k*(y-x)/n) for k in range(1,n))-min(r_,.45),(X,Y),(hx,hy)))
            if o:_,z,h=min(o);S.append([z,g,c,0,h])
S=[w[:5]+[0] for w in S];C=[]
for z,g,c,_,h,_ in S+C:
    best=None                                          # which street, and how far along it
    for v_,h_,s in var:
        if v_!=c:continue
        for k,o in s:
            pk=P[k];sk=offline([(x,y,lane[k][g]*ST) for x,y in zip(pk,pk[1:])]);e2=near(sk,z)[0]
            if best is None or e2<best[0]-1e-6:
                q3=near(pk,z)[1];s3=0
                for x,y in zip(pk,pk[1:]):
                    if abs(d(x,q3)+d(q3,y)-d(x,y))<1e-6:s3+=d(x,q3);break
                    s3+=d(x,y)
                best=(e2,k,o,s3/L(pk))
    _,k,o,f=best;h=near(paths[c][1],z)[2]      # the way its street runs, which the arrows go by
    lights.append([round(z[0],3),round(z[1],3),groups.index(g),KI[k],round(f,3),round(h[0]*o,3),round(h[1]*o,3)])
AUDIT=[]
for c,(g,p) in paths.items():                          # every line, end to end
    q=sorted(t for t in (along(p,l[:2]) for l in lights if l[2]==groups.index(g)) if t is not None);G=[y-x for x,y in zip(q,q[1:])];T=L(p)
    crowd=[]
    for x,y in zip(q,q[1:]):
        if y-x>1.25:
            z=at(p,(x+y)/2);cr=sorted({g2 for g2,p2 in paths.values() if g2!=g for k in range(int((y-x)/.05)) if near(p2,at(p,x+k*.05)[:2])[0]<.05});crowd.append((round(y-x,2),[round(v,1) for v in z[:2]],cr))
    AUDIT.append((c,round(T,1),len(q),round(sum(G)/len(G),2),round(max(G),2),round(q[0],2),round(T-q[-1],2),crowd));print(f'{c:4} length {T:5.1f}  lights {len(q):3}  usual gap {sorted(G)[len(G)//2]:.2f}  longest {max(G):.2f}  ends {q[0]:.2f} {T-q[-1]:.2f}  ',crowd)
print()
# INTERCHANGES. Stops that touch share an outline, and straight links join the rest
STOPR,LINKR,EDGE=.23,.08,.08                           # inside half widths of a stop and a link, and the outline
hubs={}
for k,M_ in HUBS.items():
    wide=[];thin=[];into=[0];out=set(range(1,len(M_)))
    while out:
        a,c=min(((a,c) for a in into for c in out),key=lambda e:d(M_[e[0]][:2],M_[e[1]][:2]));into.append(c);out.remove(c);p,q=M_[a][:2],M_[c][:2];(wide if d(p,q)<ST+.02 else thin).append([p,q])
        u,v=abs(p[0]-q[0]),abs(p[1]-q[1])
        if min(u,v,abs(u-v))>.01:print('link not straight',k,M_[a],M_[c])
    hubs[k]=(M_,wide,thin)
def rim(H_):           # points along an interchange's outline, for keeping names and numbers off it
    M_,wide,thin=H_;o=[]
    for p,r in [([m_[:2]]*2,STOPR+EDGE) for m_ in M_]+[(w,STOPR+EDGE) for w in wide]+[(t,LINKR+EDGE) for t in thin]:
        T=sum(d(a,q) for a,q in zip(p,p[1:]))
        for n in range(int(T/.15)+1):
            x,y=at(p,n*.15)[:2] if T else p[0];o+=[(x+r*math.cos(t/4*math.pi),y+r*math.sin(t/4*math.pi)) for t in range(8)]
    return list({(round(x/.12),round(y/.12)):(x,y) for x,y in o}.values())
RIM={k:rim(H_) for k,H_ in hubs.items()}
# NAMES. Each sits right beside the line (or hub) it belongs to: off every line, and never closer to a line that doesn't stop there
def onroute(g,z):      # the closest point of a route to a spot
    return min((near(p,z)[:2] for q,p in paths.values() if q==g),key=lambda a:a[0])[1]
samp=[]
for c,(g,p) in paths.items():
    T=L(p);samp+=[(*at(p,i*.2)[:2],g) for i in range(int(T/.2)+1)]
samp=list({(round(x,1),round(y,1),g):(x,y,g) for x,y,g in samp}.values())
samp+=[(k[1]+x,k[2]+y,groups[k[0]]) for k in CAPS for x in(-.2,0,.2) for y in(-.2,0,.2)]
rims=[(*z,k) for k,Q in RIM.items() for z in Q]
Z=.8;STOPS={k:{r[1] for r in R if k in r[3].split()} for k,_ in NAMES};where={};STOPS.update({k:v[2] for k,v in ALONG.items()})
spotof=lambda k:ALONG[k][0] if k in ALONG else (N[k]['x'],N[k]['y'])
gap=lambda b,q:math.hypot(max(b[0]-q[0],0,q[0]-b[2]),max(b[1]-q[1],0,q[1]-b[3]))
def spots(k,w):        # every way a name could sit, best first
    H=ICO/2 if k in TRAIN else .36*SIZE[k]
    c=spotof(k);A=[q[:2] for q in hubs[k][0]] if k in hubs else [onroute(g,c) for g in STOPS[k]];o=[]
    near_=[q for q in samp if min(abs(q[0]-a[0]) for a in A)<w+3 and min(abs(q[1]-a[1]) for a in A)<4];rn=[q for q in rims if min(abs(q[0]-a[0]) for a in A)<w+3 and min(abs(q[1]-a[1]) for a in A)<4]
    mine=[q for q in near_ if q[2] in STOPS[k] and d(q[:2],c)<4]
    for a in A:
        for dx,dy in((0,-1),(0,1),(1,0),(-1,0),(1,-1),(-1,-1),(1,1),(-1,1)):
            for r in [.3+.1*n for n in range(16)]:
                for sl in [.3*n for n in range(-7,8)]:
                    X=a[0]+dx*(r+w/2)+(sl if dx==0 else 0);Y=a[1]+dy*(r+H)+(sl*.6 if dy==0 else 0);b=(X-w/2,Y-H,X+w/2,Y+H)
                    hit=sum(b[0]-.25<q[0]<b[2]+.25 and b[1]-.24<q[1]<b[3]+.24 for q in near_)+sum(b[0]-.18<q[0]<b[2]+.18 and b[1]-.18<q[1]<b[3]+.18 for q in rn)
                    own=min(gap(b,q) for q in (RIM[k] if k in hubs else mine));other=min((gap(b,q) for q in near_ if q[2] not in STOPS[k]),default=9)
                    s=hit*20+min(gap(b,q) for q in A)*9+own*6+abs(sl)*(3.5 if dy==0 else 1.6)+(3 if dx and dy else 0)+(1.2 if dy and not dx else 0)+(12 if other<own+.12 and k not in hubs else 0)
                    o.append((s,X,Y,b,hit,round(own,2),round(other,2)))
    o.sort(key=lambda v:v[0]);return o[:400]
CW={' ': 0.252, '-': 0.46, 'A': 0.728, 'B': 0.659, 'C': 0.737, 'E': 0.605, 'G': 0.749, 'H': 0.746, 'I': 0.277, 'K': 0.703, 'L': 0.565, 'M': 0.922, 'N': 0.759, 'O': 0.769, 'P': 0.645, 'Q': 0.773, 'R': 0.652, 'S': 0.65, 'T': 0.66, 'U': 0.736, 'W': 1.02, 'a': 0.574, 'b': 0.624, 'c': 0.583, 'd': 0.624, 'e': 0.591, 'f': 0.389, 'g': 0.625, 'h': 0.612, 'i': 0.262, 'k': 0.569, 'l': 0.262, 'm': 0.9, 'n': 0.612, 'o': 0.609, 'p': 0.624, 'r': 0.397, 's': 0.549, 't': 0.353, 'u': 0.612, 'v': 0.587, 'w': 0.839, 'y': 0.588, 'ā': 0.574, 'Ō': 0.769,'D':.722,'F':.588,'J':.58,'V':.728,'X':.72,'Y':.713,'Z':.652,'j':.262,'q':.624,'x':.569,'z':.566,'ē':.591,'ī':.262,'ō':.609,'ū':.612,'Ā':.728,'Ē':.605,'Ī':.277,'Ū':.736,"'":.326,'/':.379,'0':.65}   # letter widths in Inter SemiBold
ICO=.96;TW={k:sum(CW[ch] for ch in t)*SIZE[k] for k,t in NAMES};CH={k:spots(k,TW[k]+(ICO+.22 if k in TRAIN else 0)+(ICO+.1 if k in FERRY else 0)) for k,t in NAMES}      # room for the train beside the name
for k,(x,y) in PUTN.items():
    w=TW[k]+(ICO+.22 if k in TRAIN else 0);CH[k]=[(-99,x+w/2,y,(x,y-ICO/2,x+w,y+ICO/2),0,.3,1)]
over=lambda b,c:not(b[2]+.3<c[0] or b[0]>c[2]+.3 or b[3]+.3<c[1] or b[1]>c[3]+.3)
for _ in range(4):     # settle them against each other
    for k,t in sorted(NAMES,key=lambda n:-CH[n[0]][0][0]):where[k]=min(CH[k],key=lambda v:v[0]+60*sum(over(v[3],where[q][3]) for q in where if q!=k))
lab=[[k,t,round(where[k][3][0]+TW[k]/2,2),round(where[k][2]+.28,2),'middle'] for k,t in NAMES];boxes=[(b[0]-.45,b[1]-.08,b[2]+.45,b[3]+.08) for b in (where[k][3] for k,_ in NAMES)]
for k,t in NAMES:
    v=where[k]
    if v[4] or v[5]>.6 or k not in hubs and v[6]<v[5]:print('name to look at:',t,'on a line' if v[4] else '',v[5],v[6])
# route numbers: spread evenly along each route, as a set, on clear stretches (the lights under a number are left out). A long branch gets one of its own
SP={c:[at(p,i*.2)[:2] for i in range(int(L(p)/.2)+1)] for c,(g,p) in paths.items()}
B=.72;PUT={}
def tagspots(g,p,lo,hi):   # every spot a number could sit on this stretch: (how much it touches, how far along, x, y, box)
    t=SH.get(g,g);w=len(t)*B*.62+.44;h=B*1.36;T=L(p);o=[];fork=[z for c,(q,p2) in paths.items() if q==g for z in SP[c] if near(p,z)[0]>.2]     # where the route splits
    for i in range(max(8,int(lo/.25)),min(int(T/.25)-8,int(hi/.25))+1):
        x0,y0,hx,hy=at(p,i*.25)
        if min(hx*q[2]+hy*q[3] for q in(at(p,max(0,i*.25-1)),at(p,min(T,i*.25+1))))<.99:continue     # never over a corner, it would look like the line stops
        for side in(1,-1,0):          # on the line, or beside it and touching it
            j=side*(abs(hy)*w/2+abs(hx)*h/2+.27);x,y=x0-hy*j,y0+hx*j;b=(x-w/2,y-h/2,x+w/2,y+h/2)
            if not all(b[2]<c[0] or b[0]>c[2] or b[3]+.12<c[1] or b[1]-.12>c[3] for c in boxes):continue
            o.append((sum(b[0]-.14<z[0]<b[2]+.14 and b[1]-.14<z[1]<b[3]+.14 for z in OTH[g]+fork)*2+(0 if side else 9)+40*sum(b[0]-.2<l[0]<b[2]+.2 and b[1]-.2<l[1]<b[3]+.2 for l in lights),i*.25,x,y,b))
    return o
OTH={g:[(k[1]+x,k[2]+y) for k in CAPS for x in(-.2,0,.2) for y in(-.2,0,.2) for _ in range(9)]+[z for z in rims for _ in range(9)]+[q for c2,(q2,p2) in paths.items() if q2!=g for q in SP[c2]] for g in groups}
clash=lambda b,g:sum(not(b[2]+.7<c[4][0] or b[0]>c[4][2]+.7 or b[3]+.2<c[4][1] or b[1]>c[4][3]+.2) for q,v in PUT.items() if q!=g for c in v)
ROUTE={}
for g in groups:
    ps=sorted((p for q,p in paths.values() if q==g),key=L,reverse=True);main=ps[0];T=L(main);loop=d(main[0],main[-1])<1
    n=2 if loop else max(1,min(4,round(T/19.6)));gp=T/n;sets=[]
    c=tagspots(g,main,0,T);ref=[at(main,i*.4)[:2] for i in range(int(T/.4)+1)];br=[]
    for p in ps[1:]:      # stretches of the other paths that leave the main one
        run=[]
        for i in range(int(L(p)/.4)+2):
            z=at(p,min(i*.4,L(p)))[:2]
            if i*.4<=L(p) and min(d(z,r) for r in ref)>1:run.append(i*.4)
            else:
                if run and run[-1]-run[0]>7:br.append((run[-1]-run[0],tagspots(g,p,run[0],run[-1]),(run[0]+run[-1])/2))
                run=[]
        ref+=[at(p,i*.4)[:2] for i in range(int(L(p)/.4)+1)]
    ROUTE[g]=(T,loop,n,gp,c,br)
def place(g):
    T,loop,n,gp,c,br=ROUTE[g];best=None
    for off in([0,.25,.5,.75] if loop else [0]):
        P=[]
        for a in range(n):      # the best side at each place along the line, then the best places
            q={}
            for z in c:
                v=(z[0]+30*clash(z[4],g)+8*((z[1]-(a+.5+off)%n*gp)/gp)**2,z)
                if z[1] not in q or v[0]<q[z[1]][0]:q[z[1]]=v
            P.append(sorted(q.values(),key=lambda v:v[0])[:22])
        for q in itertools.product(*P):
            s_=sorted(z[1] for _,z in q);G=[b-a for a,b in zip(s_,s_[1:])]+([T-s_[-1]+s_[0]] if loop else []);m_=gp
            if G and min(G)<4:continue
            v=sum(y for y,_ in q)+60*sum((x/m_-1)**2 for x in G)
            if best is None or v<best[0]:best=(v,[z for _,z in q],[round(x,1) for x in G])
    if n>1 and (best is None or best[2] and max(best[2])>1.7*min(best[2])):       # no even spread of that many: one fewer
        ROUTE[g]=(T,loop,n-1,T/(n-1),c,br);return place(g)
    o=best[1]
    for l_,k_,mid in br:
        k_=[z for z in k_ if all(d(z[2:4],y[2:4])>4 for y in o)]
        if k_:o=o+[min(k_,key=lambda z:z[0]+30*clash(z[4],g)+30*((z[1]-mid)/l_)**2)]
    PUT[g]=o;return best[2]
for _ in range(3):GAPS={g:place(g) for g in sorted(groups,key=lambda g:-len(SH.get(g,g)))}
print('gaps between numbers:',{SH.get(g,g):(round(ROUTE[g][0],1),v) for g,v in GAPS.items()})
bad_=[(g,v) for g,v in GAPS.items() if v and max(v)>=1.6*min(v)];print('numbers bunched up',bad_) if bad_ else None;assert all(max(v)<1.85*min(v) for _,v in bad_)
tags=[[groups.index(g),SH.get(g,g),round(z[2],2),round(z[3],2),round(z[4][2]-z[4][0],2),round(z[4][3]-z[4][1],2),z[0]] for g in groups for z in PUT[g]]
over=[(t[1],t[6]) for t in tags if t[6]>4.5];print('numbers touching another line:',over)
n0=len(lights);assert not any(abs(l[0]-t[2])<t[4]/2+.15 and abs(l[1]-t[3])<t[5]/2+.15 for t in tags for l in lights),'a number covers a light'
have={(l[2],l[3]) for l in lights};need={(groups.index(g),KI[k]) for c,g,s in var for k,_ in s};print('streets that lost their light:',[(groups[a],keys[b]) for a,b in need-have])
mind=min(d(a[:2],b[:2]) for i,a in enumerate(lights) for b in lights[:i]);print('lights',len(lights),'under numbers',n0-len(lights),'closest',round(mind,2))
NJ='../network.js'
USUAL=json.load(open('usual.json'))      # trip times for the four routes whose pages give none, and how the 24s' speed changes along the way
def whole(c):
    o=trips(c,USUAL.get(c))
    if c in('24B','24R'):
        for day in o:
            for w in(0,1):
                for q in day[w]:
                    k=min(USUAL[c][w],key=lambda k:abs(k[0]-q[0]));q.append([[round(a*q[1]/k[1],1),b] for a,b in k[2]])
    return [o[0],o[1],1 if o[2]==o[1] else o[2]]      # 1 = Sunday is the same as Saturday
TM={r[0]:whole(r[0]) for r in R}
pc=lambda p:'M'+'L'.join(f'{round(x,3):g} {round(y,3):g}' for x,y in p)
V=[]
for r in R:
    s=[]
    for a,b in zip(r[3].split(),r[3].split()[1:]):
        k,o=edge(a,b);g=real(k,r[0]);s.append([KI[k],o,[[round(x),round(y)] for x,y in(g if o>0 else g[::-1])]])
    q=r[3].split();V.append(dict(c=r[0],g=groups.index(r[1]),to=[q[-1],q[0]],s=s,t=TM[r[0]],**({'l':[LATE[r[0]][0],LATE[r[0]][1],TM[r[0]][0][LATE[r[0]][0]][-1][1]]} if r[0] in LATE else {})))
xs=[q[0] for _,p in paths.values() for q in p];ys=[q[1] for _,p in paths.values() for q in p];print('extent',min(xs),max(xs),min(ys),max(ys))
BR=[]
for g,c,a,b in OVER:
    p=paths[c][1];n=int(L(p)/.05);z=[at(p,i*.05)[:2] for i in range(n+1)];i,j=sorted(min(range(len(z)),key=lambda i:d(z[i],q)) for q in(a,b));BR.append([groups.index(g),pc(z[i:j+1])])
def bent(p,s):return any(abs(at(p,max(0,min(L(p),s+e)))[2]-at(p,s)[2])+abs(at(p,max(0,min(L(p),s+e)))[3]-at(p,s)[3])>.02 for e in(-.12,.12))
done=[(groups.index(g),a,b) for g,c,a,b in OVER];auto=[]
for ca,(ga,pa) in paths.items():
    for cb,(gb,pb) in paths.items():
        if ga==gb or groups.index(ga)>groups.index(gb):continue      # the later one is already on top
        T=L(pa);s=.3;Tb=L(pb)
        while s<T-.3:
            z=at(pa,s);e,q,h=near(pb,z[:2])
            if e<.03 and abs(h[0]*z[2]+h[1]*z[3])<.94 and bent(pa,s):
                sb=min((i*.05 for i in range(int(Tb/.05))),key=lambda i:d(at(pb,i)[:2],z[:2]))
                if (not bent(pb,sb) or(ga,gb)in BENDS) and not any(g==ga and d(u,z[:2])<1 for g,u in BELOW):
                    lo=hi=s
                    while lo>.05 and s-lo<1.1 and near(pb,at(pa,lo)[:2])[0]<.37:lo-=.04
                    while hi<T-.05 and hi-s<1.1 and near(pb,at(pa,hi)[:2])[0]<.37:hi+=.04
                    z0,z1=at(pa,lo)[:2],at(pa,hi)[:2]
                    if not any(k==ga and d(z0,u)<.2 and d(z1,v)<.2 for k,_,u,v in auto):auto.append((ga,gb,z0,z1));n_=int((hi-lo)/.04);BR.append([groups.index(ga),pc([at(pa,lo+(hi-lo)*i/n_)[:2] for i in range(n_+1)])])
                s+=.6
            s+=.02
print('bends on top:',[(a,b,(round(u[0],1),round(u[1],1))) for a,b,u,v in auto])
from texture import HOBSON,WAITEMATA,waves
_Q=[at(p,i*.3)[:2] for _,p in paths.values() for i in range(int(L(p)/.3)+1)];_near=lambda x,y:min(math.hypot(x-u,y-v) for u,v in _Q)
WORDS=[(a,b-.12,c_,e+.12) for a,b,c_,e in boxes]+[(t[2]-t[4]/2-.35,t[3]-t[5]/2-.3,t[2]+t[4]/2+.35,t[3]+t[5]/2+.3) for t in tags]+[(x-1,y-1,x+1,y+1) for x in(-13,58.5) for y in(-1,42)]      # names, numbers, the four screws
SEA=waves(WAITEMATA,WORDS,_near)+waves(HOBSON,WORDS,_near)
D=json.dumps(dict(X=BR,W=SEA,G=[[g,COL[g]] for g in groups],P=[[groups.index(g),pc(p)] for g,p in paths.values()],V=V,L=lights,B=[t[:6] for t in tags],T=CAPS,N=[[n[1],n[2],n[3],n[4],*[round(z) for z in m(ALONG[n[0]][1] if n[0] in ALONG else N[n[0]]['p'])],n[0],sorted(groups.index(g) for g in STOPS[n[0]]),round(where[n[0]][3][2]-ICO/2-(ICO+.1 if n[0] in FERRY else 0),2) if n[0] in TRAIN else 0,round(where[n[0]][3][2]-ICO/2,2) if n[0] in FERRY else 0,SIZE[n[0]]] for n in lab],M=[[t,*[round(z) for z in m(ALONG[k][1] if k in ALONG else N[k]['p'])]] for k,t in PASSED],H=[[k,[[round(x,3),round(y,3),groups.index(g)] for x,y,g in M_],''.join(map(pc,w_)),''.join(map(pc,t_))] for k,(M_,w_,t_) in hubs.items()]),separators=(',',':'),ensure_ascii=False)
open(NJ,'w').write("/* Lines, lights and timetables, worked out by tools/build.py from Auckland Transport's route lines (20 Dec 2026) and published timetables (read 27 Dec 2026). G routes, P lines, X stretches that pass on top, T their ends, V services, L lights, B route numbers, N places, H interchanges */\nconst BUS_BOARD="+D+';\n');print('kB',len(D)//1000)
