/* The bus board: Auckland's frequent isthmus buses as lights on a train-map style board. network.js holds the streets, lights and timetable */
{
const D=BUS_BOARD;
const $=i=>document.getElementById(i),NS='http://www.w3.org/2000/svg',svg=$('board'),hyp=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
let t=450,speed=1,playing=true,follow=true,kind=0,hol='',today='',shown='',late=false,only=new Set(),live=null,sel=null,zoom=innerWidth<760?3.6:1,buses=[];
const el=(n,a,p=svg)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);p.append(e);return e};
/* services: real road length, then the streets each runs along in order, then its route's lights in order */
const GR=D.G,VB=[-14,-2,73.5,45];
for(const r of D.V){r.id=r.g;r.g=GR[r.g][0];let s=0;r.S=r.s.map(([e,o,p])=>{let c=0;const C=p.map((q,i)=>i?c+=hyp(q,p[i-1]):0),g={e,o,s,n:c,p,C};s+=c;return g});r.len=s;
  r.leds=r.S.flatMap(g=>D.L.flatMap((l,i)=>l[2]===r.id&&l[3]===g.e?[[i,g.s+(g.o>0?l[4]:1-l[4])*g.n,g.o]]:[])).sort((a,b)=>a[1]-b[1])}
/* s = metres from the outer end; one row of lights serves both ways */
const ledAt=(r,s)=>r.leds.reduce((a,b)=>Math.abs(b[1]-s)<Math.abs(a[1]-s)?b:a);
/* drawing: one line and one row of lights per route, side by side where they share a street */
svg.setAttribute('viewBox',VB.join(' '));
for(const[a,b]of[[1,1],[VB[2]-1,1],[1,VB[3]-1],[VB[2]-1,VB[3]-1]].map(q=>[VB[0]+q[0],VB[1]+q[1]]))el('circle',{cx:a,cy:b,r:.36,fill:'var(--bg)',stroke:'#e0b65a','stroke-width':.28});
const T=(x,y,s,a='start',z=.86,p=svg)=>{const e=el('text',{x,y,'font-size':z,'text-anchor':a},p);e.textContent=s;return e};
/* the bus roundel beside the title: our own bus (GlanceOS), not a copy of Auckland Transport's logo */
const BUS=['M7.6 2.5h8.8a3.6 3.6 0 0 1 3.6 3.6v8.8a3.6 3.6 0 0 1 -3.6 3.6h-8.8a3.6 3.6 0 0 1 -3.6 -3.6v-8.8a3.6 3.6 0 0 1 3.6 -3.6zM7.6 6.8h8.8a1.4 1.4 0 0 1 1.4 1.4v3a1.4 1.4 0 0 1 -1.4 1.4h-8.8a1.4 1.4 0 0 1 -1.4 -1.4v-3a1.4 1.4 0 0 1 1.4 -1.4zM9.35 4.25h5.3a0.75 0.75 0 0 1 0.75 0.75v0a0.75 0.75 0 0 1 -0.75 0.75h-5.3a0.75 0.75 0 0 1 -0.75 -0.75v-0a0.75 0.75 0 0 1 0.75 -0.75zM6.9 15.3a1.2 1.2 0 1 0 2.4 0a1.2 1.2 0 1 0 -2.4 0zM14.7 15.3a1.2 1.2 0 1 0 2.4 0a1.2 1.2 0 1 0 -2.4 0z','M6.9 17.4h0.6a1.2 1.2 0 0 1 1.2 1.2v1.4a1.2 1.2 0 0 1 -1.2 1.2h-0.6a1.2 1.2 0 0 1 -1.2 -1.2v-1.4a1.2 1.2 0 0 1 1.2 -1.2zM16.5 17.4h0.6a1.2 1.2 0 0 1 1.2 1.2v1.4a1.2 1.2 0 0 1 -1.2 1.2h-0.6a1.2 1.2 0 0 1 -1.2 -1.2v-1.4a1.2 1.2 0 0 1 1.2 -1.2z'];
{const g=el('g',{id:'busic',transform:`translate(${VB[0]+3.65} ${VB[1]+3.4})`},svg);el('circle',{r:1.25,fill:'#f9ea07'},g);const b=el('g',{transform:'scale(.073) translate(-12 -11.85)',fill:'#03192e'},g);for(const d of BUS)el('path',{d,'fill-rule':'evenodd'},b)}
T(VB[0]+5.4,VB[1]+3.2,'Auckland Isthmus',undefined,1.5);T(VB[0]+5.4,VB[1]+4.55,'Frequent buses',undefined,1.05);
const RP=el('g',{}),LG=el('g',{}),GL=el('g',{}),HB=el('g',{}),names=el('g',{class:'names'}),O=el('g',{}),TG=el('g',{});
const RT=GR.map(([,c],i)=>{const g=el('g',{class:'rt',style:'--c:'+c},LG);for(const k of['gap','ln'])for(const[j,d]of D.P)if(j===i)el('path',{d,class:k},g);for(const[j,x,y]of D.T)if(j===i)el('circle',{cx:x,cy:y,r:.2,class:'end'},g);D.L.forEach(l=>{if(l[2]===i)el('circle',{class:'off',cx:l[0],cy:l[1],r:.075},g)});return g});
const OV=D.X.map(([i,d])=>{const g=el('g',{class:'rt',style:'--c:'+GR[i][1]},LG);for(const k of['gap','ln'])el('path',{d,class:k},g);return[i,g]});
/* interchanges, like Auckland Transport's maps: a white bead for each line with its colour in the middle, beads side by side merging inside one black outline. The links between them are straight */
const HS=[],HUBL=new Set(D.H.flatMap(h=>h[1].map(m=>m[0]+' '+m[1])));
for(const[k,m,w,t]of D.H){const q=(D.S||{})[k];if(q){const[a,b,r]=q,sg=el('radialGradient',{id:'sea'},HB);for(const[o,c]of[[0,'#1d4f9a'],[1,'#0a1f4a']])el('stop',{offset:o,'stop-color':c},sg);for(const[o,z]of[[.95,.16],[.6,.3],[.27,.5]])el('circle',{class:'wave',cx:a,cy:b,r:r+o,opacity:z},RP);el('circle',{class:'sea',cx:a,cy:b,r},HB);el('circle',{class:'shore',cx:a,cy:b,r},HB);}for(const c of['edge','in']){if(t)el('path',{class:c+' link',d:t},HB);if(w)el('path',{class:c+' neck',d:w},HB);for(const[x,y,i]of m){const b=el('path',{class:c+' stop',d:`M${x} ${y}h0`},HB);if(c==='in')HS.push([i,b])}}
  for(const[x,y,i]of m)HS.push([i,el('circle',{cx:x,cy:y,r:.13,class:'at',fill:GR[i][1]},HB)])}
const TAG=D.B.map(([i,s,x,y,w,h])=>{const g=el('g',{class:'tag'},TG);el('rect',{x:x-w/2,y:y-h/2,width:w,height:h,rx:h*.3,fill:GR[i][1]},g);T(x,y+.26,s,'middle',.72,g);return[i,g]});
/* names, with a train or ferry badge beside the ones where you can change to one: the title's bus badge, for trains (our own drawing too) */
const TRAIN=['M12 2.6C7.4 2.6 5 4.6 5 8V15.2A3 3 0 0 0 8 18.2H16A3 3 0 0 0 19 15.2V8C19 4.6 16.6 2.6 12 2.6ZM10 4.7H14A.75 .75 0 0 1 14 6.2H10A.75 .75 0 0 1 10 4.7ZM8.3 7.6H15.7A1.2 1.2 0 0 1 16.9 8.8V11A1.2 1.2 0 0 1 15.7 12.2H8.3A1.2 1.2 0 0 1 7.1 11V8.8A1.2 1.2 0 0 1 8.3 7.6ZM8.5 14A1.15 1.15 0 1 0 8.5 16.3A1.15 1.15 0 1 0 8.5 14ZM15.5 14A1.15 1.15 0 1 0 15.5 16.3A1.15 1.15 0 1 0 15.5 14Z','M8.3 19.2H10.5L9.9 20H14.1L13.5 19.2H15.7L18 22.2H15.8L15.2 21.4H8.8L8.2 22.2H6Z'];
const FERRY=['M11.1 2.2H12.9V4H15.4L16.4 8H18.2V12.1L20.6 12.9L18 18.6C17 18.6 16.4 18.1 15.6 17.6C14.6 18.3 13.4 18.8 12 18.8C10.6 18.8 9.4 18.3 8.4 17.6C7.6 18.1 7 18.6 6 18.6L3.4 12.9L5.8 12.1V8H7.6L8.6 4H11.1ZM9.8 5.4L9.2 7.8H14.8L14.2 5.4ZM7.4 9.5V11.5L12 10L16.6 11.5V9.5Z','M3.6 19.9C5 19.9 5.8 19.6 7 18.9C10 20.6 14 20.6 17 18.9C18.2 19.6 19 19.9 20.4 19.9V21.5C19 21.5 18 21.2 17 20.7C14 22.2 10 22.2 7 20.7C6 21.2 5 21.5 3.6 21.5Z'];
const badge=(k,P,x,y,z=1)=>{const g=el('g',{class:k,transform:`translate(${x} ${y}) scale(${z})`},names);el('circle',{r:.48,fill:'#f9ea07'},g);const b=el('g',{transform:'scale(.0335) translate(-12 -12.3)',fill:'#03192e'},g);for(const d of P)el('path',{d,'fill-rule':'evenodd'},b)};
for(const[s,x,y,a,,,,,tr,fe,z]of D.N){T(x,z?y-.28+z*.35:y,s,a,z||.8,names);if(tr)badge('tr',TRAIN,tr,y-.28);if(fe)badge('fe',FERRY,fe,y-.28)}
for(const[a,b]of Object.values(D.S||{})){badge('tr',TRAIN,a-.6,b,1.12);badge('fe',FERRY,a+.6,b,1.12)}
/* timetable */
function progress(q,m){const x=m-q[0];if(x<0||x>q[1])return null;if(!q[2])return x/q[1];for(let i=1;i<q[2].length;i++)if(x<=q[2][i][0]){const a=q[2][i-1],b=q[2][i];return a[1]+(x-a[0])/(b[0]-a[0]||1)*(b[1]-a[1])}return 1}
/* each service's trips for the kind of day being shown. After a Friday or Saturday some routes also run at 1am, 2am and 3am */
const trips=r=>r.t[kind]===1?r.t[1]:r.t[kind];
function sched(m){const o=[];for(const r of D.V)trips(r).forEach((T,way)=>{for(const q of T){if(q[0]>m)break;const f=progress(q,m);if(f!=null)o.push({r,way,s:(way?1-f:f)*r.len,end:q[0]+q[1]})}});
  if(follow&&late&&m>1440)for(const r of D.V)if(r.l)for(const h of[1500,1560,1620]){const q=[h+r.l[1],r.l[2]],f=progress(q,m);if(f!=null)o.push({r,way:r.l[0],s:(r.l[0]?1-f:f)*r.len,end:q[0]+q[1]})}
  return o}
const fmt=m=>{m=Math.floor(m)%1440;const h=Math.floor(m/60);return[(h%12||12)+':'+String(m%60).padStart(2,'0'),h<12?'am':'pm']};
const nowMin=()=>{const p=new Intl.DateTimeFormat('en-NZ',{timeZone:'Pacific/Auckland',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).formatToParts(new Date()),g=k=>+p.find(x=>x.type===k).value,m=g('hour')*60+g('minute')+g('second')/60;return m<180?m+1440:m};
const lit=new Map();
/* a soft glow in the route's colour round each bus, over the lines but under the interchanges, names and other buses */
const DF=el('defs',{});GR.forEach(([,c],i)=>{const g=el('radialGradient',{id:'gl'+i},DF);for(const[o,a]of[[0,.75],[.35,.6],[.65,.22],[1,0]])el('stop',{offset:o,'stop-color':c,'stop-opacity':a},g)});
const glow=([x,y,i],q)=>el('circle',{cx:x,cy:y,r:only.size?1.05:q[0]>1?.95:.8,fill:`url(#gl${i})`,class:'glow'},GL);
/* a lit light: white with its route's colour round it, a white ring for two or more buses, arrows when its route is picked out */
function lamp([x,y,i,,,hx,hy],q){const big=only.size>0,two=q[0]>1,g=el('g',{class:'bus',style:'--c:'+GR[i][1]},O),dot=(r,c)=>el('circle',{cx:x,cy:y,r,class:c},g);
  /* at an interchange it is the same symbol, filling that line's bead inside the black outline */
  if(!big&&HUBL.has(x+' '+y)){if(two){dot(.345,'rim');dot(.275,'two')}const R=two?.205:.235;dot(R,'disc');dot(R*.52,'core');return g}
  const R=big?.34:.19;if(two)dot(R+.09,'two');
  if(big)for(const[bit,k]of[[1,1],[2,-1]])if(q[1]&bit){const a=hx*k,b=hy*k,m=R+(two?.09:0),P=(f,s)=>`${(x+a*f-b*s).toFixed(2)} ${(y+b*f+a*s).toFixed(2)}`;el('path',{class:'arr',d:`M${P(m+.42,0)}L${P(m-.02,.3)}L${P(m-.02,-.3)}Z`},g)}
  dot(R,'disc');dot(R*.58,'core');return g}
function draw(){
  buses=live?live.buses:sched(t);const cnt={},now=new Map();
  for(const b of buses){cnt[b.r.g]=(cnt[b.r.g]||0)+1;if(only.size&&!only.has(b.r.g)){b.led=-1;continue}const[i,,o]=ledAt(b.r,b.s);b.led=i;const q=now.get(i)||[0,0];q[0]++;q[1]|=(o>0)===!b.way?1:2;now.set(i,q)}
  const key=q=>(q[0]>1?'2':'1')+(only.size?q[1]:'');
  for(const[i,o]of lit)if(!now.has(i)||key(now.get(i))!==o.k){o.g.remove();o.w.remove();lit.delete(i)}
  for(const[i,q]of now)if(!lit.has(i))lit.set(i,{g:lamp(D.L[i],q),w:glow(D.L[i],q),k:key(q)})
  for(const[g]of GR)$('n-'+g).textContent=cnt[g]||0;
  $('n-all').textContent=buses.length;
  const[a,z]=fmt(live?nowMin():t);$('clock').innerHTML=a+'<small>'+z+'</small>';
  if(!live){if(document.activeElement!==$('time')||playing)$('time').value=t;$('nil').hidden=!(follow&&!buses.length);const q=Math.floor((t-300)/15);bars.forEach((e,i)=>e.classList.toggle('on',i===q))}
  if(sel!=null)tell()}
let said='';
function where(b){const g=b.r.S.find(g=>b.s<=g.s+g.n)||b.r.S.at(-1);let i=1;while(i<g.p.length-1&&g.C[i]<b.s-g.s)i++;const p=g.p[i];return D.N.reduce((m,n)=>Math.hypot(n[4]-p[0],n[5]-p[1])<Math.hypot(m[4]-p[0],m[5]-p[1])?n:m)[0]}
const TO={VIA:'the city',CIV:'the city',BRI:'Waitematā',KRD:'Karanga-a-Hape',GRB:'Blockhouse Bay',NMS:'Newmarket',MEO:'Pt Chevalier'};
function tell(){const L=buses.filter(b=>b.led===sel);const s=L.length?L.slice(0,4).map(b=>{const to=b.r.to[b.way],n=b.r.c==='INN'?(b.way?'anticlockwise':'clockwise'):'to '+(b.r.c==='70'&&!b.way?'Waitematā':b.r.c==='70'?'Panmure and Botany':TO[to]||(D.N.find(n=>n[6]===to)||[to])[0]);return`<b>${b.r.n||(b.r.g===b.r.c.replace(/\D+$/,'')?b.r.c:b.r.g)}</b> near ${where(b)}, ${n}`+(b.occ?`, ${b.occ}`:'')}).join('<br>'):'Nothing at that light right now.';if(s!==said)$('say').innerHTML=said=s}
svg.addEventListener('click',e=>{const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());let b=-1,m=1;D.L.forEach((l,i)=>{const q=Math.hypot(l[0]-p.x,l[1]-p.y)-(lit.has(i)?.35:only.size&&!only.has(GR[l[2]][0])?9:0);if(q<m){m=q;b=i}});if(b>=0){sel=b;tell()}});
/* route buttons */
$('routes').innerHTML='<button id="all" class="wide" aria-pressed="true">All routes <span id="n-all"></span></button>'+GR.map(([g,c])=>`<button data-g="${g}" class="${g.length>3?'wide':''}" style="--c:${c}" aria-pressed="false">${g}<span id="n-${g}"></span></button>`).join('');
function pick(){document.querySelectorAll('[data-g]').forEach(b=>b.setAttribute('aria-pressed',only.has(b.dataset.g)));$('all').setAttribute('aria-pressed',!only.size);
  svg.classList.toggle('some',only.size>0);RT.forEach((g,i)=>{const on=only.has(GR[i][0]);g.classList.toggle('on',on);if(on)LG.append(g)});[...TAG,...HS,...OV].forEach(([i,g])=>g.classList.toggle('on',only.has(GR[i][0])));
  for(const[,o]of lit){o.g.remove();o.w.remove()}lit.clear();sel=null;draw()}
$('routes').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.id==='all')only.clear();else only.has(b.dataset.g)?only.delete(b.dataset.g):only.add(b.dataset.g);pick()};
/* day chart and controls */
let bars=[],top=0;function chart(){shown=today;const cn=[];for(let m=300;m<1470;m+=15)cn.push(sched(m+7).length);if(!top){const k=kind;kind=0;for(let m=300;m<1470;m+=15)top=Math.max(top,sched(m+7).length);kind=k}$('hist').innerHTML=cn.map(v=>`<i style="height:${Math.max(3,Math.min(100,v/top*100))}%"></i>`).join('');bars=[...$('hist').children]}
const DN=()=>{const n=['weekday','Saturday','Sunday'][kind];return follow?(hol?`Right now. It's ${hol}, so buses run the ${n} timetable`:`Right now, from the ${n} timetable`):`Replaying a ${n}, from its timetable`};
function ui(){document.body.classList.toggle('lv',!!live);$('play').textContent=follow?'Replay the day':playing?'Pause':'Play';$('now').textContent=follow?'Showing now':'Back to now';$('now').setAttribute('aria-pressed',follow);document.querySelectorAll('[data-d]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.d===kind));document.querySelectorAll('[data-s]').forEach(b=>b.setAttribute('aria-pressed',!follow&&+b.dataset.s===speed));$('mode').textContent=live?live.msg:DN();for(const i of['play','time','now'])$(i).disabled=!!live}
/* follow = the board keeps real time. Moving the slider, picking a speed or another day leaves it; "Now" comes back */
$('play').onclick=()=>{if(follow){follow=false;t=300;speed=30;playing=true}else playing=!playing;ui();draw()};
$('time').oninput=e=>{if(follow){follow=false;playing=false}t=+e.target.value;ui();draw()};
document.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{if(follow){follow=false;t=Math.max(300,Math.min(1470,t))}speed=+b.dataset.s;playing=true;ui()});
document.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>{if(follow&&+b.dataset.d!==kind){follow=false;playing=false;t=Math.max(300,Math.min(1470,t))}kind=+b.dataset.d;chart();ui();draw()});
const goNow=()=>{follow=true;speed=1;playing=true;const k=dayKind(today=dayOf(Date.now()));late=[5,6].includes(new Date(today+'T00:00:00Z').getUTCDay());if(kind!==k.k||shown!==today)kind=k.k,chart();hol=k.h;t=nowMin()};
$('now').onclick=()=>{goNow();ui();draw()};
let full=false;
/* how wide the whole map is at no zoom: the page's width, or in full screen as big as fits both ways */
const fitW=()=>{const p=$('pan');return full?Math.min(p.clientWidth,p.clientHeight*VB[2]/VB[3]):p.clientWidth};
function size(z,cx,cy){const p=$('pan'),x=cx??(p.scrollLeft+p.clientWidth/2)/p.scrollWidth,y=cy??(p.scrollTop+p.clientHeight/2)/p.scrollHeight;zoom=Math.max(1,Math.min(6,z));svg.style.width=full?Math.floor(zoom*fitW())+'px':zoom*100+'%';p.style.maxHeight=!full&&zoom>1?Math.max(p.clientWidth*VB[3]/VB[2],Math.min(innerHeight*.62,560))+'px':'none';p.scrollLeft=x*p.scrollWidth-p.clientWidth/2;p.scrollTop=y*p.scrollHeight-p.clientHeight/2;$('zo').disabled=zoom<=1;$('zi').disabled=zoom>=6}
/* full screen: the map, the clock and a few buttons. Where the browser has no full screen (iPhone), the board fills the window instead.
   The screen is kept awake while it is on, and the buttons fade after a few seconds without a touch */
let was=1,awake=null,idle=0;
const fsOn=()=>document.fullscreenElement||document.webkitFullscreenElement,
  stir=()=>{document.body.classList.remove('idle');clearTimeout(idle);if(full)idle=setTimeout(()=>document.body.classList.add('idle'),4000)},
  wake=async()=>{try{if(full&&!document.hidden){const w=await navigator.wakeLock.request('screen');if(full)awake=w;else w.release()}}catch{}},
  fitFull=()=>{const p=$('pan'),w=fitW();size(w<700?Math.max(13.75*VB[2]/w,p.clientHeight>p.clientWidth?p.clientHeight/(w*VB[3]/VB[2]):1):1,.5,.33)};
function setFull(on){if(on===full)return;if(on)was=zoom;full=on;document.body.classList.toggle('full',on);$('fs').setAttribute('aria-label',on?'Leave full screen':'Full screen');$('fst').textContent=on?'Exit':'Full screen';stir();
  if(on){fitFull();wake()}else{if(awake)awake.release().catch(()=>{});awake=null;size(was,.5,.33)}}
$('fs').onclick=()=>{if(full){setFull(false);if(fsOn())(document.exitFullscreen||document.webkitExitFullscreen).call(document)}
  else{setFull(true);const e=document.documentElement,f=e.requestFullscreen||e.webkitRequestFullscreen;try{const r=f&&f.call(e);if(r&&r.catch)r.catch(()=>{})}catch{}}};
for(const e of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(e,()=>{if(!fsOn())setFull(false)});
addEventListener('keydown',e=>{stir();if(e.key==='Escape'&&full&&!fsOn())setFull(false)});
for(const e of['pointermove','pointerdown'])addEventListener(e,stir,{passive:true});
document.addEventListener('visibilitychange',wake);
addEventListener('resize',()=>{if(full)fitFull()});
$('zi').onclick=()=>size(zoom*1.5);$('zo').onclick=()=>size(zoom/1.5<1.2?1:zoom/1.5);
let last=performance.now(),acc=0;
(function loop(n){const dt=Math.min(1000,n-last);last=n;acc+=dt;if(follow&&!live){const d=dayOf(Date.now());if(d!==today){goNow();ui()}t=nowMin()}else if(playing&&!live){t+=dt/60000*speed;if(t>1470)t=300}if(acc>200){acc=0;if(playing||live)draw()}requestAnimationFrame(loop)})(last);
/* live buses from Auckland Transport. The key is typed here once and stays in this browser's storage */
const KEY='busboard-at',KX=111320*Math.cos(36.885*Math.PI/180),GAP=30,DARK=120000,prev=new Map();let timer,lastOk=0,wait=GAP,busy=false;
const kept=()=>{try{return localStorage.getItem(KEY)||''}catch{return''}};let key=kept();
const OCC=['empty','plenty of seats','a few seats','standing room','very full','full','not taking passengers'],OCN=['EMPTY','MANY_SEATS_AVAILABLE','FEW_SEATS_AVAILABLE','STANDING_ROOM_ONLY','CRUSHED_STANDING_ROOM_ONLY','FULL','NOT_ACCEPTING_PASSENGERS'];
const BY=new Map(D.V.map(r=>[r.c,r]));for(const[a,b]of[['27T','27H'],['67','67A'],['CITYLINK','CTY'],['INNERLINK','INN'],['OUTERLINK','OUT'],['TAMAKILINK','TMK']])if(!BY.has(a)&&BY.has(b))BY.set(a,BY.get(b));
/* the nearest point on the bus's own route, and which way it is heading; more than 200 m away = not on this board */
function fix(R,p,h){let best=null;const r=R;for(const g of r.S)for(let i=1;i<g.p.length;i++){const a=g.p[i-1],c=g.p[i],l=g.C[i]-g.C[i-1];if(!l)continue;const f=Math.max(0,Math.min(1,((p[0]-a[0])*(c[0]-a[0])+(p[1]-a[1])*(c[1]-a[1]))/l/l)),d=hyp(p,[a[0]+f*(c[0]-a[0]),a[1]+f*(c[1]-a[1])]);if(d>=200)continue;const dot=(h[0]*(c[0]-a[0])+h[1]*(c[1]-a[1]))/l/Math.hypot(...h),cost=d+(1-Math.abs(dot))*60;if(!best||cost<best.cost)best={r,cost,s:g.s+g.C[i-1]+f*l,way:dot>=0?0:1}}return best}
/* the time by the feed's own clock, so a device set wrong still works, and a feed that has stopped moving still grows old */
let head=0,headAt=0;const feedNow=j=>{const h=Number((j.response||j).header?.timestamp);if(!(h>1e9&&h<1e11))return Date.now()/1000;if(h!==head){head=h;headAt=Date.now()}return head+(Date.now()-headAt)/1000};
function read(E,now){const out=[],seen=new Set(),newest=new Map();let unsure=0;
  const idOf=v=>String((v.vehicle&&v.vehicle.id)||v.trip.trip_id);
  for(const e of E){const v=e&&e.vehicle;if(v&&v.trip){const i=idOf(v),o=newest.get(i);if(!o||!(Number(v.timestamp)<=Number(o.timestamp)))newest.set(i,v)}}
  for(const e of E){const v=e&&e.vehicle,tr=v&&v.trip,r=tr&&BY.get(String(tr.route_id||'').replace(/-\d+$/,'').toUpperCase());if(!r||!v.position||newest.get(idOf(v))!==v||!(Math.abs(now-Number(v.timestamp))<=300))continue;
    const lat=Number(v.position.latitude),lon=Number(v.position.longitude);if(!Number.isFinite(lat)||!Number.isFinite(lon))continue;
    const p=[(lon-174.77)*KX,(lat+36.885)*111320],id=idOf(v);seen.add(id);
    let o=prev.get(id);if(!o||o.trip!==tr.trip_id){o={trip:tr.trip_id,p,h:null};prev.set(id,o)}
    if(hyp(p,o.p)>35){o.h=[p[0]-o.p[0],p[1]-o.p[1]];o.p=p}
    const br=Number(v.position.bearing),h=o.h||(br?[Math.sin(br*Math.PI/180),Math.cos(br*Math.PI/180)]:null);if(!h){unsure++;continue}
    const b=fix(r,p,h);if(b){const r=b.r;const x=v.occupancy_status;out.push({r,s:b.s,way:b.way,occ:OCC[typeof x==='number'?x:OCN.indexOf(x)]||''})}}
  for(const id of prev.keys())if(!seen.has(id))prev.delete(id);
  return{out,unsure}}
const tidy=()=>{const m=nowMin(),[a,z]=fmt(m);return a+z};
function say(x){$('lst').textContent=x}
async function poll(){
  if(!live||busy)return;busy=true;const me=live;
  try{const r=await fetch('https://api.at.govt.nz/realtime/legacy/vehiclelocations',{headers:{'Ocp-Apim-Subscription-Key':key},signal:AbortSignal.timeout(20000)});
    if(live!==me)return;
    if(r.status===401||r.status===403){try{localStorage.removeItem(KEY)}catch{}key='';stop();say('Auckland Transport did not accept that key. Check it and paste it again.');return}
    if(r.status===429)wait=Math.min(300,wait*2);if(!r.ok)throw 0;
    const j=await r.json();if(live!==me)return;const E=(j.response&&j.response.entity)||j.entity;if(!Array.isArray(E))throw 0;
    const q=read(E,feedNow(j));live.buses=q.out;lastOk=Date.now();wait=GAP;live.msg='Live from Auckland Transport';
    say(q.out.length?`Live, updated ${tidy()}.`+(q.unsure?` ${q.unsure} more will appear once they move.`:''):`Connected at ${tidy()}, but nothing on these routes is reporting right now.`)}
  catch{if(live===me){const old=Date.now()-lastOk>DARK;if(old)live.buses=[];live.msg=old?'No live data, so the lights are off':'Live from Auckland Transport';say(old?"Can't reach Auckland Transport, so the lights are off. Still trying.":"The last update didn't arrive, so this is the one before. Trying again.")}}
  finally{busy=false;if(live&&live!==me)poll();else if(live){ui();draw();clearTimeout(timer);if(!document.hidden)timer=setTimeout(poll,wait*1000)}}}
document.addEventListener('visibilitychange',()=>{if(live&&!document.hidden){if(Date.now()-lastOk>DARK)live.buses=[];clearTimeout(timer);draw();poll()}});
function stop(){live=null;clearTimeout(timer);$('lx').hidden=true;$('lf').hidden=false;$('atkey').hidden=!!key;say(key?'Showing the timetable.':'To see real buses, paste your Auckland Transport key. It stays in this browser.');ui();draw()}
function go(){lastOk=Date.now();wait=GAP;live={buses:[],msg:'Connecting'};$('lx').hidden=false;$('lf').hidden=true;$('atkey').value='';sel=null;clearTimeout(timer);say('Connecting to Auckland Transport.');ui();draw();poll()}
$('lf').onsubmit=e=>{e.preventDefault();const k=$('atkey').value.trim();if(k){key=k;try{localStorage.setItem(KEY,k)}catch{}}if(key)go();else say('Paste your key first.')};$('lx').onclick=stop;
if(follow)goNow();else chart();ui();pick();key?go():stop();size(zoom,.5,.33);requestAnimationFrame(()=>size(zoom,.5,.33));
}
