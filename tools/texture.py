"""The harbour: quiet waves drawn into the board itself, like the raised copper on a real circuit board.
Shores are simplified to straight and 45 degree edges, the way the routes are."""
import math
STEP,HIGH,LONG=.46,.13,2.1          # between waves, height, length
# corners of the open water, in board units
WAITEMATA=[(7.4,-2),(59.5,-2),(59.5,20),(58.2,17.5),(58.2,8.5),(52.5,2.8),(49.5,-.05),(28.8,-.05),(26.6,2.1),(26,2.1),(16.2,2.1),(14.8,.6),(12.2,.6),(9.9,2.2),(7.8,2.2),(-.6,10.6),(-.9,5.9),(-7.8,5.9),(-7.8,15.5),(-14,21.7),(-14,3.7),(5.4,3.7),(7.4,1.7)]   # it goes round the title
def inside(P,x,y):
    r=False
    for(a,b),(c,d)in zip(P,P[1:]+P[:1]):
        if(b>y)!=(d>y)and x<a+(y-b)*(c-a)/(d-b):r=not r
    return r
def waves(P,boxes,near,room=.8):
    """Wave lines inside P, stopping short of words (boxes) and of routes (near: distance to the nearest)."""
    out=[];y0=min(p[1] for p in P);n=int((max(p[1] for p in P)-y0)/STEP)+1
    for k in range(n):
        run=[]
        for i in range(int(73.5/.12)+1):
            x=-14+i*.12;y=y0+k*STEP+HIGH*math.sin(2*math.pi*x/LONG)+.35*math.sin(x/7)
            ok=inside(P,x,y)and -13.6<x<59.1 and -1.6<y<42.6 and not any(a<x<c and b<y<d for a,b,c,d in boxes)and near(x,y)>room
            if ok:run.append((x,y))
            if run and(not ok or i==int(73.5/.12)):
                if len(run)>9:out.append(run)
                run=[]
    return ''.join('M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in r[::2]) for r in out)
