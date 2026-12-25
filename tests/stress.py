"""Stress test for the bus board: broken and hostile feed data, bad connections, a full day of the timetable, random tapping, a long time left running,
a slow device, every screen size. Prints what was measured; must end with `stress ok`. ENGINE=webkit runs it in the iPhone and iPad's engine, which
also logs "due to access control checks" whenever a request is cut off, on purpose here, so that message is left out."""
import asyncio,json,math,os,random,re,subprocess,sys,threading,time,functools,http.server as H
from playwright.async_api import async_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ENG=os.environ.get('ENGINE','chromium')
AREA=os.environ.get('AREA','');FULL=AREA in('central','rapid')      # the others share the same code: the whole day, tapping and screens are enough
if not AREA:
  no=[a for a in('central','rapid','north','west','south','waiheke') if print('=== '+a,flush=True) or subprocess.run([sys.executable,__file__],env={**os.environ,'AREA':a}).returncode]
  print('stress FAILED: '+', '.join(no) if no else 'stress ok');sys.exit(bool(no))
D=json.loads(re.search(r'BUS_BOARD=(.*);\s*$',open(R+('/network.js' if AREA=='central' else f'/areas/{AREA}.js'),encoding='utf8').read(),re.S)[1])
class Q(H.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
srv=H.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=R));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/#%s'%(srv.server_port,AREA);K=111320*math.cos(math.radians(36.885));rnd=random.Random(11);bad=[];er=[]
def check(n,ok,x=''):
  print(('  ok   ' if ok else '  BAD  ')+n,x,flush=True)
  if not ok:bad.append(n)
RT=[(r['c'],[q for s in r['s'] for q in s[2]]) for r in D['V'] if not r.get('n')]
def at(P,s):
  for a,c in zip(P,P[1:]):
    l=math.dist(a,c)
    if l and s<=l:return a[0]+s/l*(c[0]-a[0]),a[1]+s/l*(c[1]-a[1])
    s-=l
  return P[-1]
LEN={c:sum(math.dist(a,b) for a,b in zip(P,P[1:])) for c,P in RT}
def bus(i,f,ts=None,trip=None,skew=0):
  c,P=RT[i%len(RT)];x,y=at(P,LEN[c]*f);X,Y=at(P,min(LEN[c],LEN[c]*f+30))
  return{'id':str(i),'vehicle':{'trip':{'trip_id':trip or f't{i}','route_id':c+'-202'},'vehicle':{'id':f'v{i}'},'position':{'latitude':y/111320-36.885,'longitude':x/K+174.77,'bearing':math.degrees(math.atan2(X-x,Y-y))%360 or 1},'timestamp':(time.time()+skew if ts is None else ts),'occupancy_status':rnd.randrange(7)}}
good=lambda n=120,skew=0:[bus(i,(i*.137)%1,skew=skew) for i in range(n)]
JUNK=[None,0,-1,1e308,-1e308,'','x','<img src=x onerror=boom()>','NaN',[],{},[[]],True,'\u202e\u0000',10**400 and 9e99,{'a':{'b':None}},'9'*5000]
def hurt(o,p):       # swap random parts of a good answer for rubbish
  if rnd.random()<p:return rnd.choice(JUNK)
  if isinstance(o,dict):return{k:hurt(v,p) for k,v in o.items() if rnd.random()>p/2}
  if isinstance(o,list):return[hurt(v,p) for v in o]
  return o
PEEK="""(()=>{window.__soon=[];const o=setTimeout,n=Date.now;window.setTimeout=(f,ms,...a)=>{if(ms>=25000){__soon=[f];return o(()=>{},1e9)}return o(f,ms,...a)};window.__skip=0;Date.now=()=>n()+__skip})()"""
async def main():
  async with async_playwright() as p:
    b=await getattr(p,ENG).launch();S={'f':None,'n':0}
    async def api(q):
      h={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
      if q.request.method=='OPTIONS':return await q.fulfill(status=200,headers=h)
      S['n']+=1;a=S['f']()
      if a=='abort':return await q.abort()
      st,body=a if isinstance(a,tuple) else (200,json.dumps(a));await q.fulfill(status=st,headers=h,body=body)
    async def page(w=1188,h=863,init=PEEK,**k):
      c=await b.new_context(viewport={'width':w,'height':h},service_workers='block',**k);g=await c.new_page();g.on('pageerror',lambda e:None if 'due to access control checks' in str(e) else er.append(str(e)));g.on('console',lambda m:er.append(m.text) if 'Content Security' in m.text else None)
      await g.route('**/api.at.govt.nz/**',api);await g.add_init_script(init);await g.goto(URL);return g
    async def again(g):
      k=S['n'];await g.evaluate("(__soon.at(-1)||(()=>{}))()")
      for _ in range(60):
        await asyncio.sleep(.03)
        if S['n']>k and await g.evaluate("__soon.length>0"):break
      await asyncio.sleep(.04)
    num=lambda g:g.evaluate("+document.getElementById('n-all').textContent")
    lights="""()=>{const L=new Set(BUS_BOARD.L.map(l=>l[0]+' '+l[1]));const B=[...document.querySelectorAll('#board .bus')];return[B.length,B.every(b=>{const c=b.lastChild;return L.has(c.getAttribute('cx')+' '+c.getAttribute('cy'))}),document.getElementsByTagName('*').length]}"""
    wrap=lambda E,head=None:{'response':{'header':{'timestamp':head or time.time()},'entity':E}}

    if FULL:
      print('1. broken and hostile data');S['f']=lambda:wrap(good());g=await page();await g.fill('#atkey','k');await g.click('#lgo')
      for _ in range(100):
        if await num(g)>100:break
        await asyncio.sleep(.05)
      base=await num(g);check('good data shows every bus',base==120,base)
      n0=len(er);wrong=0
      for i in range(300):
        S['f']=lambda:hurt(wrap(good(40)),rnd.choice([.02,.1,.3]));await g.evaluate("__soon.length||0");await again(g);r=await g.evaluate(lights);wrong+=not r[1]
      check('300 garbled answers: no errors, no light in a wrong place',len(er)==n0 and not wrong,er[n0:n0+2])
      check('nothing from the feed became part of the page',await g.evaluate("!document.querySelector('img,iframe,main script')"))
      S['f']=lambda:wrap(good());await again(g);check('and good data straight after is right',await num(g)==120,await num(g))
      S['f']=lambda:wrap(good()+good());await again(g);check('a bus listed twice is counted once',await num(g)==120,await num(g))
      S['f']=lambda:wrap([bus(i,.5,ts=time.time()-900) for i in range(50)]);await again(g);check('buses not heard from for 15 minutes are left out',await num(g)==0,await num(g))
      S['f']=lambda:wrap(good(60,skew=-1500),time.time()-1500);await again(g);check('a device clock 25 minutes fast still shows the buses',await num(g)==60,await num(g))
      S['f']=lambda:wrap(good(60,skew=1500),time.time()+1500);await again(g);check('a device clock 25 minutes slow still shows the buses',await num(g)==60,await num(g))
      fr=wrap(good(60));S['f']=lambda:fr;await again(g);x=await num(g);await g.evaluate('__skip+=100000');await again(g);y=await num(g);await g.evaluate('__skip+=260000');await again(g);check('a feed that answers but has stopped moving goes dark after 5 minutes',(x,y,await num(g))==(60,60,0));await g.evaluate('__skip=0')
      many=wrap([bus(i,(i*.0137)%1) for i in range(6000)]);S['f']=lambda:many;t0=time.time();await again(g);n=await num(g);check('6,000 buses at once',n==6000,f'{n} in {time.time()-t0:.1f} s')

      print('2. bad connections')
      for nm,f in(('server error',lambda:(500,'oops')),('too many requests',lambda:(429,'{}')),('empty answer',lambda:(200,'')),('half an answer',lambda:(200,'{"response":{"entity":[{"id"')),('a web page instead',lambda:(200,'<html>login</html>')),('null',lambda:(200,'null')),('no list',lambda:(200,'{"response":{"entity":{}}}')),('connection dropped',lambda:'abort')):
        S['f']=lambda:wrap(good());await again(g);a=await num(g);S['f']=f;await again(g);c=await num(g);tx=await g.inner_text('#lst');await g.evaluate('__skip+=130000');await again(g);z=await num(g);S['f']=lambda:wrap(good(120,0) if 1 else 0);await g.evaluate('__skip=0');await again(g);e=await num(g)
        check(f'{nm}: keeps the last buses, goes dark after 2 minutes, comes back',(a,c,z,e)==(120,120,0,120) and 'one before' in tx,(a,c,z,e))
      fl=[0]
      def flap():
        fl[0]+=1;return wrap(good()) if rnd.random()<.5 else rnd.choice(['abort',(500,''),(200,'{')])
      S['f']=flap
      for _ in range(150):await again(g)
      S['f']=lambda:wrap(good());await again(g);check('150 updates over a connection that keeps dropping',await num(g)==120)
      for _ in range(40):await g.click('#lx');await g.click('#lgo')
      await asyncio.sleep(.5);check('live on and off 40 times quickly',await num(g)==120,await num(g))

      print('3. left running');move=[0]
      def day():
        move[0]+=1;k=move[0];return wrap([bus(i+(k//40)*1000*len(RT),((i*.137)+k*.004)%1,trip=f'{i}-{k//40}') for i in range(120)])
      S['f']=day;await again(g);heap="performance.memory?performance.memory.usedJSHeapSize/1e6:0"
      for _ in range(50):await again(g)
      a=await g.evaluate(lights);cdp=None
      if ENG=='chromium':cdp=await g.context.new_cdp_session(g);await cdp.send('HeapProfiler.collectGarbage')
      m0=(await cdp.send('Runtime.getHeapUsage'))['usedSize']/1e6 if cdp else 0
      for _ in range(1200):
        await g.evaluate("(__soon.at(-1)||(()=>{}))()");await asyncio.sleep(.012)
      await again(g);z=await g.evaluate(lights)
      if cdp:await cdp.send('HeapProfiler.collectGarbage')
      m1=(await cdp.send('Runtime.getHeapUsage'))['usedSize']/1e6 if cdp else 0
      check('about 10 hours of live updates: page and memory stay the same size',abs(a[2]-z[2])<600 and m1-m0<3 and await num(g)==120,f'{move[0]} updates, {a[2]} to {z[2]} parts, {m0:.1f} to {m1:.1f} MB')
      await g.context.close()

    print('4. the whole day');g=await page();await g.click('[data-d="0"]');off=0;peak=(0,0);low=(999,0)
    for m in range(300,1471,3):
      r=await g.evaluate("""m=>{const e=document.getElementById('time');e.value=m;e.dispatchEvent(new Event('input'));const L=new Set(BUS_BOARD.L.map(l=>l[0]+' '+l[1])),B=[...document.querySelectorAll('#board .bus')];const n=+document.getElementById('n-all').textContent,s=BUS_BOARD.G.reduce((a,q)=>a+ +document.getElementById('n-'+q[0]).textContent,0);return[n,s,B.length,B.every(b=>L.has(b.lastChild.getAttribute('cx')+' '+b.lastChild.getAttribute('cy'))),document.getElementById('clock').textContent]}""",m)
      off+=r[0]!=r[1] or r[2]>r[0] or not r[3] or (r[0]>0)!=(r[2]>0) or 'NaN' in r[4]
      if r[0]>peak[0]:peak=(r[0],r[4])
      if r[0]<low[0]:low=(r[0],r[4])
    check('391 moments from 5am to 12:30am: counts add up, every light on the board',not off,f'busiest {peak[0]} at {peak[1]}, quietest {low[0]} at {low[1]}')
    for k,nm in((1,'Saturday'),(2,'Sunday')):
      z=await g.evaluate("""k=>{document.querySelector(`[data-d="${k}"]`).click();const e=document.getElementById('time'),o=[];for(let m=300;m<=1470;m+=15){e.value=m;e.dispatchEvent(new Event('input'));o.push([m,+document.getElementById('n-all').textContent])}return o}""",k);day=[n for m,n in z if 450<=m<=1110];check(nm+': buses all day, steady, none before 5:30am',min(day)>0 and max(day)<=peak[0] and max(day)<=min(day)*1.6+3 and z[0][1]<=3,(min(day),max(day)))
    await g.click('[data-d="0"]')
    gone=await g.evaluate("""()=>BUS_BOARD.V.map(r=>[r.c,r.t.map(T=>T.length)]).filter(q=>q[1].some(n=>!n)).map(q=>q[0])""");check('every service has trips both ways',not gone,gone)
    lost=await g.evaluate("""()=>BUS_BOARD.V.filter(r=>r.s.some(([,,p])=>p.length<2||p.flat().some(n=>!Number.isFinite(n)))).map(r=>r.c)""");check('every service has a full road line',not lost,lost)

    print('5. random tapping');n0=len(er)
    await g.evaluate("""async()=>{let s=7;const R=n=>(s=(s*16807)%2147483647)%n;const B=()=>[...document.querySelectorAll('button')].filter(b=>!b.disabled&&b.offsetParent&&b.id!=='lgo');
      for(let i=0;i<4000;i++){const k=R(10);if(k<6){const b=B();b[R(b.length)].click()}else if(k<8){const r=document.getElementById('board').getBoundingClientRect();document.getElementById('board').dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:r.x+R(1000)/1000*r.width,clientY:r.y+R(1000)/1000*r.height}))}else{const e=document.getElementById('time');e.value=300+R(1171);e.dispatchEvent(new Event('input'))}
        if(i%200===0)await new Promise(r=>setTimeout(r,5))}}""")
    await g.click('#all');r=await g.evaluate(lights);say=await g.inner_text('#say');check('4,000 random taps: no errors, still drawing',len(er)==n0 and r[0]>0 and r[1] and 'undefined' not in say and 'NaN' not in say,er[n0:n0+2])
    miss=await g.evaluate("""()=>{let bad=0,n=0;const e=document.getElementById('time');document.querySelector('[data-d="0"]').click();e.value=500;e.dispatchEvent(new Event('input'));const sv=document.getElementById('board');for(const b of document.querySelectorAll('#board .bus')){const r=b.lastChild.getBoundingClientRect();n++;sv.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:r.x+r.width/2,clientY:r.y+r.height/2}));if(!/near/.test(document.getElementById('say').textContent))bad++}return[n,bad]}""")
    check('tapping any lit light says which bus it is',miss[1]==0,f'{miss[0]} tapped, {miss[1]} silent');await g.context.close()

    print('6. slow device')
    if ENG=='chromium' and FULL:
      g=await page(390,844,'',device_scale_factor=3);cdp=await g.context.new_cdp_session(g);await cdp.send('Emulation.setCPUThrottlingRate',{'rate':6});await g.click('[data-s="120"]')
      f=await g.evaluate("""()=>new Promise(r=>{const o=[];let l=performance.now();const s=l;(function k(n){o.push(n-l);l=n;n-s<8000?requestAnimationFrame(k):r(o.slice(3).sort((a,b)=>a-b))})(l)})""")
      check('phone six times slower, fastest speed: stays smooth',f[int(len(f)*.95)]<50 and f[-1]<250,f'middle frame {f[len(f)//2]:.0f} ms, slowest 5% from {f[int(len(f)*.95)]:.0f} ms, worst {f[-1]:.0f} ms');await g.context.close()

    print('7. screens');wide=[];small=[];cut=[]
    for w,h in((320,568),(360,740),(390,844),(430,932),(844,390),(768,1024),(1024,768),(1188,863),(1366,1024),(1920,1080),(2560,1440)):
      for zoomed in(0,1):
        g=await page(w,h,'')
        if zoomed:await g.add_style_tag(content='html{font-size:200%}body{font-size:200%}')if 0 else await g.evaluate("document.body.style.fontSize='24px'")
        r=await g.evaluate("""()=>[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('button,#tabs a,input:not([type=range])')].filter(b=>b.offsetParent&&(b.offsetHeight<44||b.offsetWidth<44)).map(b=>b.textContent||b.id),[...document.querySelectorAll('button,#tabs a,h1,p,dt,dd,#clock')].filter(b=>b.offsetParent&&(b.scrollWidth>b.clientWidth+1)&&getComputedStyle(b).display!=='inline').map(b=>b.id||b.textContent.slice(0,30))]""")
        if r[0]>0:wide.append((w,h,zoomed,r[0]))
        if r[1] and not zoomed:small.append((w,h,r[1][:3]))
        if r[2]:cut.append((w,h,zoomed,r[2][:3]))
        await g.context.close()
    check('11 screens, normal and large text: nothing wider than the screen',not wide,wide);check('no text cut off',not cut,cut[:4]);check('every button at least 44 px',not small,small[:3])
    g=await page(1188,863,"Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})");await g.fill('#atkey','k');S['f']=lambda:wrap(good());await g.click('#lgo');await asyncio.sleep(.6);check('storage blocked: live still works',await num(g)==120);await g.context.close()
    for tz in('Pacific/Auckland','America/Los_Angeles','Asia/Kolkata'):
      g=await page(1188,863,'',timezone_id=tz);await g.click('#now');c=await g.inner_text('#clock');S.setdefault('tz',set()).add(re.sub(r'\s','',c));await g.context.close()
    check('the clock is Auckland time wherever the device is',len(S['tz'])<=2,S['tz'])
    g=await page(1188,863,'',reduced_motion='reduce');check('Reduce Motion: starts still',await g.inner_text('#play')=='Replay the day')
    con=await g.evaluate("""()=>{const L=c=>{const q=c.match(/[\\d.]+/g).slice(0,3).map(v=>(v/=255)<=.03928?v/12.92:((v+.055)/1.055)**2.4);return .2126*q[0]+.7152*q[1]+.0722*q[2]},bg=e=>{for(;e;e=e.parentElement){const c=getComputedStyle(e).backgroundColor;if(!/, 0\\)|transparent/.test(c))return c}return'rgb(255,255,255)'};return[...document.querySelectorAll('h1,h2,p,dt,dd,button,span,#clock,small')].filter(e=>e.offsetParent&&e.textContent.trim()&&!e.disabled).map(e=>{const a=L(getComputedStyle(e).color),b=L(bg(e));return[+((Math.max(a,b)+.05)/(Math.min(a,b)+.05)).toFixed(1),e.textContent.slice(0,20)]}).filter(q=>q[0]<4.5)}""");check('all page text easy to read (4.5:1 or better)',not con,con[:3])
    check('no page or security errors all the way through',not er,sorted(set(er))[:3]);await b.close()
  print(AREA+' ok' if not bad else AREA+' FAILED: '+'; '.join(bad));sys.exit(bool(bad))
asyncio.run(main())
