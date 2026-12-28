/* puts captions, credits and light confetti over the film (also in the saved video) */
import {clamp,ease,mix} from './reem.js';
const CF=['#e6127f','#ffffff','#7fc31c','#5b86ff','#ffc861'],conf=[...Array(90)].map((_,i)=>({x:Math.random(),y:Math.random(),s:.5+Math.random(),c:CF[i%5],r:Math.random()*6,v:.10+Math.random()*.16}));
function wrap(c,t,w){const o=[];let l='';for(const x of t.split(' ')){const n=l?l+' '+x:x;if(c.measureText(n).width>w&&l){o.push(l);l=x;}else l=n;}if(l)o.push(l);return o;}
export function compose(c,W,H,gl,info,F,q,o={}){c.drawImage(gl,0,0,W,H);const u=Math.min(W,H*1.6)/1280,bar=o.bars===false?0:H*.058;c.fillStyle='#04061a';if(bar){c.fillRect(0,0,W,bar);c.fillRect(0,H-bar,W,bar);}
 const cred=q>F.credits;if(!cred){const g=c.createLinearGradient(0,H*.70,0,H-bar);g.addColorStop(0,'rgba(5,7,30,0)');g.addColorStop(1,'rgba(5,7,30,.82)');c.fillStyle=g;c.fillRect(0,H*.70,W,H*.30-bar);}
 if(info.conf){c.save();const k=clamp((q-(F.credits-2.6))/1.2);for(const p of conf){const y=((p.y+q*p.v)%1.1)*H-.05*H,x=(p.x+Math.sin(q*1.2+p.r)*.02)*W;c.save();c.globalAlpha=.85*k;c.translate(x,y);c.rotate(q*2.2*p.s+p.r);c.fillStyle=p.c;c.beginPath();c.ellipse(0,0,7*u*p.s,3.4*u*p.s*Math.abs(Math.cos(q*3+p.r))+.6,0,0,7);c.fill();c.restore();}c.restore();}
 /* attention line */
 const n=clamp(q/F.spEnd);if(!cred&&q>F.music&&o.line!==false){const y=x=>H-bar*.5-(F.conn/100)*H*.055*Math.pow(x,1.4)*(1+.12*Math.sin(x*21+q*2));c.save();c.lineWidth=3.2*u;c.lineCap='round';c.strokeStyle='#ff2a93';c.shadowColor='#ff2a93';c.shadowBlur=14*u;c.beginPath();for(let i=0;i<=60*n;i++){const x=i/60;i?c.lineTo(x*W,y(x)):c.moveTo(0,y(0));}c.stroke();c.fillStyle='#fff';c.beginPath();c.arc(n*W,y(n),5*u,0,7);c.fill();c.restore();}
 const cap=info.cap;if(cap&&!cred){const [a,b,t,k]=cap,f=clamp((q-a)/.25)*clamp((b-q)/.15);c.save();c.globalAlpha=f;c.textAlign='center';c.shadowColor='rgba(0,0,10,.85)';c.shadowBlur=16*u;
  if(k==='cue'){c.font=`500 ${26*u}px Roboto,Arial`;c.fillStyle='#ffb3d8';c.fillText(t,W/2,H-bar-34*u);}
  else{const fs=(k==='big'?52:36)*u;c.font=`${k==='big'?900:700} ${fs}px Roboto,Arial`;const L=wrap(c,t,W*.86),lh=fs*1.2,y0=H-bar-30*u-(L.length-1)*lh;const ws=t.split(' ').length,done=Math.floor(clamp((q-a)/Math.max(.3,b-a-.1))*ws+.6);let wi=0;L.forEach((l,i)=>{let x=W/2-c.measureText(l).width/2;c.textAlign='left';for(const w of l.split(' ')){c.fillStyle=wi++<done?'#fff':'rgba(255,255,255,.55)';if(k==='big'&&wi<=done)c.fillStyle='#ff5fae';c.fillText(w,x,y0+i*lh);x+=c.measureText(w+' ').width;}});}
  c.restore();}
 if(cred){const v=q-F.credits,al=x=>ease((v-x)/.7),f=clamp((F.total-q)/.6);c.save();c.globalAlpha=ease(v/.6)*.42*f;c.fillStyle='#070a26';c.fillRect(0,0,W,H);c.textAlign='left';const x=W*.075;c.shadowColor='rgba(0,0,20,.7)';c.shadowBlur=18*u;
  c.globalAlpha=al(.2)*f;c.font=`900 ${112*u}px Roboto,Arial`;c.fillStyle='#fff';c.fillText(F.big?'Reem spoke.':'Reem tried.',x-(1-al(.2))*30*u,H*.42);const w=c.measureText(F.big?'Reem spoke':'Reem tried').width;c.fillStyle='#e6127f';c.fillText('.',x+w-(1-al(.2))*30*u,H*.42);
  c.globalAlpha=al(.55)*f;c.fillStyle='#e6127f';c.beginPath();c.roundRect?c.roundRect(x,H*.475,96*u*al(.55),9*u,5*u):c.rect(x,H*.475,96*u*al(.55),9*u);c.fill();
  c.globalAlpha=al(.8)*f;c.font=`500 ${30*u}px Roboto,Arial`;c.fillStyle='#ffb3d8';c.fillText('Directed by',x,H*.575);c.font=`700 ${50*u}px Roboto,Arial`;c.fillStyle='#fff';wrap(c,F.d.name||'You',W*.6).slice(0,2).forEach((l,i)=>c.fillText(l,x,H*.655+i*58*u));
  c.globalAlpha=al(1.4)*f*.85;c.font=`500 ${24*u}px Roboto,Arial`;c.fillText('An English Path story',x,H*.86);c.restore();}
}
