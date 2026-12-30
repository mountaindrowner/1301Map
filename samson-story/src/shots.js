const MAG='<svg width=50 height=50 viewBox="0 0 50 50" fill=none stroke="#202124" stroke-width=6 stroke-linecap=round><circle cx=21 cy=21 r=16 /><path d="M33 33L46 46"/></svg>'
const have=a=>a.filter(k=>META[k])
// most recognisable first; anything not downloaded is skipped
const ORDER=have(['solomon','film1','rubensdel','lion17','guercino','carolsfeld','bloch','massys','burgkmair','dorelion','michel','dalzlion','braeu','rubenslion','durer','torre','bellange','mill','guercino2','monaco','matham','cranach','gates','film2','doredeath'])
const flick=[];for(let i=0;i<12;i++)flick.push([20+i*.5,.5]);for(let i=0;i<8;i++)flick.push([26+i*.25,.25])
const FL=flick.map(([at,d],i)=>{const k=ORDER[i%ORDER.length];return{src:`../img/${k}.jpg`,k,at,off:at+d,z:i%2?[1.0,1.07]:[1.12,1.03]}})
const pill=(cam,top)=>{const p=$('pill',cam);p.style.top=top+'px';p.innerHTML=MAG+'<span></span>';p.sp=p.querySelector('span');return p}
const BUILD={
 type(o,cam){o.p=pill(cam,1210);o.p.style.transformOrigin='50% 50%'},
 grid(o,cam,loads){o.sc=$('cam',cam);o.tiles=[];const y=[600,600],gk=[...ORDER];while(gk.length<18)gk.push(ORDER[gk.length%ORDER.length])
  gk.forEach((k,i)=>{const m=META[k],c=y[0]<=y[1]?0:1,h=474*m.h/m.w,e=$('tile',o.sc);e.style.left=(56+c*494)+'px';e.style.top=y[c]+'px';e.innerHTML=`<img src="../img/${k}_t.jpg"><p>Samson</p><p>${m.l}${m.y?' · '+m.y:''}</p>`;loads.push(e.firstChild.decode());o.tiles.push(e);y[c]+=h+120})
  o.hd=$('shade',cam);o.hd.style.cssText='background:#fff;height:566px;border-bottom:2px solid #dadce0';o.p=pill(o.hd,290);o.p.sp.textContent='samson';const t=$('tabs',o.hd);t.style.top='474px';t.innerHTML='<span>All</span><b>Images</b><span>Videos</span><span>News</span>'},
 flick(o,cam){o.late=()=>{};o.tag=$('tag',o.el);o.tag.style.zIndex=2},
 hole(o,cam){o.h=$('hole',cam);o.h.style.zIndex=1;o.zl=1;o.h.style.transformOrigin='50% 42%'}
}
const CUSTOM={
 flick(o,b){o.tag.style.top=(b<24?918:b<26?998:868)+'px'},
 type(o,b){const n=Math.max(0,Math.min(6,Math.floor((b-14.25)/.25+1.001))),s='samson'.slice(0,n);o.p.sp.innerHTML=s+(b<15.75?'<i></i>':'');const a=(b-14)*12;o.p.style.transform=`translateY(${500*(1-out(a/4))}px) scale(${b>=15.75?.965:1})`},
 grid(o,b){const a=(b-16)*12;o.tiles.forEach((e,i)=>{const v=(b-16-i*.16)*12;e.style.visibility=v>=0?'visible':'hidden';e.style.transform=`scale(${.7+.3*out(v/4)})`});const q=clamp((b-17.4)/2.6);o.sc.style.transform=`translateY(${-1900*q*q*q-60*q}px)`},
 hole(o,b){o.h.style.visibility=b>=43?'visible':'hidden';const q=clamp((b-46)/2);o.h.style.transform=`scale(${1+40*Math.pow(q,3)})`;o.lines.forEach(l=>{l.w.style.zIndex=2;if(b>47.2)l.w.style.visibility='hidden'})}
}
const SHOTS=[
{at:0,lines:[{t:'NOWHERE',h:.9,at:0},{t:'IN THE',h:.6,at:1.2,m:'left'},{t:'BIBLE',h:1.3,at:2}]},
{at:4,lines:[{t:'DOES IT SAY',h:.55,at:4},{t:'SAMSON',h:1.3,at:6},{t:'WAS',h:.9,at:7}]},
{at:8,lines:[{t:'BIG.',h:1.3,at:8,strike:11.25,rot:-3},{t:'IMPOSING.',h:.8,at:9,m:'left',strike:11.5,rot:2},{t:'MUSCULAR.',h:.8,at:10.5,m:'right',strike:11.75}]},
{at:12,bg:'r',fg:'k',lines:[{t:'NOT',h:1,at:12},{t:'ONCE.',h:1,at:13}]},
{at:14,bot:1140,custom:'type',build:'type',lines:[{t:'NOW GOOGLE',h:.8,at:14,m:'squash',p:.4},{t:'HIM.',h:1.2,at:15,p:.6,c:'r'}]},
{at:16,bg:'w',build:'grid',custom:'grid',lines:[]},
{at:20,custom:'flick',build:'flick',imgs:FL,shake:12,top:1010,bot:1590,shade:'linear-gradient(transparent 45%,rgba(11,10,9,.62) 72%)',lines:[{t:'WE MADE HIM',h:.7,at:20,off:24},{t:'BIG.',h:1.3,at:22,off:24}],over:[{t:'BIGGER.',at:24,off:26,top:1090},{t:'BIGGER.',at:26,off:28,top:960}]},
{at:28,shake:16,x:44,top:1080,bot:1590,imgs:[{src:'../img/r_arms.jpg',at:28,off:29.5},{src:'../img/r_chest.jpg',at:29.5,off:31},{src:'../img/r_back.jpg',at:31,off:32}],shade:'linear-gradient(transparent 50%,rgba(11,10,9,.8) 74%)',lines:[],over:[{t:'THE ARMS.',at:28,off:29.5,top:1130},{t:'THE CHEST.',at:29.5,off:31,top:1130},{t:'THE BACK.',at:31,off:32,top:1130}]},
{at:32,imgs:[{src:'../img/cranach.jpg',at:32,z:[1.25,1.05],pos:'60% 45%'}],shade:'linear-gradient(rgba(11,10,9,.15) 30%,rgba(11,10,9,.86) 58%)',top:900,bot:1560,gap:24,lines:[{t:'DELILAH',h:1,at:32},{t:'HAD TO ASK',h:.9,at:33.2,c:'r'},{t:'WHERE HIS STRENGTH',h:.55,at:34.8,m:'left'},{t:'CAME FROM.',h:.8,at:36.2,m:'right'}],ref:{t:'JUDGES 16:6',at:33.2,y:1600}},
{at:38,bg:'r',fg:'k',lines:[{t:'NOBODY ASKS',h:.6,at:38},{t:'THAT ABOUT',h:.6,at:39.5,m:'left'},{t:'BICEPS.',h:1.4,at:40.5}]},
{at:42,imgs:[{src:'../img/lion17.jpg',at:42,z:[1,1]}],custom:'hole',build:'hole',top:1330,bot:1590,shade:'linear-gradient(transparent 58%,rgba(11,10,9,.75) 74%)',lines:[{t:'IT WAS',h:1,at:42,off:43,c:'b'},],over:[{t:'NEVER',at:43,off:44,top:1330,c:'r'},{t:'NEVER HIM.',at:44,top:1330,c:'r'}]},
{at:48,bg:'b',fg:'k',shake:14,lines:[{t:'THE SPIRIT',h:.9,at:48},{t:'OF THE LORD',h:.6,at:49.6,m:'rise'},{t:'CAME MIGHTILY',h:.75,at:52},{t:'UPON HIM.',h:1.05,at:54}],ref:{t:'JUDGES 14:6',at:54}},
{at:56,lines:[{t:'BUT WE',h:1,at:56},{t:'KEEP MAKING',h:.7,at:56.9,m:'left'},{t:'IT ABOUT',h:.8,at:58,m:'right'}]},
{at:59,bg:'r',fg:'k',lines:[{t:'US.',at:59}]},
{at:60,fg:'r',lines:[{t:'OUR STRENGTH.',h:.8,at:60,strike:66,sc:'b',rot:2},{t:'OUR PART.',h:1,at:62,strike:66.5,sc:'b',rot:-3},{t:'OUR STORY.',h:.9,at:64,strike:67,sc:'b',rot:1.5}]},
{at:68,bg:'b',fg:'k',shake:5,lines:[{t:'MY STRENGTH',h:.8,at:68,m:'rise'},{t:'IS MADE',h:.55,at:70,m:'rise'},{t:'PERFECT IN',h:.95,at:71.1,m:'rise'},{t:'WEAKNESS.',h:1,at:74,m:'rise',fade:[74.3,75.8]}],ref:{t:'2 CORINTHIANS 12:9',at:74}},
{at:76,lines:[{t:'GOD NEVER',h:.8,at:76},{t:'ASKED FOR',h:.7,at:77.5,m:'left'},{t:'MUSCLE.',h:1.2,at:78.6,strike:79.4,rot:-3}]},
{at:80,bg:'b',fg:'k',lines:[{t:'HE ASKED FOR',h:.55,at:80},{t:'OBEDIENCE.',h:1.3,at:82}]},
{at:84,bg:'r',fg:'k',lines:[{t:'ARE YOU',h:.7,at:84},{t:'STRONG',h:1.2,at:85},{t:'ENOUGH',h:1,at:86}]},
{at:88,bg:'b',fg:'k',shake:30,lines:[{t:'TO',h:.55,at:88},{t:'OBEY?',h:1.45,at:88.4}]},
]
