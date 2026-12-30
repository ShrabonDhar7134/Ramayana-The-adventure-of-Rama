// plays with real key presses through the browser: node keys.mjs 1|2 outprefix [WxH] [touch]
import {open,run} from './play.mjs';const [,,part,o,sz='1225x838',touch]=process.argv,[w,h]=sz.split('x').map(Number),{p,close}=await open(`go&dpr=.5&from=${part}`,w,h,!!touch);let n=0;const shot=async()=>p.screenshot({path:`${o}-${String(n++).padStart(2,'0')}.png`}),st=()=>p.evaluate(()=>({t:G.t,x:G.si.x,v:G.si.v,nx:G.next&&G.next.x,lock:!!G.lock,pull:!!G.pulling,load:G.si.load.length,dx:G.de.x,on:G.de.on,neck:G.de.neck,ctl:G.ctl,over:!!G.over,brief:!!document.querySelector('.brief'),act:document.querySelector('.act').classList.contains('v')}));
const held=new Set(),key=async(k,on)=>{if(on&&!held.has(k)){held.add(k);await p.keyboard.down(k)}else if(!on&&held.has(k)){held.delete(k);await p.keyboard.up(k)}},rel=async()=>{for(const k of [...held])await key(k,false)};let last=-9,s,b=0,wasLoad=0;const T0=Date.now();
while(Date.now()-T0<75000){s=await st();if(s.over){await shot();break}if(s.brief){await rel();await run(p,.2);await shot();await p.keyboard.press('Enter');b++;await run(p,.2);continue}
 if(!s.ctl){await rel();await run(p,.5);continue}
 if(part==='1'&&!s.on){if(s.pull){await key('d',false);await key('a',false);await key('e',true)}else if(s.lock)await rel();else if(s.act){await key('a',false);await key('d',false);await key('e',false);await key('e',true)}else{await key('e',false);await key('d',s.nx>s.x);await key('a',s.nx<s.x)}}
 else{const d=s.dx-s.x,graze=s.neck<-20,far=Math.abs(d)>1050;await key('Shift',!far);await key('d',(graze||far)&&d>0);await key('a',(graze||far)&&d<0)}
 await run(p,.12);if(s.t-last>5){last=s.t;await shot()}if(part==='1'&&s.on)break}
await rel();console.log(part,sz,JSON.stringify(s),'popups',b,'real s',(Date.now()-T0)/1000|0);await close();
