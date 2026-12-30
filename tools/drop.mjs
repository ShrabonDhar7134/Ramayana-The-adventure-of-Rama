// plays scene 13 with real keys or touches: node drop.mjs outprefix [WxH] [touch] [miss]
import {open,run} from './play.mjs';const a=process.argv.slice(2),o=a[0],sz=a.find(x=>/^\d+x\d+$/.test(x))||'1225x838',touch=a.includes('touch');let miss=a.includes('miss');const [w,h]=sz.split('x').map(Number),{p,close}=await open('go=13&dpr=.6',w,h,touch);
let down=false;const key=async on=>{if(on===down)return;down=on;if(touch)await p.evaluate(on=>{const b=document.querySelector('.pad [data-k=act]');b.setPointerCapture=()=>{};const r=b.getBoundingClientRect();if(on&&(!r.width||r.right>innerWidth||r.bottom>innerHeight))console.log('button not on screen');b.dispatchEvent(new PointerEvent(on?'pointerdown':'pointerup',{pointerId:1,bubbles:true}))},on);else await p.keyboard[on?'down':'up']('e')};
let n=0,last='',lastT=-9,early=false;const shot=async t=>{console.log(n,t);await p.screenshot({path:`${o}-${String(n++).padStart(2,'0')}.png`})},T0=Date.now();
while(Date.now()-T0<108000){const s=await p.evaluate(()=>({n:G.nav.sceneN,t:G.t,ctl:G.ctl,brief:!!document.querySelector('.brief .go'),picks:document.querySelectorAll('.picks button').length,act:document.querySelector('.act.v')?.innerText.replace(/\s+/g,' ')||'',task:document.querySelector('.task.v h3')?.parentNode.innerText.replace(/\s+/g,' ')||'',talk:document.querySelector('.talk.v p')?.innerText||''}));if(s.n!==13)break;
if(s.brief){await key(false);await run(p,.3);await shot('BRIEF');await p.keyboard.press('Enter');await run(p,.2);continue}
if(s.picks){await run(p,.3);await shot('PICKS '+s.picks);if(touch)await p.click('.picks button:last-child');else await p.keyboard.press(String(s.picks));await run(p,.3);continue}
const tag=s.task+'|'+s.talk;if(tag!==last&&tag!=='|'){last=tag;await run(p,.3);await shot(tag)}else if(s.t-lastT>3){lastT=s.t;await shot('.')}
if(!s.ctl){await key(false);await run(p,.4);if(s.talk){miss=miss&&!s.talk.startsWith('No. She');await p.evaluate(()=>{G.adv=true})}continue}
if(/Hold/.test(s.act)){await key(true);await run(p,.2);continue}
await key(false);await run(p,.12);if(!early&&!s.act&&/Wait/.test(s.task)){early=true;await key(true);await run(p,.1);await key(false);await shot('pressed too early')}
if(/Let go|Tap/.test(s.act)&&!miss){await shot('LET GO');await key(true);await run(p,.1);await key(false)}}
await run(p,.6);await shot('END scene '+await p.evaluate(()=>G.nav.sceneN+' over '+G.over));await close();
