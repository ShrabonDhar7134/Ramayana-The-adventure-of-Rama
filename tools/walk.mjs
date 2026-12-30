// strips of Sita standing, walking and reaching, close up
import {open,run} from './play.mjs';const {p,close}=await open('',420,560);let n=0;const snap=async l=>{await p.screenshot({path:`/tmp/w/${String(n++).padStart(2,'0')}-${l}.png`})};import fs from 'fs';fs.rmSync('/tmp/w',{recursive:true,force:true});fs.mkdirSync('/tmp/w');
await p.evaluate(()=>{G.manual=true;document.getElementById('hud').style.display='none';G.camK=30;G.zoom=1.75;G.camY=740;G.fade=1;G.si.x=1500;G.tick0=G.ticks.add(()=>{G.camX=G.si.x+20;G.cam.x=G.camX});});
await run(p,1.2);await snap('idle');await p.evaluate(()=>{G.ctl=true;G.In.r=1});await run(p,1.5);for(let i=0;i<8;i++){await run(p,.1);await snap('walk')}
await p.evaluate(()=>{G.In.r=0;G.In.l=1});await run(p,1.2);await snap('left');await p.evaluate(()=>{G.In.l=0});await run(p,1.0);await snap('idle2');
await p.evaluate(()=>{G.si.want({reach:1,up:-8,fore:2,head:-7,lean:-3});G.si.basket=false});await run(p,1);await snap('reach');await p.evaluate(()=>{G.si.want({reach:0,up:58,fore:-30,head:0,lean:-7});G.si.basket=true;G.zoom=3.4;G.camY=600;G.si.face=1});await run(p,1);await snap('close');await close();
