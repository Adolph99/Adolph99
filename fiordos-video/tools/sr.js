const tf=require('@tensorflow/tfjs');const wasm=require('@tensorflow/tfjs-backend-wasm');const fs=require('fs');const {execFileSync}=require('child_process');
class MB extends tf.layers.Layer{constructor(c){super(c);this.beta=c.beta}call(i){return tf.mul(Array.isArray(i)?i[0]:i,this.beta)}static get className(){return 'MultiplyBeta'}getConfig(){return{...super.getConfig(),beta:this.beta}}}
class PS extends tf.layers.Layer{constructor(c){super(c)}computeOutputShape(s){return[s[0],s[1]==null?null:s[1]*2,s[2]==null?null:s[2]*2,3]}call(i){return tf.depthToSpace(Array.isArray(i)?i[0]:i,2,'NHWC')}static get className(){return 'PixelShuffle2x'}}
tf.serialization.registerClass(MB);tf.serialization.registerClass(PS);
(async()=>{wasm.setWasmPaths(__dirname+'/node_modules/@tensorflow/tfjs-backend-wasm/dist/');wasm.setThreadsCount(2);await tf.setBackend('wasm');await tf.ready();
const D=__dirname+'/node_modules/@upscalerjs/esrgan-thick/models/x2/';const j=JSON.parse(fs.readFileSync(D+'model.json'));const W=j.weightsManifest;const b=Buffer.concat(W.flatMap(g=>g.paths.map(p=>fs.readFileSync(D+p))));
const m=await tf.loadLayersModel(tf.io.fromMemory({modelTopology:j.modelTopology,weightSpecs:W.flatMap(g=>g.weights),weightData:b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}));
const [inp,out,w,h]=[process.argv[2],process.argv[3],+process.argv[4],+process.argv[5]];const s=new Uint8Array(fs.readFileSync(inp));const X=tf.tensor(s,[h,w,3],'float32').div(255);const O=Buffer.alloc(w*h*12);const T=96,P=12;let t0=Date.now(),k=0;
for(let y=0;y<h;y+=T)for(let x=0;x<w;x+=T){const a=Math.max(0,y-P),c=Math.max(0,x-P),e=Math.min(h,y+T+P),f=Math.min(w,x+T+P);const r=tf.tidy(()=>m.predict(X.slice([a,c,0],[e-a,f-c,3]).expandDims(0)).squeeze().clipByValue(0,1).mul(255).round());const q=await r.data();r.dispose();const rw=(f-c)*2;
for(let yy=y*2;yy<Math.min(h,y+T)*2;yy++)for(let xx=x*2;xx<Math.min(w,x+T)*2;xx++){const i=((yy-a*2)*rw+(xx-c*2))*3,o=(yy*w*2+xx)*3;O[o]=q[i];O[o+1]=q[i+1];O[o+2]=q[i+2]}
if(++k%10==0)console.log(k,(Date.now()-t0)/k|0,'ms/tesela')}
fs.writeFileSync(out,O);console.log('fin',(Date.now()-t0)/1000)})().catch(e=>{console.error(e);process.exit(1)});
