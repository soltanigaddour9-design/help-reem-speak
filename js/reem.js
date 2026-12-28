/* REEM: the moving picture engine. One WebGL canvas, aligned photos, live mouth, eyes, colours and light. */
export const STYLE={
 scarf:[{n:'Rose',s:'#c97283'},{n:'Ocean',s:'#2f62c4',c:[.17,.38,.80]},{n:'Leaf',s:'#6aa52c',c:[.40,.64,.17]},{n:'Lilac',s:'#9a7fd1',c:[.60,.48,.84]},{n:'Cream',s:'#eadfcd',c:[.95,.89,.80]},{n:'Night',s:'#23263a',c:[.15,.16,.24]}],
 gown:[{n:'Navy',s:'#1d2350'},{n:'Plum',s:'#5b1846',c:[.42,.10,.33]},{n:'Emerald',s:'#0d4d40',c:[.05,.34,.27]},{n:'Black',s:'#17171c',c:[.12,.12,.14]}],
 light:[{n:'Midnight blue',s:'#2a55d8',amb:[.40,.45,.74],key:[.76,.73,.84],rim:[.30,.45,1.0],beam:[.16,.32,.95],tint:[.90,.96,1.12]},
        {n:'EP pink',s:'#e6127f',amb:[.42,.34,.62],key:[.82,.64,.72],rim:[1.0,.14,.56],beam:[.95,.12,.52],tint:[1.08,.95,1.03]},
        {n:'Gold',s:'#f0b04a',amb:[.42,.38,.50],key:[.92,.76,.54],rim:[1.0,.66,.25],beam:[.95,.62,.25],tint:[1.12,1.0,.88]},
        {n:'Green',s:'#7fc31c',amb:[.38,.44,.52],key:[.78,.80,.68],rim:[.52,.95,.20],beam:[.38,.80,.16],tint:[.95,1.07,.93]}]};
const VS=`attribute vec2 q;uniform vec4 r;uniform float asp;varying vec2 u;void main(){u=q;vec2 p=r.xy+q*r.zw;gl_Position=vec4(p.x/asp*2.-1.,1.-p.y*2.,0.,1.);}`;
const HP=`#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 u;`;
const FS=HP+`uniform sampler2D T,K,PM,PMK,PE,PEK,T2,K2;uniform vec4 bm,be,head;uniform vec2 gm,ge;uniform vec3 fm,fe,hv,sc,gc,amb,key,rim,tint;uniform float hasK,hasM,hasE,split,ss,gs,studio,ta,sway,breathe,alpha,fade,flick,jaw,bodyw,ro;
vec2 cell(vec2 p,float i,vec2 g){float c=mod(i,g.x),r=floor(i/g.x+.001);vec2 e=vec2(.004);return (vec2(c,r)+clamp(p,e,1.-e))/g;}
float edge(vec2 p,float f){vec2 a=smoothstep(vec2(0.),vec2(f),p)*smoothstep(vec2(0.),vec2(f),1.-p);return a.x*a.y;}
vec3 rec(vec3 c,vec3 t,float m,float k){float l=dot(c,vec3(.3,.59,.11));vec3 o=t*pow(max(l/k,.001),1.12);o=mix(o,vec3(l),.06);return mix(c,o,m);}
void main(){vec2 p=u;
 float w=exp(-pow(length((p-head.xy)/head.zw),4.));vec2 d=(p-vec2(head.x,head.y+head.w*.9))*vec2(ta,1.);
 p-=w*hv.xy;p+=w*vec2(-d.y/ta,d.x)*hv.z;
 p.x+=sway*(1.-p.y);
 float bw=mix(1.,exp(-pow(length((p-vec2(head.x,.8))/vec2(.3,.5)),4.)),bodyw);p.y+=breathe*.0045*bw*(1.-p.y)*smoothstep(0.,.35,p.y+.2);
 if(jaw>.001){vec2 j=(p-vec2(head.x,head.y+head.w*.52))/(head.zw*vec2(.42,.34));float jw=exp(-dot(j,j));p.y-=jaw*jw*.012*sign(j.y)*min(1.,abs(j.y)*3.);}
 vec3 c=texture2D(T,p).rgb;vec3 m=hasK>.5?texture2D(K,p).rgb:vec3(0.,0.,1.);
 if(split>0.){float k=smoothstep(split-.015,split+.015,p.y);c=mix(c,texture2D(T2,p).rgb,k);m=mix(m,texture2D(K2,p).rgb,k);}
 if(hasE>.5){vec2 q=(p-be.xy)/be.zw;if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){float e=edge(q,.13);vec3 a=mix(texture2D(PE,cell(q,fe.x,ge)).rgb,texture2D(PE,cell(q,fe.y,ge)).rgb,fe.z);float s=mix(texture2D(PEK,cell(q,fe.x,ge)).r,texture2D(PEK,cell(q,fe.y,ge)).r,fe.z);c=mix(c,a,e);m.r=mix(m.r,s,e);}}
 if(hasM>.5){vec2 q=(p-bm.xy)/bm.zw;if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){float e=edge(q,.13);vec3 a=mix(texture2D(PM,cell(q,fm.x,gm)).rgb,texture2D(PM,cell(q,fm.y,gm)).rgb,fm.z);float s=mix(texture2D(PMK,cell(q,fm.x,gm)).r,texture2D(PMK,cell(q,fm.y,gm)).r,fm.z);c=mix(c,a,e);m.r=mix(m.r,s,e);}}
 if(ss>.5)c=rec(c,sc,m.r,studio>.5?.52:.44);
 if(gs>.5)c=rec(c,gc,m.g*(1.-m.r),studio>.5?.125:.115);
 float al=m.b;
 if(studio>.5){float o=ro;float rr=clamp(al-texture2D(K,p+vec2(o/ta*.7,-o*.25)).b,0.,1.),rl=clamp(al-texture2D(K,p-vec2(o/ta*.7,o*.25)).b,0.,1.);
  float side=.62+.38*smoothstep(1.,.1,u.x);c=c*(amb*.62+key*side*mix(1.02,.62,p.y))*1.22;c+=rim*(pow(rr,1.5)*.55+pow(rl,1.5)*.2)*(.3+.7*(1.-p.y));}
 else {al=1.;c*=tint;}
 c*=flick;float a=al*alpha;if(fade>0.)a*=smoothstep(0.,fade,u.x)*smoothstep(0.,fade,1.-u.x);
 gl_FragColor=vec4(c*a,a);}`;
const FB=HP+`uniform vec4 col;uniform float soft;void main(){float d=length(u*2.-1.);float a=pow(max(0.,1.-d),soft);gl_FragColor=vec4(col.rgb*a,col.a*a);}`;
const FC=HP+`uniform float asp,t,alpha,par;uniform vec3 beam;uniform float mode,nl;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float n(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h(vec2(i,1.)),h(vec2(i+1.,1.)),f);}
void main(){vec2 p=vec2(u.x*asp,u.y);
 if(mode<.5){float s=n(p.x*2.3+3.+par)*.6+n(p.x*7.+par*2.)*.4;vec3 c=vec3(.018,.026,.115)+vec3(.02,.055,.21)*pow(s,2.)*(1.15-u.y)+beam*.05*(1.-u.y);
  float x=(u.x-.5)*asp+par*.12;float y=.60-x*.20-.05*sin(x*1.7+.4+sin(t*.12)*.3);float d=abs(u.y-y);float g=exp(-d*230.)*1.2+exp(-d*34.)*.34;c+=(1.-nl)*vec3(.93,.08,.50)*g*(.86+.14*sin(t*1.3+x*3.));
  float v=1.-.55*pow(length((u-.5)*vec2(1.1,1.2)),2.);gl_FragColor=vec4(c*v*alpha,alpha);}
 else {vec2 q=vec2((u.x-.5)*asp-par,u.y+.12);float a=atan(q.x,q.y);float cone=exp(-pow(a/.17,2.)*1.6)*smoothstep(1.25,.05,u.y)*.34;cone*=.88+.12*n(a*30.+t*.25);
  float c2=exp(-pow((a+.46+.04*sin(t*.3))/.06,2.))*.10+exp(-pow((a-.46+.04*sin(t*.27))/.06,2.))*.10;c2*=smoothstep(1.1,0.,u.y);
  float du=0.;for(int i=0;i<3;i++){float fi=float(i);vec2 g=p*(9.+fi*7.)+vec2(t*(.05+.03*fi),-t*(.10+.05*fi));vec2 ic=floor(g),f=fract(g)-.5;float r=h(ic+fi*17.);vec2 o=vec2(h(ic+3.1),h(ic+7.7))-.5;float dd=length(f-o*.7);du+=smoothstep(.055+.03*r,0.,dd)*step(.80,r)*(.5+.5*sin(t*1.5+r*40.))*(.5-.12*fi);}
  float vg=pow(length((u-.5)*vec2(1.05,1.15)),2.6)*1.15;float gr=(h(u*vec2(913.,517.)+fract(t))-.5)*.035;
  vec3 c=(beam*(cone+c2)+mix(beam,vec3(1.),.55)*du*(.28+cone*2.2))*alpha;gl_FragColor=vec4(c+gr*alpha,clamp(vg,0.,.85)*alpha);}}`;
const MF={n:0,s:1,a2:2,a3:3,e1:4,e2:5,o1:6,o2:7,h1:8,h2:9},EF={open:0,down:1,closed:2,left:3,right:4,up:5};
export const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,ease=x=>{x=clamp(x);return x*x*(3-2*x)};
/* face: smooth steps between mouth and eye pictures */
export class Face{constructor(){this.m=[0,0,1];this.e=[0,0,1];this.mt=0;this.et=0;this.last=0;this.nb=1.5;this.bl=-1;this.gz='open';}
 mouth(k,t){const i=MF[k]||0;if(this.m[1]!==i){this.m=[this.m[2]>.5?this.m[1]:this.m[0],i,0];this.mt=t;}this.m[2]=clamp((t-this.mt)/.07);}
 eyes(k,t){const i=EF[k]||0;if(this.e[1]!==i){this.e=[this.e[2]>.5?this.e[1]:this.e[0],i,0];this.et=t;}this.e[2]=clamp((t-this.et)/.075);}
 look(k,t,blink=true){if(blink&&k!=='closed'){if(t>this.nb||t<this.nb-9){this.bl=t;this.nb=t+2+Math.random()*3.2;}const b=t-this.bl;if(b>=0&&b<.05){this.eyes('down',t);return;}if(b>=.05&&b<.13){this.eyes('closed',t);return;}if(b>=.13&&b<.18){this.eyes('down',t);return;}}this.eyes(k,t);}}
const HEAD={h:[.5,.40,.30,.42],m:[.632,.215,.105,.27],b:[.498,.085,.17,.105]};
export class Reem{
 constructor(cv,base=''){this.cv=cv;this.base=base;const g=this.g=cv.getContext('webgl',{alpha:false,antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});if(!g)throw new Error('This browser cannot show the film. Please open it in Chrome or Safari.');
  this.tx={};this.meta=null;this.P={s:this.prog(FS),b:this.prog(FB),c:this.prog(FC)};const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,new Float32Array([0,0,1,0,0,1,1,1]),g.STATIC_DRAW);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);this.style={scarf:0,gown:0,light:0};this.blank=this.mk(new Uint8Array([0,0,255,255]));}
 prog(fs){const g=this.g,p=g.createProgram();for(const [t,s] of [[g.VERTEX_SHADER,VS],[g.FRAGMENT_SHADER,fs]]){const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);if(!g.getShaderParameter(h,g.COMPILE_STATUS))throw new Error(g.getShaderInfoLog(h));g.attachShader(p,h);}g.bindAttribLocation(p,0,'q');g.linkProgram(p);const u={};for(let i=0,n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i<n;i++){const a=g.getActiveUniform(p,i);u[a.name]=g.getUniformLocation(p,a.name);}return{p,u};}
 mk(src){const g=this.g,t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);if(src instanceof Uint8Array)g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,src);else g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,src);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);return t;}
 img(u){return new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error('picture '+u));i.src=u;});}
 async load(keys,cb){if(!this.meta)this.meta=await (await fetch(this.base+'img/meta.json')).json();let n=0;const todo=[...new Set(keys)].filter(k=>!this.tx[k]);
  await Promise.all(todo.map(async k=>{const m=this.meta[k],at=k.startsWith('p');const [a,b]=await Promise.all([this.img(this.base+`img/${k}.webp`),(at||m.mask)?this.img(this.base+`img/${k}_m.webp`):null]);if(this.tx[k])return;this.tx[k]={t:this.mk(a),k:b?this.mk(b):null,ta:at?1:m.w/m.h,m,at};n++;cb&&cb(n/todo.length);}));}
 has(...k){return k.every(x=>this.tx[x]);}
 get a(){return this.cv.width/this.cv.height;}
 begin(){const g=this.g;g.viewport(0,0,this.cv.width,this.cv.height);g.clearColor(.012,.016,.06,1);g.clear(g.COLOR_BUFFER_BIT);}
 use(P,r){const g=this.g;g.useProgram(P.p);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);g.uniform4f(P.u.r,r[0],r[1],r[2],r[3]);g.uniform1f(P.u.asp,this.a);}
 L(){return STYLE.light[this.style.light]||STYLE.light[0];}
 spr(key,r,o={}){const g=this.g,x=this.tx[key];if(!x)return;const P=this.P.s,U=P.u;this.use(P,r);const L=this.L(),st=this.style;
  const bind=(n,u,t)=>{g.activeTexture(g.TEXTURE0+n);g.bindTexture(g.TEXTURE_2D,t||this.blank);g.uniform1i(U[u],n);};
  const kd=key[0],set=kd==='h'?'h':kd==='m'?'m':'b',pm=o.face&&this.tx['pm_'+set],pe=o.face&&this.tx['pe_'+set],f=o.face,x2=o.low&&this.tx[o.low];
  bind(0,'T',x.t);bind(1,'K',x.k);bind(2,'PM',pm&&pm.t);bind(3,'PMK',pm&&pm.k);bind(4,'PE',pe&&pe.t);bind(5,'PEK',pe&&pe.k);bind(6,'T2',x2&&x2.t);bind(7,'K2',x2&&x2.k);
  g.uniform1f(U.hasK,x.k?1:0);g.uniform1f(U.hasM,pm&&!o.noMouth?1:0);g.uniform1f(U.hasE,pe&&!o.noEyes?1:0);g.uniform1f(U.split,x2?(o.split||.86):0);
  if(pm){g.uniform4fv(U.bm,pm.m.box);g.uniform2f(U.gm,pm.m.cols,pm.m.rows);g.uniform3fv(U.fm,f.m);}if(pe){g.uniform4fv(U.be,pe.m.box);g.uniform2f(U.ge,pe.m.cols,pe.m.rows);g.uniform3fv(U.fe,f.e);}
  const S=STYLE.scarf[st.scarf]||{},G=STYLE.gown[st.gown]||{};g.uniform1f(U.ss,S.c&&!o.raw?1:0);g.uniform3fv(U.sc,S.c||[1,1,1]);g.uniform1f(U.gs,G.c&&!o.raw?1:0);g.uniform3fv(U.gc,G.c||[1,1,1]);
  const stu=kd==='h'||kd==='b';g.uniform1f(U.studio,stu?1:0);g.uniform3fv(U.amb,L.amb);g.uniform3fv(U.key,L.key);g.uniform3fv(U.rim,L.rim);g.uniform3fv(U.tint,o.tint||(o.raw?[1,1,1]:L.tint));
  g.uniform1f(U.ta,x.ta);g.uniform4fv(U.head,HEAD[set]);const hv=o.hv||[0,0,0];g.uniform3f(U.hv,hv[0],hv[1],hv[2]);g.uniform1f(U.sway,o.sway||0);g.uniform1f(U.breathe,o.breathe||0);g.uniform1f(U.bodyw,kd==='m'?1:0);g.uniform1f(U.jaw,o.jaw||0);g.uniform1f(U.ro,kd==='h'?.012:Math.min(.013,.010/Math.max(.5,r[3])));
  g.uniform1f(U.alpha,(o.alpha===undefined?1:o.alpha)*(this.ga===undefined?1:this.ga));g.uniform1f(U.fade,o.fade||0);g.uniform1f(U.flick,o.flick||1);g.drawArrays(g.TRIANGLE_STRIP,0,4);}
 blob(cx,cy,rx,ry,col,soft=1.6){const g=this.g,P=this.P.b;this.use(P,[cx-rx,cy-ry,rx*2,ry*2]);const ga=this.ga===undefined?1:this.ga;g.uniform4f(P.u.col,col[0]*ga,col[1]*ga,col[2]*ga,(col[3]||0)*ga);g.uniform1f(P.u.soft,soft);g.drawArrays(g.TRIANGLE_STRIP,0,4);}
 full(mode,t,par=0,alpha=1){const g=this.g,P=this.P.c;this.use(P,[0,0,this.a,1]);g.uniform1f(P.u.t,t%900);g.uniform1f(P.u.mode,mode);g.uniform1f(P.u.par,par);g.uniform1f(P.u.nl,this.noline?1:0);g.uniform1f(P.u.alpha,alpha*(this.ga===undefined?1:this.ga));g.uniform3fv(P.u.beam,this.L().beam);g.drawArrays(g.TRIANGLE_STRIP,0,4);}
 cover(key,cam){const a=this.a,ia=this.tx[key].ta;let h=cam.z||1,w=h*ia;if(w<a*(cam.z||1)){w=a*(cam.z||1);h=w/ia;}let x=a/2-cam.x*w,y=.5-cam.y*h;x=Math.min(0,Math.max(a-w,x));y=Math.min(0,Math.max(1-h,y));return[x,y,w,h];}
 /* a shot = one camera */
 shot(s,t){const o=s.o||{};this.ga=s.alpha===undefined?1:s.alpha;const f=s.face,k=s.k;
  if(k==='still'){if(!this.has(s.key))return;this.spr(s.key,this.cover(s.key,s.cam),{raw:!s.dyed,tint:s.tint,flick:s.flick});if(s.air)this.full(1,t,0,s.air);}
  else if(k==='wide'){if(!this.has('g19',s.body))return;const r=this.cover('g19',s.cam),X=u=>r[0]+u*r[2],Y=v=>r[1]+v*r[3],hb=.415*r[3],w=hb*this.tx[s.body].ta,cx=X(s.px),fy=Y(.668);this.spr('g19',r,{raw:true,tint:this.L().tint});
   const b=this.L().beam;this.blob(cx,fy-.004*r[3],w*1.25,hb*.085,[b[0]*.75,b[1]*.75,b[2]*.75,0],1.1);this.blob(cx+w*.05,fy-.002*r[3],w*.62,hb*.035,[0,0,0,.85],1.2);
   this.spr(s.body,[cx-w/2,fy-hb+(s.bob||0)*r[3],w,hb],{face:f,noMouth:s.body==='b2',noEyes:s.body==='b2',low:s.low,hv:s.hv,sway:s.sway,breathe:s.breathe});this.full(1,t,(cx-this.a/2)*.9,1);}
  else if(k==='half'){this.full(0,t,s.par||0);const x=this.tx[s.body];if(!x)return;const h=s.h||2.35,w=h*x.ta,cx=this.a*(s.cx||.5);this.spr(s.body,[cx-w/2,(s.top===undefined?.07:s.top),w,h],{face:f,noMouth:s.body==='b2',noEyes:s.body==='b2',low:s.low,hv:s.hv,sway:s.sway,breathe:s.breathe});this.full(1,t,(cx-this.a/2)*.6,.8);}
  else if(k==='medium'){if(!this.has(s.key))return;const own=s.key==='m42'||s.key==='m45';this.spr(s.key,this.cover(s.key,s.cam),{face:own?null:f,hv:s.hv,breathe:s.breathe,jaw:own?s.jaw:0});this.full(1,t,.1,.55);}
  else if(k==='close'){this.full(0,t,s.par||0);const x=this.tx[s.key];if(!x)return;const a=this.a,h=Math.max(1.06,a*.78)*(s.z||1),w=h;const top=a>1.1?-.10*h:-.02;this.spr(s.key,[a*(s.cx||.5)-w/2,top,w,h],{face:s.key==='h8'?f:null,hv:s.hv,breathe:s.breathe,jaw:s.key==='h8'?0:s.jaw,fade:a>w*.98?.13:0});this.full(1,t,0,.6);}
  else if(k==='feet'){if(!this.has(s.key))return;this.spr(s.key,this.cover(s.key,s.cam),{});this.full(1,t,0,.35);}
  this.ga=1;}
}
export const ALL={story:['s22','s23','s24','s25','s26','s27'],title:['g28'],heads:['h8','pm_h','pe_h','h9','h11','h12'],med:['m41','m42','m43','m44','m45','pm_m','pe_m'],body:['b1','b2','b3','b4','b5','b6','b7','pm_b','pe_b'],feet:['f37','f38','f39','f40'],room:['g19','g20','g21','g46'],eyes:['e33','e34','e35','e36'],desk:['s29','s30','s31','s32']};
