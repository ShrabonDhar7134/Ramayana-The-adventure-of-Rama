// quick look through part 1 or 2 with the helper playing: node auto.mjs "<query>" outprefix seconds every
import {open,run} from './play.mjs';const [,,q,o,S,E]=process.argv,{p,close}=await open(q+'&auto&go&dpr=.6',800,547);
for(let t=0,i=0;t<+S;t+=+E){await run(p,+E);await p.evaluate(()=>{document.querySelector('.brief:not(.x) .go')&&!G.over&&document.querySelector('.brief .go').click()});await p.screenshot({path:`${o}-${String(i++).padStart(2,'0')}.png`});if(await p.evaluate(()=>!!G.over))break}
console.log(o,JSON.stringify(await p.evaluate(()=>({t:G.t|0,x:G.si.x|0,load:G.si.load.length,deer:G.de.on,over:!!G.over}))));await close();
