/* Which timetable a day has: weekday, Saturday, or Sunday (public holidays run Sunday's). Holidays are worked out, only Matariki needs its table */
const HOLN={};
const MATARIKI={2026:'07-10',2027:'06-25',2028:'07-14',2029:'07-06',2030:'06-21',2031:'07-11',2032:'07-02',2033:'06-24',2034:'07-07',2035:'06-29',2036:'07-18',2037:'07-10',2038:'06-25'};
const HOL={};
function nzHolidays(y){if(HOL[y])return HOL[y];const S=new Set(),N=new Map(),d=(m,dd)=>new Date(Date.UTC(y,m-1,dd)),k=t=>t.toISOString().slice(0,10),add=(t,n)=>new Date(t.getTime()+n*864e5),dow=t=>t.getUTCDay(),
    A=(t,n)=>{const x=k(t);S.add(x);if(!N.has(x))N.set(x,n)};                     /* each day off with its name (Day off card, 20 Dec 2026) */
  const mon=t=>dow(t)===6?add(t,2):dow(t)===0?add(t,1):t;                       /* Waitangi, Anzac: a weekend day moves to Monday */
  const pair=(a,b,na,nb)=>{const D=dow(a);                                       /* Christmas + Boxing, 1 + 2 January */
    if(D===6){A(add(a,2),na);A(add(b,2),nb)}else if(D===5){A(a,na);A(add(b,2),nb)}else if(D===0){A(add(a,2),na);A(b,nb)}else{A(a,na);A(b,nb)}};
  pair(d(1,1),d(1,2),"New Year's Day","Day after New Year's Day");pair(d(12,25),d(12,26),'Christmas Day','Boxing Day');A(mon(d(2,6)),'Waitangi Day');A(mon(d(4,25)),'Anzac Day');
  const a=y%19,b=Math.floor(y/100),c=y%100,e=(19*a+b-Math.floor(b/4)-Math.floor((b-Math.floor((b+8)/25)+1)/3)+15)%30,i=Math.floor(c/4),l=(32+2*(b%4)+2*i-e-c%4)%7,m=Math.floor((a+11*e+22*l)/451),
    em=Math.floor((e+l-7*m+114)/31),ed=(e+l-7*m+114)%31+1,easter=d(em,ed);A(add(easter,-2),'Good Friday');A(add(easter,1),'Easter Monday');   /* Good Friday, Easter Monday */
  const nth=(mo,n)=>{let t=d(mo,1);while(dow(t)!==1)t=add(t,1);return add(t,7*(n-1))};A(nth(6,1),"King's Birthday");A(nth(10,4),'Labour Day');   /* King's Birthday, Labour Day */
  const j=d(1,29),off=[1,0,-1,-2,-3,3,2][dow(j)];A(add(j,off),'Auckland Anniversary Day');                                         /* Auckland Anniversary: the Monday nearest 29 January */
  if(MATARIKI[y])A(new Date(y+'-'+MATARIKI[y]+'T00:00:00Z'),'Matariki');HOLN[y]=N;return HOL[y]=S}
/* the Auckland day a moment belongs to: buses after midnight still belong to the day before, until 3am */
const dayOf=ms=>{const p=new Intl.DateTimeFormat('en-CA',{timeZone:'Pacific/Auckland',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',hourCycle:'h23'}).formatToParts(new Date(ms)),g=k=>p.find(x=>x.type===k).value,d=new Date(Date.UTC(+g('year'),g('month')-1,+g('day')));if(+g('hour')<3)d.setUTCDate(d.getUTCDate()-1);return d.toISOString().slice(0,10)};
/* days Auckland Transport gives another timetable, from its summer 2026 plan. Add each December's */
const SPECIAL={'2026-12-29':1,'2026-12-30':1,'2026-12-31':1};
/* {k: 0 weekday, 1 Saturday, 2 Sunday; h: the holiday's name}. Christmas and 1 January count on the day itself as well as the day off; a holiday on a Saturday keeps Saturday's */
function dayKind(ds){nzHolidays(+ds.slice(0,4));const real={'12-25':'Christmas Day','12-26':'Boxing Day','01-01':"New Year's Day",'01-02':"the day after New Year's Day"}[ds.slice(5)],h=real||HOLN[+ds.slice(0,4)].get(ds)||'',w=new Date(ds+'T00:00:00Z').getUTCDay();if(ds in SPECIAL)return{k:SPECIAL[ds],h:'the summer holidays'};return{k:w===6&&!/-(12-25|01-01)$/.test(ds)?1:h||w===0?2:0,h}}
/* A weekend's trips, estimated from the weekday ones: no peak extras, so 7am to 7pm runs at the middle of the day's gap (never closer than 10
   minutes), it starts a little later, and Sunday stops a little earlier. gapMin: at least this far apart all day (trains on Christmas Day) */
function weekend(T,k,gapMin,first=T[0][0]){const mid=T.filter(q=>q[0]>=600&&q[0]<840);if(mid.length<2)return[];
  const gs=mid.slice(1).map((q,i)=>q[0]-mid[i][0]).sort((a,b)=>a-b),g=Math.max(10,gapMin||0,gs[gs.length>>1]),a=Math.max(first,k===2?390:360),z=Math.min(T[T.length-1][0],k===2?1395:1440),o=[],near=m=>mid.reduce((x,q)=>Math.abs(q[0]-m)<Math.abs(x[0]-m)?q:x);
  const put=q=>{if(q[0]>=a&&q[0]<=z&&(!o.length||q[0]-o[o.length-1][0]>=g*.8))o.push(q)};
  for(const q of T)if(q[0]<420)put(q);
  for(let m=420+((mid[0][0]-420)%g);m<1140;m+=g)put([m,...near(m).slice(1)]);
  for(const q of T)if(q[0]>=1140)put(q);return o}
