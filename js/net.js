/* Live link between the phones and the teacher's screen. Free public relays (MQTT over WebSocket), several at once,
   and every message is locked (AES-GCM) with a key made from the room name, so the relays cannot read it. */
const RELAYS=[['wss://broker.hivemq.com:8884/mqtt',{}],['wss://broker.emqx.io:8084/mqtt',{}],['wss://public.cloud.shiftr.io:443/mqtt',{username:'public',password:'public'}],['wss://mqtt.eclipseprojects.io:443/mqtt',{}],['wss://test.mosquitto.org:8081/mqtt',{}]];
const te=new TextEncoder(),td=new TextDecoder();
export function roomFromURL(){const p=new URLSearchParams(location.search);return (p.get('room')||'EP-RIYADH-SPEAK-31').toUpperCase().replace(/[^A-Z0-9-]/g,'').slice(0,40);}
export class Net{
 constructor(room,role){this.room=room;this.role=role;this.id=(()=>{try{let i=sessionStorage.getItem('reem-id');if(!i||role==='t'){i=Math.random().toString(36).slice(2,10);sessionStorage.setItem('reem-id',i);}return i;}catch(e){return Math.random().toString(36).slice(2,10);}})();this.seen=new Set();this.on=()=>{};this.onstate=()=>{};this.c=[];this.q=[];}
 async start(){const h=new Uint8Array(await crypto.subtle.digest('SHA-256',te.encode('reem|'+this.room)));this.key=await crypto.subtle.importKey('raw',await crypto.subtle.digest('SHA-256',te.encode('key|'+this.room+'|help reem speak')),'AES-GCM',false,['encrypt','decrypt']);
  this.topic='ep-reem/'+[...h.slice(0,10)].map(x=>x.toString(16).padStart(2,'0')).join('');
  try{this.bc=new BroadcastChannel(this.topic);this.bc.onmessage=e=>this.got(new Uint8Array(e.data));}catch(e){}
  if(window.mqtt)for(const [u,o] of RELAYS){try{const c=mqtt.connect(u,{...o,clientId:'reem_'+Math.random().toString(36).slice(2,12),keepalive:30,reconnectPeriod:4000,connectTimeout:9000,clean:true});c.on('connect',()=>{c.subscribe(this.topic+(this.role==='t'?'/s':'/t'),{qos:0});this.onstate(this.up());setTimeout(()=>this.role==='t'?this.send({k:'hello'}):this.onjoin&&this.onjoin(),250);});c.on('message',(t,m)=>this.got(new Uint8Array(m)));c.on('close',()=>this.onstate(this.up()));c.on('error',()=>{});c.u=u;this.c.push(c);}catch(e){}}
  this.onstate(this.up());}
 up(){return this.c.filter(c=>c.connected).length;}
 async send(o){const iv=crypto.getRandomValues(new Uint8Array(12)),body=te.encode(JSON.stringify({...o,_i:this.id,_r:this.role,_m:Math.random().toString(36).slice(2,11),_t:Date.now()})),ct=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},this.key,body)),p=new Uint8Array(12+ct.length);p.set(iv);p.set(ct,12);
  try{this.bc&&this.bc.postMessage(p.buffer.slice(0));}catch(e){}for(const c of this.c)if(c.connected)c.publish(this.topic+(this.role==='t'?'/t':'/s'),p,{qos:0});}
 async got(p){try{const o=JSON.parse(td.decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:p.slice(0,12)},this.key,p.slice(12))));if(o._r===this.role||this.seen.has(o._m))return;this.seen.add(o._m);if(this.seen.size>4000)this.seen=new Set([...this.seen].slice(-1500));this.on(o);}catch(e){}}
}
