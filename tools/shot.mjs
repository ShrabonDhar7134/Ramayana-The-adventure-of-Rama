// node shot.mjs out.png "viewer.html?..." [w h]   (several triples separated by --)
import {createRequire} from 'module';const require=createRequire('/home/user/dl/npm/');const pp=require('puppeteer-core');
import http from 'http';import fs from 'fs';import path from 'path';
const root='/home/user/game/web',mt={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.json':'application/json','.webp':'image/webp'};
const srv=http.createServer((q,s)=>{const p=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(p,(e,d)=>{if(e){s.writeHead(404);s.end();return}s.writeHead(200,{'content-type':mt[path.extname(p)]||'application/octet-stream'});s.end(d)})}).listen(0);
const port=srv.address().port;const b=await pp.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const jobs=process.argv.slice(2).join('\u0001').split('\u0001--\u0001').map(j=>j.split('\u0001'));
for(const [out,url,w=900,h=900] of jobs){const p=await b.newPage();await p.setViewport({width:+w,height:+h});p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('>',t.slice(0,900))});p.on('pageerror',e=>console.log('ERR',e.message.slice(0,900)));
await p.goto(`http://localhost:${port}/${url}`);await p.waitForFunction('window.done',{timeout:60000,polling:200}).catch(e=>console.log('timeout'));await p.screenshot({path:out});await p.close();}
await b.close();srv.close();
