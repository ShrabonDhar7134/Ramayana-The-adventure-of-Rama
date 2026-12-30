// strips of a turn, a walk, a reach: node turn.mjs   -> /tmp/tn/*.png
import {open,run} from './play.mjs';import fs from 'fs';fs.rmSync('/tmp/tn',{recursive:true,force:true});fs.mkdirSync('/tmp/tn');const {p,close}=await open('dpr=1',330,440);let n=0;const snap=async l=>p.screenshot({path:`/tmp/tn/${String(n++).padStart(2,'0')}-${l}.png`});
await p.evaluate(()=>{G.manual=true;document.getElementById('hud').style.display='none';G.camK=30;G.zoom=1.75;G.camY=740;G.fade=1;G.si.x=1500;G.si.want({away:0});G.ticks.add(()=>{G.camX=G.si.x+10;G.cam.x=G.camX})});await run(p,.6);await snap('stand');
const fr=()=>p.evaluate(()=>{G.render(1/30)});
if(!process.argv[2]){await p.evaluate(()=>{G.si.face=-1});for(let i=0;i<14;i++){await fr();await snap('turn')}
await p.evaluate(()=>{G.ctl=true;G.In.r=1});await run(p,1.5);for(let i=0;i<8;i++){await run(p,.1);await snap('walk')}
await p.evaluate(()=>{G.In.r=0});await run(p,2.6);await snap('rest');await p.evaluate(()=>{G.si.aim=[G.si.x+112,575];G.si.want({reach:1})});await run(p,1);await snap('reach');await p.evaluate(()=>{G.si.want({reach:0,away:.7})});await run(p,1);await snap('away');await p.evaluate(()=>{G.si.want({away:0});G.ctl=true;G.In.l=1});await run(p,1.5);await snap('left')}
else{await p.evaluate(()=>{const d=G.de;d.on=true;d.back=false;d.x=1500;d.y=1003;d.a=1;G.si.x=1500;G.si.y=3000;d.face=1;G.zoom=1.3});await run(p,1);await snap('deer');await p.evaluate(()=>{G.de.face=-1});for(let i=0;i<9;i++){await fr();await snap('deer')}}
await close();
