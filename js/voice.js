/* Voice: real voice in the browser (jenny, British English). If it cannot load, the phone's own voice is used. */
export class Voice{
 constructor(ac){this.ac=ac;this.ready=false;this.failed=false;this.p=0;this.id=0;this.wait=new Map();this.cache=new Map();this.onstate=()=>{};}
 start(){if(this.w)return;try{this.w=new Worker(new URL('./voice-worker.js',import.meta.url),{type:'module'});this.w.onerror=()=>this.fail();this.w.onmessage=e=>{const d=e.data;
   if(d.type==='load'){this.p=d.p;this.onstate();}else if(d.type==='ready'){this.ready=true;this.p=1;this.onstate();}else if(d.type==='fail')this.fail();
   else{const r=this.wait.get(d.id);this.wait.delete(d.id);if(!r)return;d.type==='said'?r.ok(this.pack(d)):r.no(new Error(d.m));}};this.w.postMessage({type:'init'});}catch(e){this.fail();}}
 fail(){this.failed=true;for(const r of this.wait.values())r.no(new Error('voice'));this.wait.clear();this.onstate();}
 pack(d){let a=0,b=d.pcm.length-1;const th=.012;while(a<b&&Math.abs(d.pcm[a])<th)a++;while(b>a&&Math.abs(d.pcm[b])<th)b--;a=Math.max(0,a-400);b=Math.min(d.pcm.length,b+1800);const x=d.pcm.subarray(a,b),buf=this.ac.createBuffer(1,x.length,d.sr);buf.copyToChannel(x,0);return this.track(buf,x,d.sr,d.ph);}
 track(buf,x,sr,ph){const fr=60,n=Math.ceil(x.length/sr*fr),env=new Float32Array(n),h=sr/fr;let mx=.01;for(let i=0;i<n;i++){let s=0,k=0;for(let j=Math.floor(i*h);j<Math.min(x.length,(i+1)*h);j+=2){s+=x[j]*x[j];k++;}env[i]=Math.sqrt(s/Math.max(1,k));if(env[i]>mx)mx=env[i];}
  for(let i=0;i<n;i++)env[i]=Math.min(1,env[i]/mx*1.15);for(let i=1;i<n;i++)env[i]=Math.max(env[i],env[i-1]*.80);return{buf,dur:x.length/sr,env,vis:visemes(ph,x.length/sr,env,fr),fr};}
 say(text,speed=1){const k=speed+'|'+text;if(this.cache.has(k))return this.cache.get(k);const P=new Promise((ok,no)=>{if(!this.ready)return no(new Error('not ready'));const id=++this.id;this.wait.set(id,{ok,no});this.w.postMessage({type:'say',id,text,speed});}).catch(()=>{this.cache.delete(k);return this.guess(text,speed);});this.cache.set(k,P);return P;}
 /* no neural voice: guess the length, the phone's own voice speaks */
 guess(text,speed){const words=text.trim().split(/\s+/).length,dur=Math.max(.7,(words*.36+(text.match(/[.,!?]/g)||[]).length*.22)/speed),fr=60,n=Math.ceil(dur*fr),env=new Float32Array(n);for(let i=0;i<n;i++)env[i]=.45+.4*Math.abs(Math.sin(i*.31))*Math.abs(Math.cos(i*.07));return{sys:text,speed,dur,env,vis:visemes(text.toLowerCase(),dur,env,fr),fr};}
}
const V={a:'a','ɑ':'a','æ':'a','ʌ':'a','ɐ':'a','ɒ':'a','ə':'s','ɜ':'s','ɔ':'o','o':'o','u':'o','ʊ':'o','w':'o','ɹ':'o','e':'e','ɛ':'e','i':'e','ɪ':'e','j':'e','m':'n','b':'n','p':'n','f':'s','v':'s'};
function visemes(ph,dur,env,fr){const T=[];for(const c of (ph||'')){if('ˈˌ'.includes(c))continue;if(c==='ː'){if(T.length)T[T.length-1][1]+=.9;continue;}if('.!?;:,'.includes(c)){T.push(['n',c===','?1.6:3.2]);continue;}if(c===' '){if(T.length)T[T.length-1][1]+=.12;continue;}const v=V[c]||'s';T.push([v,'aeo'.includes(v)?1.45:.85]);}
 if(T.length&&T[T.length-1][0]==='n'&&T[T.length-1][1]>3)T[T.length-1][1]=.8;const sum=T.reduce((a,b)=>a+b[1],0)||1;let t=0;const out=[];for(const [v,w] of T){const d=w/sum*dur;out.push([t,v]);t+=d;}return out;}
export function mouthAt(tr,t){if(t<0||t>tr.dur)return'n';const e=tr.env[Math.min(tr.env.length-1,Math.floor(t*tr.fr))];if(e<.10)return'n';let v='s';const a=tr.vis;let lo=0,hi=a.length-1;while(lo<hi){const m=(lo+hi+1)>>1;a[m][0]<=t+.02?lo=m:hi=m-1;}if(a.length)v=a[lo][1];
 if(v==='n')return'n';if(v==='s')return e>.5?'e1':'s';if(v==='a')return e>.62?'a3':e>.28?'a2':'s';if(v==='e')return e>.5?'e2':'e1';return e>.5?'o2':'o1';}
