/* the mouth timing that the game uses today */
export {mouthAt} from '../js/voice.js';
const V={a:'a','ɑ':'a','æ':'a','ʌ':'a','ɐ':'a','ɒ':'a','ə':'s','ɜ':'s','ɔ':'o','o':'o','u':'o','ʊ':'o','w':'o','ɹ':'o','e':'e','ɛ':'e','i':'e','ɪ':'e','j':'e','m':'n','b':'n','p':'n','f':'s','v':'s'};
export function visemes(ph,dur){const T=[];for(const c of (ph||'')){if('ˈˌ'.includes(c))continue;if(c==='ː'){if(T.length)T[T.length-1][1]+=.9;continue;}if('.!?;:,'.includes(c)){T.push(['n',c===','?1.6:3.2]);continue;}if(c===' '){if(T.length)T[T.length-1][1]+=.12;continue;}const v=V[c]||'s';T.push([v,'aeo'.includes(v)?1.45:.85]);}
 if(T.length&&T[T.length-1][0]==='n'&&T[T.length-1][1]>3)T[T.length-1][1]=.8;const sum=T.reduce((a,b)=>a+b[1],0)||1;let t=0;const out=[];for(const [v,w] of T){const d=w/sum*dur;out.push([t,v]);t+=d;}return out;}
