# The area being drawn (AREA=north python3 build.py; the isthmus when not given): its own file holds the streets, services and layout, this one the shared geometry
import json,math,os
AREA=os.environ.get('AREA','isthmus');LANES='lane.json' if AREA=='isthmus' else f'lane_{AREA}.json';HUBAT=[]
K=111320*math.cos(math.radians(36.885));M=111320
m=lambda p:((p[0]-174.77)*K,(p[1]+36.885)*M);d=math.dist
L=lambda P:sum(d(a,b) for a,b in zip(P,P[1:]))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),AREA+'.py'),encoding='utf8').read())
def edge(a,b):
    if f'{a}-{b}' in E:return f'{a}-{b}',1
    if f'{b}-{a}' in E:return f'{b}-{a}',-1
    raise SystemExit(f'no street {a}-{b}')
def real(k,code=None):
    a,b=k.split('-');mid=V.get(f'{code}:{k}',E[k][0]);return [m(N[a]['p'])]+[m(p) for p in mid]+[m(N[b]['p'])]
def drawn(k):
    a,b=k.split('-');return [(N[a]['x'],N[a]['y'])]+E[k][1]+[(N[b]['x'],N[b]['y'])]
if __name__=='__main__':
    for k in E:
        P=drawn(k)
        for a,b in zip(P,P[1:]):
            dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1])
            if not(dx==0 or dy==0 or abs(dx-dy)<1e-6):print('not straight/45:',k,a,b)
    used=set()
    for r in R:
        p=r[3].split();t=0
        for a,b in zip(p,p[1:]):k,s=edge(a,b);used.add(k);t+=L(real(k,r[0]))
        print(f'{r[0]:4} mine {t/1000:5.2f} official {r[4]:5.2f}  {100*(t/1000/r[4]-1):+.0f}%')
    print('unused',set(E)-used,'drawn cells',sum(L(drawn(k)) for k in E),'road km',sum(L(real(k)) for k in E)/1000)
