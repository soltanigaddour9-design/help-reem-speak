/* Lips from the real sounds. Every sound has a shape; neighbours pull on each other, as in a real mouth.
   ev = [[sound, start, end], ...] in seconds, read from the voice itself. */
const V={a:[.70,.12],'ɑ':[.76,0],'æ':[.78,.25],'ʌ':[.60,.05],'ɐ':[.50,0],'ɒ':[.56,-.42],'ɔ':[.48,-.66],o:[.42,-.66],'ʊ':[.22,-.72],u:[.16,-.95],e:[.42,.42],'ɛ':[.48,.36],i:[.22,.92],'ɪ':[.27,.55],'ə':[.30,0],'ɜ':[.36,-.12]};
const C={w:[.07,-1,3],'ʃ':[.14,-.58,2],'ʒ':[.14,-.58,2],'ɹ':[.17,-.42,1.4],r:[.17,-.42,1.4],j:[.16,.65,1],t:[.13,.2,.7],d:[.14,.2,.7],n:[.15,.2,.7],l:[.22,.15,.7],s:[.09,.38,1],z:[.10,.36,1],'θ':[.17,.1,.9],'ð':[.17,.1,.9],k:[.20,.05,.5],g:[.20,.05,.5],'ɡ':[.20,.05,.5],'ŋ':[.20,.05,.5],h:[.28,.05,.3]};
const SHUT='mbp',FV='fv',REST=',.!?;:^$',HZ=120,TAU=.036,LEAD=.035;
export function lipTrack(ev,dur){
 const S=[];let st=1;for(const [c,a,b] of ev){
  if(c==='ː'){if(S.length)S[S.length-1].b=b;continue;}if('ˈˌ'.includes(c)){st=c==='ˈ'?1.16:1.05;S.pre=a;continue;}
  const q={a:S.pre!==undefined?S.pre:a,b};delete S.pre;
  if(c===' '){const l=S[S.length-1];if(l&&b-a<.09){l.b=(a+b)/2;continue;}Object.assign(q,{t:[.05,0],k:.6});}
  else if(REST.includes(c))Object.assign(q,{t:[0,0],k:1.6});
  else if(SHUT.includes(c))Object.assign(q,{t:[.04,0],k:1,m:1});else if(FV.includes(c))Object.assign(q,{t:[.08,.1],k:1,f:1});
  else if(V[c]){Object.assign(q,{t:[V[c][0]*st,V[c][1]],k:1});st=1;}else if(C[c])Object.assign(q,{t:C[c],k:C[c][2]});else continue;S.push(q);}
 const n=Math.ceil((dur+.25)*HZ),A=new Float32Array(n),W=new Float32Array(n),P=new Float32Array(n),F=new Float32Array(n),sm=x=>x*x*(3-2*x),cl=x=>x<0?0:x>1?1:x;
 for(let i=0;i<n;i++){const t=i/HZ+LEAD;let a=0,w=0,z=1e-6,p=0,f=0;for(const s of S){const d=t<s.a?s.a-t:t>s.b?t-s.b:0;if(d>.4)continue;const k=s.k*Math.exp(-d/TAU);a+=s.t[0]*k;w+=s.t[1]*k;z+=k;
   if(s.m||s.f){const c=(s.a+s.b)/2,h=Math.max(.028,(s.b-s.a)/2),v=sm(cl(1-(Math.abs(t-c)-h*.55)/.055));if(s.m)p=Math.max(p,v);else f=Math.max(f,v);}}
  A[i]=a/z;W[i]=w/z;P[i]=p;F[i]=f;}
 for(const X of [A,W]){for(let r=0;r<1;r++){let y=X[0];for(let i=0;i<n;i++){y+=(X[i]-y)*.36;X[i]=y;}y=X[n-1];for(let i=n-1;i>=0;i--){y+=(X[i]-y)*.36;X[i]=y;}}}
 return{dur,at(t){const x=Math.max(0,Math.min(n-1.001,t*HZ)),i=x|0,k=x-i,g=B=>B[i]*(1-k)+B[Math.min(n-1,i+1)]*k;const p=g(P),f=g(F);let end=t<0?0:cl((dur+.12-t)/.14);return{a:Math.min(.86,g(A)*1.2*(1-p)*(1-.75*f))*end,w:Math.max(-1,Math.min(1,g(W)*1.5))*(1-p)*end,p:p*end,f:f*end};}};}
/* the mouth pictures: a fine grid (how open x how round or wide), mixed exactly */
export class Mouth{constructor(img,meta){this.i=img;this.m=meta;const c=this.c=document.createElement('canvas');c.width=meta.w;c.height=meta.h;this.x=c.getContext('2d');}
 cell(k,al){if(al<.004)return;const m=this.m;this.x.globalAlpha=al;this.x.drawImage(this.i,(k%m.cols)*m.w,Math.floor(k/m.cols)*m.h,m.w,m.h,0,0,m.w,m.h);}
 /* s = {a,w,p,f}, M = where the face is on the screen (from the 512 face space) */
 draw(ctx,s,M,k=1){const m=this.m,x=this.x,G=m.a;if(s.a<.004&&s.p<.01&&s.f<.01)return;x.globalCompositeOperation='source-over';x.globalAlpha=1;x.clearRect(0,0,m.w,m.h);x.globalCompositeOperation='lighter';
  let i=0;while(i<G.length-2&&s.a>G[i+1])i++;const fa=Math.max(0,Math.min(1,(s.a-G[i])/(G[i+1]-G[i]))),wj=Math.max(0,Math.min(m.rows-1.001,(s.w+1)/2*(m.rows-1))),j=wj|0,fw=wj-j,f=s.f*.92,p=s.p*.9*(1-f),r=1-f-p,n=m.gridCols;
  for(const [di,dj,v] of [[0,0,(1-fa)*(1-fw)],[1,0,fa*(1-fw)],[0,1,(1-fa)*fw],[1,1,fa*fw]])this.cell((j+dj)*n+i+di,v*r);this.cell(m.press,p);this.cell(m.fv,f);
  ctx.save();ctx.setTransform(M[0][0]*k,M[1][0]*k,M[0][1]*k,M[1][1]*k,M[0][2]*k,M[1][2]*k);ctx.imageSmoothingQuality='high';ctx.drawImage(this.c,m.x,m.y);ctx.restore();}}
