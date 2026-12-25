/* Which part of the network to show: #rapid, #north and so on. Each has its own map file; the board itself is the same.
   Name on the tab, then where a phone starts: how far across and down the board, and how far in */
const AREAS=[['rapid','Rapid transit',.51,.42,3],['central','Central',.5,.33,3.6],['north','North',.6,.62,3],['west','West',.34,.42,3],['south','South and East',.52,.62,3],['waiheke','Waiheke',.2,.55,2.2]];
const AREA=AREAS.find(a=>a[0]===location.hash.slice(1))||AREAS[1];
{const n=document.getElementById('tabs');for(const[k,t]of AREAS){const a=document.createElement('a');a.href='#'+k;a.textContent=t;if(k===AREA[0])a.setAttribute('aria-current','page');n.append(a)}
document.title=AREA[1]+' · Auckland transit board';
for(const f of[AREA[0]==='central'?'network.js':'areas/'+AREA[0]+'.js','days.js','board.js']){const s=document.createElement('script');s.src=f;s.async=false;document.body.append(s)}
addEventListener('hashchange',()=>location.reload())}
