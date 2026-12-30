// node shoot.js sheet b1,b2,...  |  node shoot.js render
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),D=path.resolve(__dirname,'..')
const N=1152,W=4;(async()=>{const br=await chromium.launch(),mode=process.argv[2]
 const mk=async()=>{const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+D+'/src/reel.html');await p.evaluate('init()');return p}
 if(mode=='sheet'){const p=await mk();fs.mkdirSync(D+'/prev',{recursive:true});for(const f of fs.readdirSync(D+'/prev'))fs.unlinkSync(D+'/prev/'+f);let i=0;for(const b of process.argv[3].split(',')){await p.evaluate(f=>render(f),Math.round(b*12));await p.screenshot({path:`${D}/prev/${String(i++).padStart(2,'0')}.png`})}}
 else{fs.mkdirSync(D+'/fr',{recursive:true});await Promise.all([...Array(W).keys()].map(async w=>{const p=await mk();for(let f=w;f<N;f+=W){await p.evaluate(f=>render(f),f);await p.screenshot({path:`${D}/fr/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:95})}}))}
 await br.close()})()
