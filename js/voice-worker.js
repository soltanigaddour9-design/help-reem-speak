/* Reem's voice. Runs inside the browser: text -> sounds (IPA) -> neural voice. Nothing is sent to a server. */
import {phonemize} from '../lib/phonemizer.mjs';
let ort,ses,cfg;
const base=new URL('../',import.meta.url).href;
async function fetchBar(url,cb){const r=await fetch(url);if(!r.ok)throw new Error(url+' '+r.status);const n=+r.headers.get('content-length')||21e6;if(!r.body||!r.body.getReader)return new Uint8Array(await r.arrayBuffer());
  const rd=r.body.getReader(),out=[];let g=0;for(;;){const {done,value}=await rd.read();if(done)break;out.push(value);g+=value.length;cb(Math.min(1,g/n));}
  const a=new Uint8Array(g);let o=0;for(const c of out){a.set(c,o);o+=c.length;}return a;}
async function init(){
  const src=await (await fetch(base+'lib/ort.wasm.min.js')).text();(0,eval)(src+';self.ort=ort;');ort=self.ort;
  ort.env.wasm.wasmPaths=base+'lib/';ort.env.wasm.numThreads=1;ort.env.wasm.proxy=false;
  cfg=await (await fetch(base+'voice/reem.json')).json();
  const m=await fetchBar(base+'voice/reem.onnx',p=>postMessage({type:'load',p}));
  ses=await ort.InferenceSession.create(m,{executionProviders:['wasm'],graphOptimizationLevel:'all'});
  postMessage({type:'ready'});}
/* names and Arabic words, written the way an English voice reads them well */
const SAY={reem:'Ream',adel:'Aadil',layan:'Laayaan',kader:'Kahder',allah:'Allaah',quran:'Kor-aan',abaya:'abaaya',inshallah:'inshaa Allaah',alhamdulillah:'Alhamdu lillaah',riyadh:'Riyaadh'};
async function ipa(text){
  text=text.replace(/[A-Za-z]+/g,w=>SAY[w.toLowerCase()]||w);
  const parts=text.replace(/[“”"]/g,'').replace(/[’]/g,"'").replace(/\s+/g,' ').split(/([.,!?;:…]+)/);let s='';
  for(let i=0;i<parts.length;i+=2){const t=(parts[i]||'').trim(),p=(parts[i+1]||'').slice(0,1).replace('…',',');
    if(t){const r=await phonemize(t,'en-gb-x-rp').catch(()=>phonemize(t,'en-gb'));s+=(s&&!s.endsWith(' ')?' ':'')+(Array.isArray(r)?r.join(' '):r).trim();}
    if(p)s+=p;}
  return s.normalize('NFD');}
async function say({id,text,speed=1,seed}){
  const ph=await ipa(text),ids=[1,0];for(const c of ph){const k=cfg.map[c];if(k===undefined)continue;ids.push(k,0);}ids.push(2);
  const f={input:new ort.Tensor('int64',BigInt64Array.from(ids.map(BigInt)),[1,ids.length]),input_lengths:new ort.Tensor('int64',BigInt64Array.from([BigInt(ids.length)]),[1]),scales:new ort.Tensor('float32',Float32Array.from([.55,1/speed,.7]),[3])};
  const o=await ses.run(f);const t=o[Object.keys(o)[0]].data;let mx=.01;for(let i=0;i<t.length;i++){const a=Math.abs(t[i]);if(a>mx)mx=a;}const g=Math.min(6,.92/mx),pcm=new Float32Array(t.length);for(let i=0;i<t.length;i++)pcm[i]=t[i]*g;
  postMessage({type:'said',id,pcm,sr:cfg.sr,ph},[pcm.buffer]);}
let q=Promise.resolve();
onmessage=e=>{const d=e.data;if(d.type==='init')q=q.then(init).catch(x=>postMessage({type:'fail',m:String(x&&x.message||x)}));else if(d.type==='say')q=q.then(()=>ses?say(d):Promise.reject(new Error('no voice'))).catch(x=>postMessage({type:'err',id:d.id,m:String(x&&x.message||x)}));};
