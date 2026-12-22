// node tools/render.mjs hoja salida.jpg 1 5 9 ...  |  node tools/render.mjs video salida.mp4 [ancho] [fps] [desde] [hasta]
import http from 'http';import fs from 'fs';import path from 'path';import {spawn,execFileSync} from 'child_process';import {createRequire} from 'module';
const {chromium}=createRequire(import.meta.url)('playwright');
const raiz=path.resolve(import.meta.dirname,'..'),tipo={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
const sv=http.createServer((q,r)=>{const f=path.join(raiz,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':tipo[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>sv.on('listening',r));const url=`http://127.0.0.1:${sv.address().port}/src/index.html`;
const [,,modo,sal,...ar]=process.argv;
async function pag(w){const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:w,height:Math.round(w*16/9)}});p.on('console',m=>{if(m.type()==='error'||m.type()==='warning'&&/THREE/.test(m.text()))console.error(m.text())});p.on('pageerror',e=>console.error(e.message));await p.goto(url+'?w='+w);await p.waitForFunction('window.listo',null,{timeout:90000});return{b,p}}
const foto=async(p,t)=>{await p.evaluate(t=>window.cuadro(t),t);return p.screenshot({type:'jpeg',quality:93})};
if(modo==='hoja'){const w=+(process.env.W||324),dir=fs.mkdtempSync('/tmp/hoja');const n=Math.min(3,ar.length);let i=0;
  await Promise.all(Array.from({length:n},async()=>{const{b,p}=await pag(w);for(let k;(k=i++)<ar.length;)fs.writeFileSync(`${dir}/${String(k).padStart(3,'0')}.jpg`,await foto(p,+ar[k]));await b.close()}));
  execFileSync('ffmpeg',['-v','error','-y','-i',`${dir}/%03d.jpg`,'-vf',`tile=${Math.min(6,ar.length)}x${Math.ceil(ar.length/6)}:padding=6`,'-frames:v','1','-q:v','3',sal]);
}else{const w=+(ar[0]||540),fps=+(ar[1]||30),a=+(ar[2]||0),z=+(ar[3]||169),N=Math.round((z-a)*fps),P=4,partes=[];
  await Promise.all(Array.from({length:P},async(_,j)=>{const{b,p}=await pag(w);const i0=Math.floor(N*j/P),i1=Math.floor(N*(j+1)/P),f=`${sal}.${j}.mp4`;partes[j]=f;
    const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf',w>600?'17':'22','-pix_fmt','yuv420p',f],{stdio:['pipe','inherit','inherit']});
    for(let i=i0;i<i1;i++){const d=await foto(p,a+i/fps);if(!ff.stdin.write(d))await new Promise(r=>ff.stdin.once('drain',r));if((i-i0)%150===0)console.log(j,i-i0,'/',i1-i0)}
    ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()}));
  fs.writeFileSync(sal+'.txt',partes.map(f=>`file '${path.resolve(f)}'`).join('\n'));execFileSync('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',sal+'.txt','-c','copy',sal]);partes.concat(sal+'.txt').forEach(f=>fs.unlinkSync(f))}
sv.close();
