/* The director: turns the students' choices into a film with cameras, light, voice, silence and an audience. */
import {clamp,mix,ease,Face} from './reem.js';
import {mouthAt} from './voice.js';
export const SPEED={slow:.86,normal:1,fast:1.32};
export function words(s){return (s||'').trim().split(/\s+/).filter(Boolean);}
export function lines(d){const L=[];const p=(id,t,o)=>{t=(t||'').trim();if(t)L.push({id,text:/[.!?…]$/.test(t)?t:t+'.',...(d.dir&&d.dir[id]||{}),...o});};
 p('hook',d.hook);p('idea',d.idea);p('p1',d.p1);p('p2',d.p2);p('p3',d.p3);p('end',d.end);return L;}
export function hookOK(d){const h=(d.hook||'').trim(),t=d.hookType,w=words(h).length;if(w<3||!t)return false;if(/^(hello|hi\b|good (morning|evening|afternoon)|my name is|today i (will|am going to) talk)/i.test(h))return false;if(t==='ask')return /\?/.test(h);if(t==='imagine')return /(imagine|picture|close your eyes|think of)/i.test(h);return true;}
export function score(d){let s=8;s+={friends:24,door:5,up:4,paper:0}[d.eyes]||0;s+={open:18,heart:18,clasp:11,cross:3,paper:0}[d.hands]||0;s+={still:11,walk:12,cross:3,rock:1}[d.feet]||0;s+={wait:9,now:3,um:0}[d.start]||0;s+=({slow:5,normal:6,fast:0}[d.speed]||0);
 if(hookOK(d))s+=12;const iw=words(d.idea).length;if(iw>2)s+=iw<=15?6:2;s+=[d.p1,d.p2,d.p3].filter(x=>words(x).length>2).length*1.4;if(words(d.end).length>2)s+=4;if(lines(d).some(l=>l.big>0))s+=5;return Math.round(clamp(s,0,100));}
export function coach(d){const good=[],next=[];const g=(c,a,b)=>c?good.push(a):next.push(b);
 g(hookOK(d),'Your first words catch people.',/^(hello|hi\b|good |my name)/i.test((d.hook||'').trim())?'Start with the hook. Say hello later.':d.hookType==='ask'&&!/\?/.test(d.hook||'')?'Your hook is a question. Add a question mark and let her voice go up.':'Make the first words stronger.');
 const iw=words(d.idea).length;g(iw>2&&iw<=15,'One clear idea in '+iw+' words.',iw>15?'Your idea has '+iw+' words. Can you say it in 15?':'Give her one clear idea.');
 g(d.eyes==='friends','She looks at people, one by one.','Change her eyes. The audience wants to see them.');
 g(lines(d).some(l=>l.big>0)||d.start==='wait','She is not afraid of silence.','Give her one silence before a big word.');
 g(['open','heart','clasp'].includes(d.hands),'Her hands are calm and open.','Her hands hide her. Open them.');
 g(['still','walk'].includes(d.feet),'Her feet are quiet.','Her feet are nervous. Can she stand still?');return{good,next};}
/* ---- idle picture for each step of the game ---- */
const cyc=(t,a,d)=>a[Math.floor(t/d)%a.length];
export function gaze(d,t,look){if(d.eyes==='paper')return'down';if(d.eyes==='door')return'right';if(d.eyes==='up')return'up';if(look==='left')return'left';if(look==='right')return'right';if(look==='mid')return'open';return cyc(t,['open','left','open','right'],1.5);}
export const bodyOf=h=>({open:'b1',heart:'b5',clasp:'b4',cross:'b3',paper:'b2'}[h]||'b4');
export const lowOf=f=>f==='cross'?'b6':null;
const small={h:1,m:.42,b:.42};
export function head(t,e,set){const k=small[set];return[(Math.sin(t*.83)*.0055+Math.sin(t*1.9)*.002)*k,(Math.sin(t*1.21)*.0035-(e||0)*.0065)*k,(Math.sin(t*.57)*.011+Math.sin(t*1.37)*.005+(e||0)*.006*Math.sin(t*2.2))*k];}
export function feetShot(f,t){if(f==='rock')return{k:'feet',key:cyc(t,['f37','f38','f37','f40'],.33),cam:{x:.5+Math.sin(t*4.7)*.012,y:.6,z:1.12}};if(f==='walk')return{k:'feet',key:cyc(t,['f38','f39','f40','f37'],.38),cam:{x:.5+((t*.03)%.06)-.03,y:.6,z:1.16}};if(f==='cross')return{k:'half',body:'b6',h:4.6,top:-3.42};return{k:'feet',key:'f37',cam:{x:.5,y:.6,z:1.1+Math.sin(t*.4)*.02}};}
export function idle(step,d,t,sp,a){ /* sp = {tr,t} while she speaks */
 const e=sp?sp.tr.env[Math.min(sp.tr.env.length-1,Math.max(0,Math.floor(sp.t*60)))]||0:0,br=Math.sin(t*1.5),z=1+Math.sin(t*.23)*.02;
 const cl=()=>d.eyes==='paper'&&step!=='style'?{k:'close',key:'h9'}:d.eyes==='up'&&step!=='style'&&!sp?{k:'close',key:'h11'}:{k:'close',key:'h8'};
 if(step==='story'||step==='name')return{k:'still',key:'g28',cam:{x:mix(.68,.74,.5+.5*Math.sin(t*.1)),y:.55,z:1.05+Math.sin(t*.13)*.04},air:.5};
 if(step==='calm')return{k:'medium',key:'m43',cam:{x:.632,y:.34,z:1.55+.05*Math.sin(t*.7)},hv:head(t,0,'m'),breathe:br*2,shutEyes:true};
 if(step==='style'){const k=Math.floor(t/4.2)%3;return k===0?{k:'half',body:'b4',h:2.25,top:.04,hv:head(t,0,'b'),breathe:br}:k===1?{...cl(),hv:head(t,0,'h'),z}:{k:'wide',body:'b1',px:.5,cam:{x:.5,y:.47,z:a>1.2?2:2.1},hv:head(t,0,'b'),breathe:br};}
 if(step==='eyes')return{...cl(),hv:head(t,e,'h'),z};
 if(step==='hands')return{k:'half',body:bodyOf(d.hands),h:d.hands==='clasp'?1.7:2.0,top:.05,hv:head(t,e,'b'),breathe:br};
 if(step==='feet'){const k=t%6;return k<3.4?feetShot(d.feet,t):{k:'wide',body:bodyOf(d.hands),low:lowOf(d.feet),px:d.feet==='walk'?.5+Math.sin(t*1.0)*.05:.5,sway:d.feet==='rock'?Math.sin(t*4.7)*.02:0,cam:{x:.5,y:.47,z:2.05},hv:head(t,0,'b'),breathe:br};}
 const h=d.hands;if(h==='open'||h==='heart'||h==='paper'){const key=h==='heart'?'m43':h==='paper'?'m42':(sp?(Math.floor(sp.t/1.5)%2?'m44':'m41'):cyc(t,['m41','m44'],3.4));return{k:'medium',key,cam:{x:.632,y:a>1.2?.44:.40,z:(a>1.2?1.16:1.24)*z},hv:head(t,e,'m'),breathe:br,jaw:e};}
 return{k:'half',body:bodyOf(h),h:2.2,top:.05,hv:head(t,e,'b'),breathe:br};}
export class Actor{constructor(R){this.R=R;this.face=new Face();}
 draw(s,t,o={}){const R=this.R,f=this.face;f.mouth(o.sp?mouthAt(o.sp.tr,o.sp.t):(o.mouth||'n'),t);f.look(s.shutEyes?'closed':(o.eyes||'open'),t);R.shot({...s,face:f,alpha:o.alpha},t);}}
/* ---- the film ---- */
function jobsOf(d,L){const jobs=[];for(const l of L){const w=words(l.text);if(l.big>0&&l.big<w.length){l.a=w.slice(0,l.big).join(' ').replace(/[,;:]$/,'')+',';l.b=w.slice(l.big).join(' ');}else l.a=l.text;}
 if(d.start==='um')jobs.push(['um',"Um... er... hello."]);L.forEach((l,i)=>{jobs.push([i+'a',l.a]);if(l.b)jobs.push([i+'b',l.b]);});return jobs;}
/* she learns the words early, while they still write */
export function learn(d,voice){if(!voice.ready)return;const sp=SPEED[d.speed]||1;for(const [,x] of jobsOf(d,lines(d)))voice.say(x,sp);}
export async function makeFilm(d,voice,onp){const L=lines(d),sp=SPEED[d.speed]||1,jobs=[];
 jobs.push(...jobsOf(d,L));
 const tr={};let n=0;for(const [k,x] of jobs){tr[k]=await voice.say(x,sp);onp&&onp(++n/jobs.length);}
 const conn=score(d),S=[],say=[],snd=[],caps=[];let t=0;const seg=(dur,fn,o={})=>{S.push({a:t,b:t+dur,fn,...o});t+=dur;};
 const set=h=>['open','heart','paper'].includes(h);
 /* 1 behind the curtain */
 snd.push(['murmur',0,.55]);snd.push(['heart',.3,.8],['heart',1.2,.8],['heart',2.1,.7]);
 seg(2.9,(u,q)=>({k:'still',key:'s27',dyed:1,cam:{x:mix(.40,.44,u),y:.45,z:mix(1.12,1.28,u)},air:.25}),{fade:.8});caps.push([.5,2.7,'Behind the curtain','cue']);
 /* 2 she walks in */
 const pw=[t,t+3.4],px=q=>mix(.70,.5,ease((q-pw[0])/(pw[1]-pw[0]))),b0=bodyOf(d.hands),bob=q=>-Math.abs(Math.sin(q*6.6))*.0035;
 seg(1.3,(u,q)=>({k:'wide',body:b0,low:lowOf(d.feet),px:px(q),bob:bob(q),sway:Math.sin(q*6.6)*.004,cam:{x:mix(.56,.55,u),y:.5,z:1.25}}),{cut:1});
 seg(1.0,(u,q)=>feetShot('walk',q),{cut:1,eyesFree:1});
 seg(1.1,(u,q)=>({k:'wide',body:b0,low:lowOf(d.feet),px:px(q),bob:bob(q)*(1-u),cam:{x:.52,y:.48,z:mix(1.55,1.75,u)}}),{cut:1});
 seg(1.5,(u)=>({k:'still',key:'g20',cam:{x:mix(.45,.52,u),y:.5,z:mix(1.15,1.22,u)},air:.3}),{cut:1});
 /* 3 before the first word */
 const mus=t;
 if(d.start==='wait'){caps.push([t+.2,t+2.5,'She breathes. She waits.','cue']);seg(2.7,(u,q)=>({k:'medium',key:'m43',cam:{x:.632,y:.36,z:mix(1.35,1.6,u)},shutEyes:u<.62,breathe:Math.sin(u*3.1)*3,hv:head(q,0,'m')}),{cut:1});}
 else if(d.start==='um'){const x=tr.um;say.push([t+.3,x,'um']);caps.push([t+.3,t+x.dur+.4,'Um... er... hello.']);seg(x.dur+.8,(u,q)=>({k:'close',key:'h8',z:1.05,hv:head(q,.2,'h')}),{cut:1,eyes:'down'});}
 else seg(.5,(u,q)=>({k:'half',body:b0,h:2.1,top:.05,hv:head(q,0,'b')}),{cut:1});
 /* 4 the speech */
 const looks=['mid','left','right'];let kk=0;
 const cam=(l,i,part,q0)=>{const h=l.hand||d.hands,lk=l.look||looks[(i+part)%3],n=kk++;const M=(u,q,sp)=>{const e=sp?sp.e:0;if(set(h)){const key=h==='heart'?'m43':h==='paper'?'m42':(Math.floor((q-q0)/1.7)%2?'m44':'m41');return{k:'medium',key,cam:{x:mix(.60,.632,u),y:.42,z:mix(1.10,1.24,u)},hv:head(q,e,'m'),breathe:Math.sin(q*1.5),jaw:e};}return{k:'half',body:bodyOf(h),h:h==='clasp'?mix(1.62,1.72,u):mix(1.95,2.12,u),top:.05,hv:head(q,e,'b'),breathe:Math.sin(q*1.5)};};
  const C=(u,q,sp)=>({k:'close',key:d.eyes==='paper'?'h9':'h8',z:mix(1,1.09,u),cx:lk==='left'?.54:lk==='right'?.46:.5,par:u*.4,hv:head(q,sp?sp.e:0,'h'),jaw:sp?sp.e:0});
  const W=(u,q,sp)=>({k:'wide',body:bodyOf(h),low:lowOf(d.feet),px:mix(.47,.53,u),sway:d.feet==='rock'?Math.sin(q*4.7)*.02:0,cam:{x:mix(.48,.52,u),y:.47,z:mix(1.75,2.0,u)},hv:head(q,sp?sp.e:0,'b'),breathe:Math.sin(q*1.5)});
  const G=(u,q,sp)=>({k:'wide',body:bodyOf(h),low:lowOf(d.feet),px:mix(i%2?.40:.60,i%2?.58:.42,ease(u)),bob:bob(q),sway:Math.sin(q*6.6)*.004,cam:{x:mix(i%2?.43:.57,i%2?.55:.45,ease(u)),y:.47,z:1.85},hv:head(q,sp?sp.e:0,'b')});
  if((l.move||d.feet)==='walk'&&part===1&&i>0)return[G,lk];return[[M,C,W,M,C][n%5],lk];};
 L.forEach((l,i)=>{const A=tr[i+'a'],B=l.b?tr[i+'b']:null,s0=t+.12;l.t=s0;say.push([s0,A,l.id]);const wA=words(l.a),wB=B?words(l.b):[];
  caps.push([s0,s0+A.dur+.1,B?l.a.replace(/,$/,''):l.text]);const nA=A.dur>4.4?2:1;for(let p=0;p<nA;p++){const [fn,lk]=cam(l,i,p,t);seg((A.dur+.22)/nA,fn,{cut:1,look:lk});}
  if(B){const hold=1.15;caps.push([t+.1,t+hold,'●  ●  ●','cue']);const t1=t;seg(hold,(u,q)=>({k:'close',key:d.eyes==='paper'?'h9':'h8',z:mix(1.04,1.12,u),hv:head(q,0,'h')}),{cut:1,look:'mid',big:1});say.push([t,B,l.id]);snd.push(['boom',t,.5]);caps.push([t,t+B.dur+.1,l.b,'big']);seg(B.dur+.3,(u,q,sp)=>({k:'close',key:d.eyes==='paper'?'h9':'h8',z:mix(1.12,1.24,u),hv:head(q,sp?sp.e:0,'h'),jaw:sp?sp.e:0}),{look:'mid',big:1});}
  const gap=i===0?1.25:i===L.length-1?.5:.42;if(i===0)seg(gap,(u)=>({k:'still',key:conn>45?'g20':'g20',cam:{x:mix(.24,.30,u),y:.62,z:mix(1.9,2.05,u)},air:.25}),{cut:1});else if(d.feet==='rock'&&i===2)seg(1.1,(u,q)=>feetShot('rock',q),{cut:1});else seg(gap,(u,q)=>({k:'medium',key:set(l.hand||d.hands)?((l.hand||d.hands)==='heart'?'m43':(l.hand||d.hands)==='paper'?'m42':'m41'):'m41',cam:{x:.632,y:.42,z:1.24},hv:head(q,0,'m')}),{cut:1,look:'mid',hide:!set(l.hand||d.hands)});});
 /* 5 the end */
 const spEnd=t;seg(1.7,(u,q)=>({k:'medium',key:'m45',cam:{x:.62,y:.40,z:mix(1.12,1.24,u)},hv:head(q,0,'m')}),{soft:.5});
 const big=conn>=58;snd.push([big?'ovation':'polite',t-.5,big?1:.8]);
 if(big){seg(2.4,(u)=>[{k:'still',key:'g20',cam:{x:.5,y:.5,z:1.05}},{k:'still',key:'g21',alpha:ease(u*2.2),cam:{x:.5,y:.5,z:1.05}}],{cut:1});seg(2.6,(u)=>({k:'still',key:'g46',dyed:1,cam:{x:mix(.60,.54,u),y:.5,z:mix(1.25,1.08,u)},air:.5}),{cut:1,conf:1});}
 else seg(3.2,(u)=>({k:'still',key:'g20',cam:{x:mix(.45,.55,u),y:.5,z:1.15}}),{cut:1});
 const cr=t;seg(4.4,(u,q)=>({k:'still',key:'g28',dyed:1,cam:{x:.62,y:.55,z:mix(1.12,1.0,ease(u))},air:.8}),{soft:.6,conf:big?1:0});
 return{S,say,snd,caps,total:t,music:mus,credits:cr,spEnd,conn,L,d,big};}
export class Player{ /* draws a film at time q and plays its sound */
 constructor(R,snds,ac,out){this.R=R;this.A=new Actor(R);this.sn=snds;this.ac=ac;this.out=out;this.bits=[];}
 sound(F,vol=1){const ac=this.ac,t0=ac.currentTime+.12;this.t0=t0;this.F=F;this.nodes=[];const g=ac.createGain();g.gain.value=vol;g.connect(this.out);this.g=g;
  const pl=(b,at,v,loop)=>{if(!b)return;const s=ac.createBufferSource(),k=ac.createGain();s.buffer=b;s.loop=!!loop;k.gain.value=v;s.connect(k).connect(g);s.start(t0+Math.max(0,at));this.nodes.push(s);return[s,k];};
  for(const [n,at,v] of F.snd)pl(this.sn[n],at,v);const m=pl(this.sn.underscore,F.music,0,true);if(m){const k=m[1].gain;k.setValueAtTime(0,t0+F.music);k.linearRampToValueAtTime(.30,t0+F.music+2.5);for(const [at,tr] of F.say){k.setTargetAtTime(.15,t0+at-.1,.25);k.setTargetAtTime(.32,t0+at+tr.dur,.5);}k.setTargetAtTime(.5,t0+F.spEnd,.6);k.setTargetAtTime(0,t0+F.total-2,.7);m[0].stop(t0+F.total+1);}
  this.sys=[];for(const [at,tr] of F.say){if(tr.buf)pl(tr.buf,at,1.15);else this.sys.push([at,tr]);}}
 stop(){try{this.nodes&&this.nodes.forEach(n=>{try{n.stop()}catch(e){}});this.g&&this.g.disconnect();window.speechSynthesis&&speechSynthesis.cancel();}catch(e){}}
 now(){return this.ac.currentTime-this.t0;}
 frame(F,q){const R=this.R,S=F.S;let i=S.findIndex(s=>q<s.b);if(i<0)i=S.length-1;const s=S[i],u=clamp((q-s.a)/(s.b-s.a));let sp=null;for(const [at,tr,id] of F.say)if(q>=at&&q<at+tr.dur)sp={tr,t:q-at,e:tr.env[Math.min(tr.env.length-1,Math.floor((q-at)*60))]||0,id};
  if(this.sys&&this.sys.length&&q>=this.sys[0][0]&&window.speechSynthesis&&!this.mute){const [,tr]=this.sys.shift();const m=new SpeechSynthesisUtterance(tr.sys);m.lang='en-GB';const v=speechSynthesis.getVoices().filter(v=>/^en/i.test(v.lang));m.voice=v.find(x=>/(female|samantha|serena|kate|martha|sonia|libby|google uk english female)/i.test(x.name))||v.find(x=>/en.GB/i.test(x.lang))||v[0]||null;m.rate=tr.speed;speechSynthesis.speak(m);}
  R.begin();const put=(sg,uu,qq,al)=>{let o=sg.fn(uu,qq,sp);if(sg.hide)o={...o,k:'half',body:bodyOf(F.d.hands),h:F.d.hands==='clasp'?1.7:2.1,top:.05};for(const x of Array.isArray(o)?o:[o])this.A.draw(x,q,{sp,eyes:sg.eyes||gaze(F.d,q,sg.look),alpha:(x.alpha===undefined?1:x.alpha)*al,mouth:x.key==='m45'?'n':'n'});};
  const soft=s.soft||(!s.cut&&i>0?.18:0);if(soft&&q-s.a<soft&&i>0){const p=S[i-1];put(p,1,p.b,1);put(s,u,q,ease((q-s.a)/soft));}else put(s,u,q,1);
  if(s.fade&&q<s.fade)R.blob(R.a/2,.5,R.a*4,4,[0,0,0,1-ease(q/s.fade)],.02);return{s,u,sp,cap:F.caps.filter(c=>q>=c[0]&&q<c[1]).pop(),conf:s.conf};}
}
