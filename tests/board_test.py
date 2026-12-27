"""The bus board with a pretend Auckland Transport: every route both ways lands on the right light with its arrow the right way, odd and other buses are left
out, a refused key is forgotten, lost data turns the lights off and comes back, nothing is asked while hidden, no CSP or page errors, nothing
wider than the screen. Must print `board ok`. SHOT=1 saves pictures to $OUT."""
import asyncio,json,math,os,random,re,subprocess,sys,threading,time,functools,http.server as H
from playwright.async_api import async_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OUT=os.environ.get('OUT','/tmp/bus-board-shots');os.makedirs(OUT,exist_ok=True)
D=json.loads(re.search(r'BUS_BOARD=(.*);\s*$',open(R+'/network.js',encoding='utf8').read(),re.S)[1])
class Q(H.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
srv=H.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=R));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/'%srv.server_port
K=111320*math.cos(math.radians(36.885));random.seed(3);bad=[]
def check(n,ok,x=''):
  print(('  ok   ' if ok else '  BAD  ')+n,x)
  if not ok:bad.append(n)
def at(P,s):
  for a,c in zip(P,P[1:]):
    l=math.dist(a,c)
    if l and s<=l:return a[0]+s/l*(c[0]-a[0]),a[1]+s/l*(c[1]-a[1])
    s-=l
  return P[-1]
BUS=[]
for r in D['V']:
  P=[q for s in r['s'] for q in s[2]]
  for way in(0,1):
    for f in(.15,.35,.6,.8):BUS.append((r['c'],way,f,P if not way else P[::-1]))
def ent(i,rt,x,y,b,ts=0,occ=1):
  v={'trip':{'trip_id':f't{i}','route_id':rt},'vehicle':{'id':str(i)},'position':{'latitude':y/111320-36.885,'longitude':x/K+174.77},'timestamp':time.time()-ts,'occupancy_status':occ}
  if b is not None:v['position']['bearing']=b
  return{'id':str(i),'vehicle':v}
def feed(n=0,bearing=True):
  E=[]
  for i,(c,way,f,P) in enumerate(BUS):
    s=sum(math.dist(a,b) for a,b in zip(P,P[1:]))*f+n*90;x,y=at(P,s);X,Y=at(P,s+20)
    E.append(ent(i,c+'-202',x+random.uniform(-8,8),y+random.uniform(-8,8),(math.degrees(math.atan2(X-x,Y-y))%360 or 1) if bearing else None))
  x,y=D['N'][0][4:6]
  return E+[ent('a','ZZ1-203',x,y,10),ent('b',D['V'][0]['c']+'-202',x+90000,y+9000,10),ent('c',D['V'][0]['c']+'-202',x,y,180,ts=900),{'id':'d'},{'id':'e','vehicle':{'trip':None}},ent('f','<img src=x onerror=alert(1)>-1',x,y,10)]
def drawing():   # the board itself: lights in step, clear of crossings and of each other, on their own line
  LN={};
  for i,d in D['P']:LN.setdefault(i,[]).append([tuple(map(float,q.split())) for q in d[1:].split('L')])
  def near(P,z):
    b=(9,(1,0),z)
    for a,c in zip(P,P[1:]):
      l=math.dist(a,c)
      if l<1e-6:continue
      f=max(0,min(1,((z[0]-a[0])*(c[0]-a[0])+(z[1]-a[1])*(c[1]-a[1]))/l/l));q=(a[0]+f*(c[0]-a[0]),a[1]+f*(c[1]-a[1]));e=math.dist(q,z)
      if e<b[0]:b=(e,((c[0]-a[0])/l,(c[1]-a[1])/l),q)
    return b
  L=D['L'];off=cross=alone=0;where=[];tags=[(x,y,w,h) for _,_,x,y,w,h in D['B']]
  under=lambda x,y:any(abs(x-a)<w/2+.3 and abs(y-b)<h/2+.3 for a,b,w,h in tags)
  for l in L:
    z=l[:2];off+=min(near(P,z)[0] for P in LN[l[2]])>.03
    for i,PP in LN.items():
      if i==l[2]:continue
      e,h,q=min((near(P,z) for P in PP),key=lambda b:b[0]);same=abs(h[0]*l[5]+h[1]*l[6])>.93
      if any(math.dist(z,m[:2])<.02 for h_ in D['H'] for m in h_[1]):continue      # stops at an interchange sit close on purpose
      cross+=e<(.29 if same else .34)      # half a line and its outline is .16, a light .08
      if same and e<.45 and abs((q[0]-z[0])*l[5]+(q[1]-z[1])*l[6])<.05 and not under(*q) and not any(m[2]==i and math.dist(m[:2],q)<.12 for m in L):alone+=1;where.append((D['G'][l[2]][0],D['G'][i][0],z))
  check('every light on its own line',not off,off);check('no light on a crossing',not cross,cross);check('lights in step across lines side by side',alone<=len(L)*.012,(alone,where[:3]))      # about one in a hundred sits where one of the two is about to turn or go under another line
  bad_=[(D['G'][i][0],x,y) for i,x,y in D['T'] if not any(m[2]==i and math.dist(m[:2],(x,y))<.02 for m in L) or not any(math.dist(m[:2],(x,y))<.02 for h_ in D['H'] for m in h_[1]) and any(j!=i and (e:=near(P,(x,y)))[0]<.41 for j,PP in LN.items() for P in PP)]
  check('every line finishes with a light, clear of the others',len(D['T'])>=40 and not bad_,bad_[:4])
  # interchanges: every stop is on one of its own line's lights, and the shape is in one piece
  odd=[];
  for k,M,w,l in D['H']:
    segs=[[tuple(map(float,q.split())) for q in s.split('L')] for s in (w+l).split('M') if s];seen={0};
    for x,y,i in M:
      if not any(m[2]==i and math.dist(m[:2],(x,y))<.02 for m in L):odd.append((k,D['G'][i][0],'no light'))
    for _ in M:
      for s in segs:
        on={n for n,m in enumerate(M) if near(s,m[:2])[0]<.03}
        if on&seen:seen|=on
    if len(seen)<len(M):odd.append((k,'in pieces',[D['G'][M[n][2]][0] for n in range(len(M)) if n not in seen]))
    for s in segs:
      for a,c in zip(s,s[1:]):
        u,v=abs(a[0]-c[0]),abs(a[1]-c[1])
        if min(u,v,abs(u-v))>.03:odd.append((k,'link not straight or 45',a,c))
  check('interchanges in one piece, on their own lights',len(D['H'])>=10 and not odd,odd[:4])
  check('lights never closer than the lines are',min(math.dist(a[:2],b[:2]) for k,a in enumerate(L) for b in L[:k])>.41)
def spread():    # a bus always has a light close by: every service's lights, end to end, with no long dark stretch except under other lines
  worst=[];tags=[(x,y,w,h) for _,_,x,y,w,h in D['B']]
  for v in D['V']:
    n=0;last=None;gaps=[]
    for e,o,_ in v['s']:
      for L in sorted((L for L in D['L'] if L[2]==v['g'] and L[3]==e),key=lambda L:L[4]*o):
        if last:gaps.append(math.dist(last[:2],L[:2]))
        last=L;n+=1
    worst.append((round(max(gaps),2),v['c'],n))
  check('every one of the 25 services has lights all the way, no gap over 3.1',len(worst)==25 and max(worst)[0]<=3.1 and sum(q[0]>2.7 for q in worst)<=1 and min(q[2] for q in worst)>=14,sorted(worst)[-4:])
  hid=[(n,L[:2]) for L in D['L'] for _,n,x,y,w,h in D['B'] if abs(L[0]-x)<w/2+.08 and abs(L[1]-y)<h/2+.08];check('no light hidden by a route number',not hid,hid[:3])
def harbour():    # the waves keep clear of every route and stay on the board
  W=[tuple(map(float,q.split())) for r in D['W'].split('M')[1:] for q in r.split('L')]
  R=[tuple(map(float,q.replace('M','').split())) for _,d in D['P'] for q in d.split('L')]
  R=[(a+(c-a)*i/8,b+(d-b)*i/8) for (a,b),(c,d) in zip(R,R[1:]) if math.hypot(c-a,d-b)<3 for i in range(8)]
  check('harbour waves clear of the routes',len(W)>1000 and min(math.hypot(x-u,y-v) for x,y in W[::3] for u,v in R)>.42)
  check('harbour waves on the board',all(-14<x<59.5 and -2<y<43 for x,y in W))
def curves():     # no line is cut in the middle of a bend by a straight line passing over it
  P=[(i,[tuple(map(float,q.split())) for q in d[1:].split('L')]) for i,d in D['P']];X=[(i,[tuple(map(float,q.split())) for q in d[1:].split('L')]) for i,d in D['X']];cut=[]
  def dense(p):
    o=[]
    for a,b in zip(p,p[1:]):
      l=math.dist(a,b);n=max(1,int(l/.04));o+=[(a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n,math.atan2(b[1]-a[1],b[0]-a[0]),l<.3) for t in range(n) if l]
    return o
  Q=[(i,dense(p)) for i,p in P]
  for i,p in Q:
    for j,q in Q:
      if j<=i:continue
      for x,y,h,c in p:
        if not c or any(e==i and any(math.dist(z,(x,y))<.1 for z in o) for e,o in X):continue
        for u,v,g,c2 in q:
          if not c2 and abs(x-u)<.03 and abs(y-v)<.03 and abs((h-g+math.pi/2)%math.pi-math.pi/2)>.4:cut.append((D['G'][i][0],D['G'][j][0],round(x),round(y)));break
  cut=set(cut);check('no bend cut by a straight line, but for three places where the lines on top bend too',len({(a,x,y) for a,_,x,y in cut})<=4,sorted(cut))
def times():     # trips as Auckland Transport publishes them (weekday, Saturday, Sunday; from the city or first end, then back)

  T={v['c']:[v['t'][1] if d==1 else d for d in v['t']] for v in D['V']};odd=[]
  for c,t in T.items():
    for k,d in enumerate(t):
      for w in(0,1):      # a route with two endings (22N and 22R) is frequent on the part they share
        q=sorted(x[0] for v in D['V'] if v['g']==next(u['g'] for u in D['V'] if u['c']==c) for x in T[v['c']][k][w]);m=max(b-a for a,b in zip(q,q[1:]) if 480<=a<1080)
        if m>(30 if c[:2]=='67' else 25):odd.append((c,k,w,'gap',m))
      for w in(0,1):
        q=[x[0] for x in d[w]]
        if q!=sorted(q) or len(set(q))<len(q) or not 270<=q[0]<=450 and c!='67B' or not 1260<=q[-1]<=1470 and c not in('67B',) or not all(8<=x[1]<=140 for x in d[w]):odd.append((c,k,w,q[0],q[-1]))
  check('timetables in order, start and end on time, a bus never a long wait in the day (the 67A and 67B take turns, from different ends)',not odd,odd[:6])
async def says(g,x):   # polled from here: the page's CSP refuses Playwright's own waiting
  for _ in range(100):
    if x in await g.inner_text('#lst'):return
    await asyncio.sleep(.1)
  raise SystemExit('board FAILED: never said '+x)
async def main():
  drawing();spread();harbour();curves();times()
  async with async_playwright() as p:
    b=await getattr(p,os.environ.get('ENGINE','chromium')).launch();S={'mode':'ok','n':0,'asked':0,'bearing':True}
    async def api(q):
      h={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
      if q.request.method=='OPTIONS':return await q.fulfill(status=200,headers=h)
      S['asked']+=1;S['key']=q.request.headers.get('ocp-apim-subscription-key')
      if S['mode']=='lost':return await q.abort()
      if S['mode']=='no':return await q.fulfill(status=401,headers=h,body='{}')
      await q.fulfill(json={'response':{'entity':feed(S['n'],S['bearing']) if S['mode']=='ok' else []}},headers=h)
    er=[]
    async def page(w,h,init=''):
      c=await b.new_context(viewport={'width':w,'height':h},service_workers='block');g=await c.new_page();g.on('pageerror',lambda e:None if 'due to access control checks' in str(e) else er.append(str(e)));g.on('console',lambda m:er.append(m.text) if 'Content Security' in m.text else None)
      await g.route('**/api.at.govt.nz/**',api);await g.add_init_script(init);await g.goto(URL);return g
    peek="""()=>{const o=setTimeout;window.__soon=[];window.setTimeout=(f,ms,...a)=>{if(ms>=30000)__soon.push(f);return o(f,ms,...a)};const n=Date.now;window.__skip=0;Date.now=()=>n()+__skip}"""
    CLOCK="(()=>{const R=Date;window.__set=s=>{const d=R.parse(s)-R.now();window.Date=class extends R{constructor(...a){a.length?super(...a):super(R.now()+d)}static now(){return R.now()+d}}};__set('%s')})()"
    g=await page(1188,863,CLOCK%'2026-12-08T19:30:00Z');z=await g.evaluate("[clock.textContent,mode.textContent,play.textContent,+document.getElementById('n-all').textContent]")
    check('opens on the present: a Wednesday morning',z[0]=='8:30am' and 'weekday' in z[1] and z[2]=='Replay the day' and z[3]>50,z);wk=z[3]
    await g.click('[data-d="2"]');u=await g.evaluate("[mode.textContent,play.textContent,+document.getElementById('n-all').textContent]");check('Sunday can be looked at, with fewer or as many buses',u[0]=='Replaying a Sunday, from its timetable' and 0<u[2]<=wk,u)
    await g.click('#now');check('and back to now',await g.evaluate('mode.textContent')==z[1])
    await g.click('#play');await g.wait_for_timeout(700);check('replay starts at 5am and moves',(await g.inner_text('#clock')).replace('\n','').startswith('5:') and await g.inner_text('#play')=='Pause');await g.context.close()
    for when,want in(('2026-12-25T01:00:00Z',"It's Christmas Day"),('2026-12-26T21:00:00Z','Sunday'),('2027-01-08T23:00:00Z','Saturday'),('2027-02-07T22:00:00Z',"It's Waitangi Day")):
      g=await page(1188,863,CLOCK%when);z=await g.inner_text('#mode');n=int(await g.inner_text('#n-all'));check('knows the day: '+want,want in z and n>0,(z,n));await g.context.close()
    g=await page(1188,863,CLOCK%'2026-12-08T15:20:00Z');check('4:20am: nothing running, and it says so',await g.is_visible('#nil') and await g.inner_text('#n-all')=='0');await g.evaluate("__set('2026-12-11T13:59:59Z')");await g.wait_for_timeout(300);a=await g.inner_text('#mode');await g.wait_for_timeout(2600);z=await g.inner_text('#mode');check('left open, it changes to the new day at 3am','weekday' in a and 'Saturday' in z,(a,z));await g.context.close()
    n=[]
    for when in('2026-12-11T12:30:00Z','2026-12-09T12:30:00Z'):      # 1:30am after a Friday, and after a Wednesday
      g=await page(1188,863,CLOCK%when);n.append(int(await g.inner_text('#n-all')));await g.context.close()
    check('the 1am, 2am and 3am buses run after a Friday, not a Wednesday',n[0]>=6 and n[1]==0,n)
    g=await page(1188,863,'('+peek+')()')
    check('no key: timetable, nothing asked',S['asked']==0)
    await g.fill('#atkey','test-key');await g.click('#lgo');await says(g,'Live, updated')
    check('the key goes to Auckland Transport only',S['key']=='test-key' and 'test-key' not in g.url and await g.input_value('#atkey')=='')
    n=int(await g.inner_text('#n-all'));check('every bus on the board, others left out',n==len(BUS),f'{n} of {len(BUS)}')
    # each route by itself: its lights must be the ones the board would pick for those places
    right=tot=arrows=turned=0
    for i,(r,_) in enumerate(D['G']):
      await g.click(f'[data-g="{r}"]');lit=await g.evaluate("""[...document.querySelectorAll('#board .bus')].map(b=>{const c=b.lastChild;return[+c.getAttribute('cx'),+c.getAttribute('cy'),[...b.querySelectorAll('.arr')].map(a=>a.getAttribute('d').slice(1).split('L')[0].split(' ').map(Number))]})""")
      for c,way,f,P in BUS:
        z=next(q for q in D['V'] if q['c']==c)
        if z['g']!=i:continue
        T=[];at_=0          # this service's lights in order, in metres from its outer end
        for e,o,pp in z['s']:
          l=sum(math.dist(a,b) for a,b in zip(pp,pp[1:]));T+=[(at_+(L[4] if o>0 else 1-L[4])*l,L) for L in D['L'] if L[2]==i and L[3]==e];at_+=l
        s=(1-f if way else f)*at_;T.sort(key=lambda q:q[0]);k=min(range(len(T)),key=lambda k:abs(T[k][0]-s));L=T[k][1];tot+=1
        w=min(lit,key=lambda w:math.dist(w[:2],L[:2]));ok=min(math.dist(w[:2],q[1][:2]) for q in T[max(0,k-1):k+2])<.02;right+=ok
        # the arrow points towards the next light that way along the line
        u=T[max(0,min(len(T)-1,k+(-1 if way else 1)))][1]
        if ok and w[:2]==L[:2] and len(w[2])==1 and u is not L:arrows+=1;turned+=(u[0]-w[0])*(w[2][0][0]-w[0])+(u[1]-w[1])*(w[2][0][1]-w[1])>0
      await g.click(f'[data-g="{r}"]')
    check('arrows point the way the bus is going',arrows>60 and turned>=arrows*.95,f'{turned} of {arrows}')
    check('no timetable controls while live',not await g.is_visible('#time') and not await g.is_visible('#play'))
    check('lights in the right place',right>=tot*.97,f'{right} of {tot}')
    # names, measured in the page: clear of every line, and each one's nearest line is one that stops there
    box=await g.evaluate("""()=>[...document.querySelectorAll('#board .names text')].map(e=>{const b=e.getBBox();return[e.textContent,b.x,b.x+b.width,b.y+b.height*.22,b.y+b.height*.8]})""")
    pts={}
    for i,q in D['P']:
      P=[tuple(map(float,z.split())) for z in q[1:].split('L')]
      for a,c in zip(P,P[1:]):
        st=max(1,int(math.dist(a,c)/.1));pts.setdefault(i,[]).extend((a[0]+k/st*(c[0]-a[0]),a[1]+k/st*(c[1]-a[1])) for k in range(st+1))
    hubs={h[0] for h in D['H']};on=[];lost=[]
    for (nm,x0,x1,y0,y1),N in zip(box,D['N']):
      g_={i:min(math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1)) for x,y in q) for i,q in pts.items()};i=min(g_,key=g_.get)
      if g_[i]<.14:on.append((nm,D['G'][i][0],round(g_[i],2)))
      if N[6] not in hubs and i not in N[7]:lost.append((nm,'is nearest the',D['G'][i][0]))
    tr=await g.evaluate("""()=>[...document.querySelectorAll('#board .names .tr,#board .names .fe')].map(e=>{const m=e.transform.baseVal.consolidate().matrix,b=e.getBBox();return[m.e+b.x*m.a,m.e+(b.x+b.width)*m.a,m.f+b.y*m.d,m.f+(b.y+b.height)*m.d]})""");tn=[n[0] for n in D['N'] for _ in filter(None,n[8:10])]
    hit=lambda a,b,m=.05:a[0]<b[1]+m and b[0]<a[1]+m and a[2]<b[3]+m and b[2]<a[3]+m
    tb=[(x-w/2,x+w/2,y-h/2,y+h/2) for _,_,x,y,w,h in D['B']];nb=[tuple(b[1:]) for b in box]
    odd=[(tn[k],'icon on something') for k,t in enumerate(tr) if any(hit(t,b) for b in tb+nb+tr[:k]) or any(t[0]-.12<x<t[1]+.12 and t[2]-.12<y<t[3]+.12 for q in pts.values() for x,y in q)]
    check('a train beside the 20 places with a station and a ferry at Waitemat\u0101, clear of everything',len(tr)==21==len(tn) and tn.count('Waitemat\u0101')==2 and {'Waitemat\u0101','Te Waihorotiu','Karanga-a-Hape','Newmarket','New Lynn'}<=set(tn) and not {'Mt Eden','Meadowbank','Remuera'}&set(tn) and not odd,odd or len(tr))
    odd=[(box[i][0],box[j][0]) for i in range(len(nb)) for j in range(i) if hit(nb[i],nb[j],.1)]+[(b[0],'a number') for b,n in zip(box,nb) for t in tb if hit(n,t)];check('names clear of each other and of route numbers',not odd,odd)
    lv=await g.evaluate("['main','minor'].map(k=>document.querySelectorAll('#board .names .'+k).length)");shown={n[0] for n in D['N']};check('42 names in two levels, and 9 more places kept for saying where a bus is',lv==[25,17] and len(D['M'])==9 and not shown&{m[0] for m in D['M']},lv)
    check('no place name touches a line',len(box)==len(D['N']) and not on,on);check('every name is beside a line that stops there',not lost,lost)
    if os.environ.get('SHOT'):await g.screenshot(path=OUT+'/wide.png',full_page=True)
    S['mode']='lost';await g.evaluate("__soon.at(-1)()");await says(g,'one before')
    check('one missed update keeps the buses',int(await g.inner_text('#n-all'))==n)
    await g.evaluate("__skip=200000;__soon.at(-1)()");await says(g,'lights are off')
    check('old data turns the lights off',int(await g.inner_text('#n-all'))==0)
    S['mode']='ok';await g.evaluate("__soon.at(-1)()");await says(g,'Live, updated');check('comes back by itself',int(await g.inner_text('#n-all'))==n)
    await g.reload();await says(g,'Live, updated');check('remembers the key, opens live',True)
    k=S['asked'];await g.evaluate("Object.defineProperty(document,'hidden',{get:()=>true,configurable:true});__soon.at(-1)()");await g.wait_for_timeout(500);m=await g.evaluate('__soon.length');await g.wait_for_timeout(300)
    check('no new timer while hidden',m==await g.evaluate('__soon.length') and S['asked']<=k+1)
    await g.evaluate("Object.defineProperty(document,'hidden',{get:()=>false,configurable:true})");await g.click('#lx');check('back to the timetable',await g.is_visible('#lgo') and 'timetable' in await g.inner_text('#lst'))
    await g.click('#lgo');await g.click('#lx');await g.click('#lgo');await says(g,'Live, updated');check('off and on again quickly',int(await g.inner_text('#n-all'))==n);await g.click('#lx')
    S['mode']='none';await g.click('#lgo');await says(g,'nothing on');check('no buses reporting is said',True)
    S['mode']='no';await g.reload();await says(g,'did not accept')
    check('a refused key is forgotten',await g.evaluate("localStorage.getItem('busboard-at')")is None and await g.is_visible('#atkey'))
    # no compass in the feed: buses wait until they have moved
    S.update(mode='ok',bearing=False,n=0);g=await page(390,844,'('+peek+')()');await g.fill('#atkey','k');await g.click('#lgo');await says(g,'Connected')
    S['n']=1;await g.evaluate("__soon.at(-1)()");await says(g,'Live, updated');n=int(await g.inner_text('#n-all'));check('no compass: shown once they move',n>=len(BUS)*.9,n)
    check('nothing wider than a phone',await g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    if os.environ.get('SHOT'):await g.screenshot(path=OUT+'/phone.png',full_page=True)
    g=await page(1188,863);z=await g.evaluate("""()=>{const B=e=>e.getBoundingClientRect(),T=[...document.querySelectorAll('#board text')],q=T.filter(e=>/^(Auckland Isthmus|Frequent Bus Network)$/.test(e.textContent)),i=document.getElementById('busic'),o=[...T.filter(e=>!q.includes(e)),...document.querySelectorAll('#board .rt path')],hit=(a,b)=>a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom;
      return[q.length,!!i,T.filter(e=>!q.includes(e)).filter(e=>[...q,...(i?[i]:[])].some(t=>hit(B(t),B(e)))).map(e=>e.textContent)]}""");check('title and its bus sit clear of every name',z[0]==2 and z[1] and not z[2],z);await g.context.close()
    # full screen, with the browser's own and without it (iPhone)
    for w,h,no in((1188,863,0),(863,1188,0),(844,390,1),(390,844,1),(320,568,1)):
      g=await page(w,h,"(()=>{for(const k of['requestFullscreen','webkitRequestFullscreen'])delete Element.prototype[k]})()" if no else '');z0=await g.evaluate("board.getBoundingClientRect().width");await g.click('#fs');await g.wait_for_timeout(700)
      z=await g.evaluate("(()=>{const r=e=>{const b=document.querySelector(e).getBoundingClientRect();return[b.left,b.top,b.right,b.bottom]},p=r('#pan'),s=r('#board'),I=[innerWidth,innerHeight],ins=b=>b[0]>=-1&&b[1]>=-1&&b[2]<=I[0]+1&&b[3]<=I[1]+1;return{fill:p[0]<1&&p[1]<1&&p[2]>=I[0]-1,big:(p[3]-p[1])/I[1],whole:ins(s),all:['#clock','#say','#fs','#zi','#zo'].every(q=>ins(r(q))&&r(q)[2]>r(q)[0]),gone:['#live','#routes','.bar','.spec'].every(q=>!document.querySelector(q).offsetWidth),say:(e=>e.scrollHeight<=e.clientHeight+3)(document.getElementById('say')),wide:document.documentElement.scrollWidth-I[0]}})()")
      check(f'full screen {w}x{h}',z['fill'] and z['big']>(.78 if min(w,h)>500 else .6) and z['all'] and z['gone'] and z['say'] and z['wide']<=0 and (z['whole'] or min(w,h)<700),z)
      if os.environ.get('SHOT'):await g.screenshot(path=f'{OUT}/full_{w}.png')
      if w==1188:
        await g.wait_for_timeout(4600);check('its buttons fade when left alone, and come back',await g.evaluate("getComputedStyle(document.querySelector('.tools')).opacity")=='0');await g.mouse.move(300,300);await g.wait_for_timeout(600);check('... come back',await g.evaluate("getComputedStyle(document.querySelector('.tools')).opacity")=='1')
      if no:await g.keyboard.press('Escape')
      else:await g.click('#fs')
      await g.wait_for_timeout(600);check('... and back to the page',await g.evaluate("!document.fullscreenElement&&!document.body.classList.contains('full')&&!!document.querySelector('#routes').offsetWidth") and abs(await g.evaluate("board.getBoundingClientRect().width")-z0)<3);await g.context.close()
    er[:]=[e for e in er if e];check('no page or CSP errors',not er,er[:3]);await b.close()
  print('board ok' if not bad else 'board FAILED '+', '.join(bad));sys.exit(bool(bad))
asyncio.run(main())
