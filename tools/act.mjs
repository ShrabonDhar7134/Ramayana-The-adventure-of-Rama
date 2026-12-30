// plays scenes 7 and later with real key presses (or touches): node act.mjs <scene> <outprefix> [WxH] [touch] [miss]
import {open,run} from './play.mjs';const a=process.argv.slice(2),[N,o]=a,sz=a.find(x=>/^\d+x\d+$/.test(x))||'1225x838',touch=a.includes('touch'),[w,h]=sz.split('x').map(Number),{p,close}=await open(`go=${N}&dpr=${a.includes('big')?1:.6}`,w,h,touch);
let n=0,miss=a.includes('miss')?1:0,looks=0,last=-9,seen='';const shot=async t=>{console.log(n,t);await p.screenshot({path:`${o}-${String(n++).padStart(2,'0')}.png`})};
const held=new Set(),key=async(k,on)=>{if(on&&!held.has(k)){held.add(k);await p.keyboard.down(k)}else if(!on&&held.has(k)){held.delete(k);await p.keyboard.up(k)}},rel=async()=>{for(const k of [...held])await key(k,false)};
const T0=Date.now();let s;while(Date.now()-T0<+(process.env.SEC||105)*1000){s=await p.evaluate(()=>({n:G.nav.sceneN,t:G.t,x:G.si.x,nx:G.next?.x,ctl:G.ctl,lock:!!G.lock,ok:!!G.path?.ok,path:!!G.path,pull:G.si.pull,back:!!G.backOn,deer:G.de.on&&G.de.x,shots:(G.shots||[]).length,over:!!G.over,brief:!!document.querySelector('.brief .go'),sheet:[...document.querySelectorAll('.sheet')].pop()?.innerText.slice(0,40),act:document.querySelector('.act').classList.contains('v'),talk:document.querySelector('.talk.v')?.innerText.replace(/\n+/g,' | ')}));
if(s.n!=N||s.over)break;if(s.talk&&s.talk!==seen){seen=s.talk;await run(p,.7);await shot(s.talk)}
if(s.sheet){await rel();await run(p,.4);await shot('SHEET '+s.sheet);await p.evaluate(()=>{const s=[...document.querySelectorAll('.sheet')].pop(),q=s.querySelector('#go');if(q){s.querySelector('[data-i]').click();q.click()}else(s.querySelector('#st')||s.querySelector('.btn')).click()});await run(p,.3);continue}
if(s.brief){await rel();await run(p,.3);await shot('BRIEF');await p.keyboard.press('Enter');await run(p,.3);continue}
if(!s.ctl){await rel();await run(p,.4);if(s.talk)await p.keyboard.press('Enter');continue}
if(s.lock&&(s.path||s.act)&&!s.back){await key('d',false);const go=miss?s.pull>.6:s.ok;if(go){await shot('AIM '+(s.ok?'gold':'early'));miss=0;await key('e',false);for(let i=0;i<4;i++){await run(p,.14);await shot('fly')}}else await key('e',true);await run(p,.1);continue}
if(s.lock){await rel();await run(p,.3);continue}
if(s.back){await key('d',true);if(s.x>1500+looks*600&&looks<3){looks++;await key('d',false);await key('q',true);await run(p,1.8);await shot('LOOK '+looks);await key('q',false);await run(p,.4)}}
else if(s.nx!=null){const d=s.nx-s.x;if(s.act){await key('d',false);await key('a',false);await p.keyboard.down('e');await run(p,.1);await p.keyboard.up('e')}else{await key('d',d>0);await key('a',d<0)}}
else await key('d',true);
await run(p,.15);if(s.t-last>3){last=s.t;await shot('walk '+(s.x|0))}}
await rel();await run(p,.5);await shot('END '+JSON.stringify(s));await close();
