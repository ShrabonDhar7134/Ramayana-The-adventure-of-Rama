// strips of one of the cast: node hero.mjs rama  -> /tmp/h_rama.png pieces
import {open,run} from './play.mjs';import fs from 'fs';const id=process.argv[2],d=`/tmp/h_${id}`;fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d);const {p,close}=await open(`who=${id}&dpr=1`,430,440);let n=0;const snap=()=>p.screenshot({path:`${d}/${String(n++).padStart(2,'0')}.png`}),fr=(k=1)=>p.evaluate(k=>{for(let i=0;i<k;i++)G.render(1/30,i<k-1)},k);
await p.waitForFunction(i=>G.hero&&G.hero.id===i,{timeout:20000},id);await p.evaluate(()=>{G.manual=true;document.getElementById('hud').style.opacity=0;G.camK=30;G.zoom=1.5;G.camY=700;G.fade=1;G.si.x=1560;G.ticks.add(()=>{G.camX=G.si.x;G.cam.x=G.camX})});await fr(20);await snap();
await p.evaluate(()=>{G.si.face=-1});for(let i=0;i<7;i++){await fr(2);await snap()}
await p.evaluate(()=>{G.In.r=1});await fr(40);for(let i=0;i<8;i++){await fr(4);await snap()}
await p.evaluate(()=>{G.In.r=0;G.In.act=1});for(let i=0;i<5;i++){await fr(6);await snap()}await p.evaluate(()=>{G.In.act=0});for(let i=0;i<3;i++){await fr(3);await snap()}
await close();
