"""The harbour: quiet waves drawn into the board itself, like the raised copper on a real circuit board.
Shores are simplified to straight and 45 degree edges, the way the routes are."""
import math
STEP,HIGH,LONG=.46,.13,2.1          # between waves, height, length
# Corners of the open water, in 33.5ths of a board unit from the top left corner. Checked against OpenStreetMap on 27 December 2026.
_u=lambda P:[(x/33.5-14,y/33.5-2)for x,y in P]
WAITEMATA=_u([(0,0),(2464,0),(2464,930),(2440,950),(2375,885),(2375,690),(2392,670),(2392,385),(2225,218),(2205,120),(1420,120),(1350,185),(1330,200),(945,200),(900,187),(760,187),(505,442),   # Wai o Taiki, Glendowie, Tāmaki Drive, downtown, Herne Bay
  (488,300),(425,365),(425,700),(335,790),(335,835),(300,870),(255,825),(255,790),(235,770),(110,770),(95,785),(95,1060),(50,1105),(0,1105)])      # Pt Chevalier, the inlet beside Rosebank, the Whau River
HOBSON=_u([(1430,134),(1752,134),(1886,268),(1886,300),(1801,385),(1640,385),(1430,175)])      # Hobson Bay: Parnell, Tāmaki Drive, Ngapipi Road, Remuera
def inside(P,x,y):
    r=False
    for(a,b),(c,d)in zip(P,P[1:]+P[:1]):
        if(b>y)!=(d>y)and x<a+(y-b)*(c-a)/(d-b):r=not r
    return r
def waves(P,boxes,near,room=.5):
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
