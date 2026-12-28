// "lively=on" in a SCENE line: bigger poses with a bounce, squash and stretch, faces that pop, and a shop full of toys that react.
// Everything depends only on the time t, because the parts of a video are drawn separately. Without the switch nothing here runs.
import * as THREE from 'three';
import {clamp,lerp,smooth,hash,noise,rnd,back} from './util.js';
const S=Math.sin,E=Math.exp,PI=Math.PI;
const BIG=new Set('wave bigwave point pointup shrug nod shake laugh shock scream cheer bow jump beg lookaround stomp clap openarms'.split(' ')),BOUNCE=new Set([...BIG,'crossarms','hips','think','gasp','whisper','facepalm','pointself','stop','sneeze']);
// how strongly a gesture is mixed in: it goes a little too far, then settles
export function punch(m,t,w){if(!BOUNCE.has(m.name))return w;const v=Math.max(0,t-m.t0-.09);return w*(BIG.has(m.name)?1.1:1)*(1+.34*E(-6*v)*S(14*v))}
export function liven(p,face,c){const{t,talk,acts,te,emo,go,phase,id,k}=c,still=Math.abs(p.hx)<.05;let sq=0;
 for(const a of acts){if(!BOUNCE.has(a.name))continue;const v=t-a.t0+.16;if(v<0||v>1.4)continue;
  const q=v<.16?smooth(v/.16):1-smooth((v-.16)/.09);if(still&&go<.1){p.lt-=.38*q;p.lk+=.76*q;p.rt-=.38*q;p.rk+=.76*q}sq-=.07*q;                 // get ready
  const u=v-.2;if(u>0)sq+=.1*E(-5.5*u)*S(15*u);                                                                                                // spring up
 }
 for(const a of acts)if(a.name==='sneeze'){const u=(t-a.t0)/(a.t1-a.t0);if(u<0||u>1.2)continue;if(u<.55)sq+=.13*smooth(u/.5);else{const v=(u-.55)*(a.t1-a.t0);sq-=.24*E(-5*v)*Math.cos(13*v);p.nx=Math.min(p.nx,.34);p.sx=Math.min(p.sx,.3);if(still)p.up+=.12*S(clamp(v/.26)*PI);p.lz+=.5*E(-6*v);p.rz+=.3*E(-6*v)}}
 const u=t-te;if(u>=0&&u<1.2){const q=E(-5*u)*S(13*u);face.browY+=.9*q;face.open*=1+.28*q;face.pupil*=1-.18*q;face.curve*=1+.35*q;sq+=.05*q;p.nx-=.1*q;
  if((emo==='shocked'||emo==='scared')&&still&&go<.1){p.up+=.13*S(clamp(u/.27)*PI);if(u>.27)sq-=.1*E(-9*(u-.27))*Math.cos(20*(u-.27))}}
 if(talk){const v=t-talk.t0,b=S(v*2*PI*1.9);sq+=.06*E(-7*v)*S(17*v)+.013*b*k;p.nx+=.045*b*k;p.sx-=.03*Math.max(0,S(v*2.6))*k;p.nz+=.07*noise(v*1.5,talk.t0+9);face.browY+=.45*Math.max(0,noise(v*1.6,talk.t0));face.mo=Math.min(1.25,face.mo*1.18);face.mw*=1.08}
 else{const n=Math.floor(t/1.3+id),f=smooth((t/1.3+id-n)/.08);face.gx=clamp(face.gx+.16*lerp(hash('g'+(n-1)+id)-.5,hash('g'+n+id)-.5,f)*2,-1,1)}
 if(go>0)sq+=.05*go*S(2*phase-.6);
 p.sz+=.05*S(t*1.15+id)*(1-go);p.nz-=.045*S(t*1.15+id-.35)*(1-go);p.sy+=.05*S(t*.8+id*2);
 face.open=Math.min(1.5,face.open);p.sq=clamp(p.sq+sq,.8,1.2)}

// ---- the toy shop: toys on the shelves, the clown's box, a clock, flags and a small train
const LOOKS=[{top:'#ff7a45',pants:'#3f6fb5',hair:'#6a3a20',style:'buns'},{top:'#4ab8a8',pants:'#5a3d7a',hair:'#22201f',style:'short',hat:'tophat',hatcolor:'#2f3550'},{kind:'blob',fur:'#f0a7d0',top:'#f0a7d0',eyes:'#7a3a90'},{top:'#ffd23f',pants:'#c8434a',hair:'#d9742e',style:'spiky'},{kind:'robot',skin:'#a9c4dd',top:'#7f9fc4',pants:'#4a5670',shoes:'#39445c',eyes:'#2a7fff'},{top:'#8a6be0',pants:'#2f3b63',hair:'#f0d27a',style:'pony',skin:'#8a5a3a',lashes:1},{kind:'blob',fur:'#8fd06a',top:'#8fd06a',eyes:'#3a5a20'}];
const SPOT=[[-1.86,2],[-2.72,3],[-3.3,1],[1.84,3],[2.62,2],[3.35,3],[-2.2,4]];
export function toyshop(P,scene,Sc,{Actor,box,mat},where){
 const hear=Sc.hear||[],said=w=>hear.filter(h=>h[1]===w).map(h=>h[0]),night=/night|spooky/.test(Sc.time||''),G=()=>new THREE.Group(),root=G();scene.add(root);
 const sneezes=[];for(const a of Sc.actors)for(const m of a.acts)if(m.name==='sneeze')sneezes.push({t:m.t0+.55*(m.t1-m.t0),id:a.id});for(const t of said('achoo'))if(!sneezes.some(s=>Math.abs(s.t-t)<1.6))sneezes.push({t,id:null});
 const clown=said('clown'),quiet=said('toys'),laughs=[];for(const a of Sc.actors)for(const m of a.acts)if(m.name==='laugh')laughs.push(m);
 const talks=[];for(const a of Sc.actors)for(const l of a.speech)talks.push([l.t0,a.id]);talks.sort((a,b)=>a[0]-b[0]);
 const alive=night&&quiet.length?(Sc.actors.find(a=>a.in>Sc.t0+1)||{in:Sc.t0}).in:Sc.t0;                       // at night they pretend to be toys until somebody is polite
 const v=new THREE.Vector3(),old=[];P.group.updateMatrixWorld(true);P.group.traverse(o=>{if(o.isGroup&&o.parent?.isGroup&&o.parent!==P.group)old.push(o)});
 const minis=SPOT.map(([x,r],i)=>{const y=.105+.625*r,z=-2.2,R=rnd('toy'+i+Sc.t0),L=LOOKS[i],k=(L.kind==='blob'?.34:.3)*(r===4?1.25:1);
  for(const o of old){o.getWorldPosition(v);if(Math.abs(v.x-x)<.29&&Math.abs(v.y-y)<.08&&Math.abs(v.z-z)<.25)o.visible=false}
  const a=new Actor('toy'+i,{...L,scale:k});a.lively=true;const ry=clamp(-x*.22,-.7,.7),T={id:'toy'+i,keys:[{t:Sc.t0,x,z:z+.06,y,ry}],turns:[],emo:[],speech:[],acts:[],looks:[],in:Sc.t0,out:1e9};
  const act=(name,t0,d,hold)=>T.acts.push({name,t0,t1:t0+d,hold:!!hold}),mood=(t,e)=>T.emo.push({t,e}),busy=(t0,t1)=>T.acts.some(q=>q.t0<t1&&q.t1>t0);
  mood(Sc.t0,'neutral');T.looks.push({t:Sc.t0,at:talks[0]?.[1]||'camera'});
  for(const s of sneezes){const d=s.t+R()*.12;act('shock',d,.9);mood(d,'shocked');act('coverears',d+.95,1.5,1);mood(d+1,'scared');mood(d+2.7,'worried')}
  for(const t of clown){const d=t+.1+R()*.25;act('hide',d,1.5,1);mood(d,'scared');mood(d+1.9,'worried')}
  for(const l of laughs)if(!busy(l.t0,l.t1)){const d=l.t0+R()*.3;act('laugh',d,l.t1-l.t0);mood(d,'laughing');mood(l.t1+.3,'happy')}
  for(const[t,id]of talks)if(t>=alive)T.looks.push({t:t+.12+R()*.4,at:id});
  if(alive>Sc.t0){mood(Sc.t0+.1,'neutral');T.looks.push({t:quiet[0],at:'up'});const d=alive+.5+R()*.4;act('bigwave',d,1.7);mood(d,'happy')}
  for(let t=alive+1+R()*2.5;t<Sc.t1;t+=2.6+R()*2.6){const n=['wave','nod','dance','clap','lookaround','jump','shrug','bounce'][R()*8|0],d={dance:2,lookaround:2.2,bounce:1.2,jump:.85,nod:.9}[n]||1.5;if(!busy(t-.2,t+d+.2)&&!(alive===Sc.t0&&night&&sneezes.length))act(n,t,d)}
  for(const q of['emo','looks'])T[q].sort((a,b)=>a.t-b.t);T.acts.sort((a,b)=>a.t0-b.t0);a.S=T;scene.add(a.root);return a});
 // the clown's box stands on the counter. Its handle turns when somebody says the word
 const cb=G();const last=/evening/.test(Sc.time||'')&&sneezes.length>0;if(last){cb.position.set(1.475,.985,.13);cb.rotation.y=.15;cb.scale.setScalar(1.1)}else{cb.position.set(1.37,.985,.3);cb.rotation.y=.12}root.add(cb);cb.add(box(.22,.2,.2,'#c8323a',0,.1,0,.012));for(const[x,z,w,d]of[[0,.101,.13,.012],[-.111,0,.012,.12]])cb.add(box(w,.1,d,'#ffd23f',x,.1,z,.01));
 const lid=G();lid.position.set(0,.2,-.1);cb.add(lid);lid.add(box(.235,.03,.215,'#3f6fb5',0,.012,.1,.01));const crank=G();crank.position.set(-.115,.1,0);crank.scale.x=-1;cb.add(crank);crank.add(box(.05,.02,.02,'#e8c45a',.02,0,0,.005),box(.018,.09,.018,'#e8c45a',.045,.04,0,.005),box(.05,.028,.028,'#ffffff',.07,.085,0,.01));
 const coil=[...Array(7)].map((_,i)=>{const m=box(.09,.012,.09,i%2?'#ffd23f':'#e8505b',0,0,0,.006);cb.add(m);return m});const hd=G();cb.add(hd);hd.add(box(.13,.12,.11,'#e6d8cc',0,0,0,.04));for(const d of[-1,1]){hd.add(box(.055,.07,.06,'#ff8a2a',d*.078,.02,-.01,.025),box(.026,.034,.008,'#17101c',d*.03,.014,.056,.004),box(.03,.008,.006,'#17101c',d*.03,.043,.057,.003))}hd.add(box(.034,.034,.03,mat('#ff3b3b',.35),0,-.012,.064,.015),box(.07,.012,.006,'#a01828',0,-.038,.056,.003));
 const popT=last?Math.min(hear.at(-1)[0]+.4,Sc.t1-1):1e9;
 const open=t=>{let o=0;for(const c of clown){const u=t-c-.25;if(u>0&&u<1.5)o=Math.max(o,.2*Math.min(1,smooth(u/.2),smooth((1.5-u)/.12))+.05*S(u*34)*(u<.5?1:.3))}for(const s of sneezes){const u=t-s.t;if(u>0&&u<.5)o=Math.max(o,.25*S(u/.5*PI))}if(last){const u=t-popT;if(u>-.8&&u<=0)o=Math.max(o,.16+.05*S(u*40));if(u>0)o=1.25*back(u/.25)}return Math.max(0,o)};
 const wind=t=>{let a=0;for(const c of clown)a+=7*smooth((t-c)/1.6);if(last)a+=14*clamp((t-sneezes.at(-1).t)/(popT-sneezes.at(-1).t));return a};
 // clock with a pendulum, on the wall next to the sign
 const ck=G();ck.position.set(-1.14,2.45,-2.44);root.add(ck);ck.add(box(.42,.42,.06,'#8a5a3a',0,0,0,.06),box(.34,.34,.02,'#fff6e0',0,0,.035,.06));for(let i=0;i<4;i++){const a=i*PI/2;ck.add(box(.022,.022,.008,'#5a3520',S(a)*.135,Math.cos(a)*.135,.048,.004))}const hand=(w,h,c)=>{const g=G();g.position.z=.054;g.add(box(w,h,.008,c,0,h/2-.01,0,.004));ck.add(g);return g},hh=hand(.022,.085,'#2a1a14'),mh=hand(.016,.125,'#2a1a14'),sh=hand(.008,.13,'#c8323a'),pen=G();pen.position.set(0,-.2,-.005);ck.add(pen);pen.add(box(.014,.24,.01,'#e8c45a',0,-.12,0,.004),box(.08,.08,.02,'#e8c45a',0,-.25,0,.035));
 // flags under the ceiling
 const flags=[];for(let i=0;i<15;i++){const x=(i-7)*.55,g=G();g.position.set(x,3.08-.13*(1-((i%5)-2)**2/4)*1,-1.95);const s=new THREE.Shape();s.moveTo(-.13,0);s.lineTo(.13,0);s.lineTo(0,-.26);const m=new THREE.Mesh(new THREE.ShapeGeometry(s),new THREE.MeshStandardMaterial({color:['#ff5d5d','#ffd23f','#4aa3ff','#5fd47a','#ff7ac0'][i%5],side:THREE.DoubleSide,roughness:.8}));g.add(m);root.add(g);flags.push(g)}
 // a small train behind the people
 const cars=[0,1,2].map(i=>{const g=G(),c=['#d9443f','#3f8fd2','#ffd23f'][i];g.add(box(.3,.14,.17,c,0,.13,0,.03));if(!i)g.add(box(.12,.16,.16,c,-.08,.25,0,.03),box(.05,.12,.05,'#2a2a33',.09,.25,0,.015),box(.04,.04,.04,mat('#fff3b0',.4,{emissive:'#ffe08a',emissiveIntensity:2}),.155,.14,0,.015));else for(let j=0;j<2;j++)g.add(box(.1,.1,.1,['#5fd47a','#ff7ac0','#b57bff','#ff9a3d'][i*2-2+j],-.07+j*.14,.25,0,.02));g.userData.w=[-.09,.09].flatMap(x=>[-1,1].map(d=>{const w=box(.075,.075,.03,'#2a2a33',x,.045,d*.085,.03);g.add(w);return w}));root.add(g);return g});
 const go=t=>{if(alive>Sc.t0&&t>quiet[0]-3){const s=quiet[0]-3;return s+Math.max(0,t-alive-.4)}return t};
 // what flies out of a sneeze
 const puffs=sneezes.map((s,i)=>{const r=rnd('puff'+i+Sc.t0),L=[];for(let j=0;j<20;j++){const m=new THREE.Mesh(new THREE.SphereGeometry(.05,8,6),new THREE.MeshStandardMaterial({color:'#e6f4ff',transparent:true,opacity:.7,roughness:1}));m.visible=false;root.add(m);L.push({m,a:(r()-.5)*1.1,b:(r()-.35)*.8,c:.5+r()*.9})}return{...s,L}});
 return{update(t){for(const a of minis)a.pose(t,a.S,where);
  const o=open(t);lid.rotation.x=-o*1.75;const u=t-popT,up=u>0?.4*(1+.5*E(-4.5*u)*S(17*u))*clamp(u/.09):0;hd.position.y=.1+up+.004*S(t*9)*clamp(o*3);hd.position.x=up*.1*S(t*7);coil.forEach((m,i)=>{m.visible=up>0;m.position.set(hd.position.x*(i+1)/8,.06+(hd.position.y-.1)*(i+1)/8,0)});hd.rotation.y=.25*S(t*1.3);hd.rotation.z=.12*S(t*2.1)*clamp(o);crank.rotation.x=wind(t);cb.rotation.z=.02*S(t*40)*(o>.01&&o<.3?1:0);
  const sec=Math.floor(t),f=back(clamp((t-sec)/.16)),m0=night?0:.02;sh.rotation.z=-(sec-1+f)*PI/30;mh.rotation.z=-(m0+t/3600)*2*PI;hh.rotation.z=-(night?0:9/12+t/43200)*2*PI;pen.rotation.z=.34*S(t*PI);
  flags.forEach((g,i)=>{g.rotation.x=.2*S(t*1.7+i*.7)+.08*noise(t*2,i);g.rotation.z=.07*S(t*1.2+i)});
  const x0=((go(t)*.42+1)%8.6)-4.3;cars.forEach((g,i)=>{const x=x0-i*.36;g.position.set(x,.004+.006*Math.abs(S(x*26)),-1.62);g.rotation.z=.02*S(x*26+i);g.visible=Math.abs(x)<3.9;for(const w of g.userData.w)w.rotation.z=-x/.0375});
  for(const s of puffs){const u=t-s.t,q=u>0&&u<1.1&&s.id&&where(s.id,t);for(const p of s.L){p.m.visible=!!q;if(!q)continue;const a=Sc.actors.find(a=>a.id===s.id),k=a.look.scale||1,ry=(a.keys.at(-1).ry||0)+p.a,d=(.2+p.c*(1-E(-4*u)))*k;p.m.position.set(q.x+S(ry)*d,q.y-.08*k+p.b*d*.6-.12*u*u*k,q.z+Math.cos(ry)*d);p.m.scale.setScalar(k*(.6+1.6*u));p.m.material.opacity=.7*(1-u/1.1)}}
 }}}
