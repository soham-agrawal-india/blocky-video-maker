import * as THREE from 'three';
import {EffectComposer} from '/vendor/js/addons/postprocessing/EffectComposer.js';
import {RenderPass} from '/vendor/js/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from '/vendor/js/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from '/vendor/js/addons/postprocessing/OutputPass.js';
import {drawCaption,titleCard} from './lib/captions.js';
import {Actor,box,label,mat} from './lib/rig.js';
import {MOTIONS,LENGTH,STAY} from './lib/motions.js';
import {buildPlace,PROPS} from './lib/places.js';
import {toyshop} from './lib/lively.js';
import {shot} from './lib/cameras.js';
import {post,clamp,smooth,noise,env,rnd,lerp,back,hash} from './lib/util.js';
async function main(){
await Promise.all(['40px "Arial Black"','bold 40px Arial'].map(f=>document.fonts.load(f)));
const job=await(await fetch('/job.json')).json(),{w:W,h:H,fps}=job,tall=H>W;
if(job.describe){const out={places:{},moves:Object.fromEntries(Object.keys(MOTIONS).map(k=>[k,LENGTH[k]||1.4])),stay:[...STAY],props:Object.keys(PROPS)};for(const p of job.describe){const s=new THREE.Scene();out.places[p]=buildPlace(s,p,{time:'day'}).marks}return post('/done',JSON.stringify(out))}
const S=job.scene,cv=document.createElement('canvas'),R=new THREE.WebGLRenderer({canvas:cv,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:true});
R.setPixelRatio(1);R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.info.autoReset=false;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.12;
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(40,W/H,.05,140),P=buildPlace(scene,S.place,{time:S.time||'day',...S.opt});
const mark=k=>Array.isArray(k)?{x:k[0],z:k[1],y:k[2]||0}:(m=>({x:m[0],z:m[1],y:m[2]||0}))(P.marks[k]||P.marks.center);
const cast={};for(const a of S.actors){for(const k of a.keys)if(k.mark!=null){const m=mark(k.mark);k.x=m.x+(k.dx||0);k.z=m.z+(k.dz||0);k.y=m.y}const c=cast[a.id]=new Actor(a.id,a.look);c.S=a;scene.add(c.root);c.props=(a.holds||[]).map(h=>{const g=(PROPS[h.prop]||PROPS.box)();g.visible=false;(h.hand==='l'?c.J.lH:c.J.rH).add(g);return{...h,g}});c.holding=t=>c.props.some(h=>t>=h.t0&&t<h.t1)}
const where=(id,t)=>{const a=cast[id];if(a){const p=a.root.position;return{x:p.x,z:p.z,y:p.y+a.headY-(a.sat||0)}}if(id==='camera')return{x:cam.position.x,y:cam.position.y,z:cam.position.z};if(P.marks[id]){const m=mark(id);return{x:m.x,y:m.y+1,z:m.z}}return id==='up'?{x:0,y:6,z:1}:null};
const lively=S.opt?.lively==='on';if(lively)for(const a of Object.values(cast))a.lively=true;const toys=lively&&S.place==='toyshop'?toyshop(P,scene,S,{Actor,box,mat},where):null;
const F=S.fx||[],on=(n,t)=>F.some(f=>f.name===n&&t>=f.t0&&t<f.t1);
// weather and bits
const parts=[];const mk=(n,make)=>{const g=new THREE.Group();scene.add(g);const r=rnd(S.place+n.length),L=[];for(let i=0;i<n;i++){const m=make(r,i);g.add(m);L.push({m,a:r(),b:r(),c:r()})}g.visible=false;return{g,L}};
const need=n=>F.some(f=>f.name===n);
const rain=need('rain')&&mk(420,()=>new THREE.Mesh(new THREE.BoxGeometry(.012,.42,.012),new THREE.MeshBasicMaterial({color:'#bcd6ff',transparent:true,opacity:.5})));
const snow=need('snow')&&mk(360,(r)=>new THREE.Mesh(new THREE.SphereGeometry(.018+.02*r(),6,5),new THREE.MeshBasicMaterial({color:'#fff'})));
const conf=need('confetti')&&mk(260,(r,i)=>new THREE.Mesh(new THREE.PlaneGeometry(.06,.09),new THREE.MeshStandardMaterial({color:['#ff5d5d','#ffd23f','#4aa3ff','#5fd47a','#ff7ac0'][i%5],side:THREE.DoubleSide})));
const dust=mk(70,(r)=>new THREE.Mesh(new THREE.SphereGeometry(.004+.004*r(),5,4),new THREE.MeshBasicMaterial({color:/night|spooky|dark/.test(S.time||'')?'#b9c8ff':'#fff2cf',transparent:true,opacity:.4})));dust.g.visible=true;
const smoke=need('smoke')&&mk(26,()=>new THREE.Mesh(new THREE.SphereGeometry(.3,12,9),new THREE.MeshStandardMaterial({color:'#d9d4e6',transparent:true,opacity:.5,roughness:1})));
const icons=F.filter(f=>f.icon).map(f=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:label(f.icon,'rgba(0,0,0,0)',f.color||'#ffd23f',256,256,'Arial Black',44),transparent:true,depthTest:false,toneMapped:false}));s.visible=false;scene.add(s);return{...f,s}});
const comp=new EffectComposer(R,new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:job.samples??4}));comp.addPass(new RenderPass(scene,cam));const bloom=new UnrealBloomPass(new THREE.Vector2(W/2,H/2),.2,.5,1.0);comp.addPass(bloom);comp.addPass(new OutputPass());
const out=document.createElement('canvas');out.width=W;out.height=H;const g=out.getContext('2d',{alpha:false,willReadFrequently:true});
const vg=g.createRadialGradient(W/2,H*.46,Math.min(W,H)*.42,W/2,H*.5,Math.max(W,H)*.68);vg.addColorStop(0,'rgba(8,4,20,0)');vg.addColorStop(1,'rgba(8,4,20,.5)');
function subject(id,t){const a=cast[id];if(!a)return null;const v=new THREE.Vector3(),d=new THREE.Vector3();a.J.head.getWorldPosition(v);a.J.head.getWorldDirection(d);const lying=Math.abs(d.y)>.8;return{x:v.x,y:v.y,z:v.z,ry:lying?a.root.rotation.y:Math.atan2(d.x,d.z),k:a.scale*(a.kind==='blob'?1.35:1)}}
function clampCam(p,l){const c=P.cam;p.x=clamp(p.x,...c.x);p.y=clamp(p.y,...c.y);p.z=clamp(p.z,...c.z);
 // keep the camera out of people
 for(const a of Object.values(cast)){if(!a.root.visible)continue;const d=new THREE.Vector2(p.x-a.root.position.x,p.z-a.root.position.z);const m=.52*a.scale;if(d.length()<m&&p.y<a.root.position.y+a.height&&p.y>a.root.position.y){d.setLength(m);p.x=a.root.position.x+d.x;p.z=a.root.position.z+d.y}}}
function blockers(who,f,p){const L=[];for(const id in cast){const a=cast[id];if(id===who||!a.root.visible)continue;const q=a.root.position,dx=f.x-p.x,dz=f.z-p.z,n=dx*dx+dz*dz||1,u=((q.x-p.x)*dx+(q.z-p.z)*dz)/n;if(u<=.02||u>=.97)continue;const d=Math.hypot(p.x+dx*u-q.x,p.z+dz*u-q.z),y=p.y+(f.y-p.y)*u;if(d<(u<.75?.46*a.scale+.4*f.k*u:.3*a.scale+.24*f.k*u)&&y>q.y-.1&&y<q.y+a.height+.15)L.push(id)}return L}
const UPRIGHT=new Set(['umbrella','balloon','lantern','flower','icecream','magnifier','shovel','camera','balls']),QQ=new THREE.Quaternion();
const soft=/night|spooky|dark/.test(S.time||'')?new THREE.PointLight('#ffe2c4',3.2,9,1.2):null;if(soft)scene.add(soft);
const TINT={red:['#ff4a3a','#ff5a40'],green:['#5dff8a','#7dffa0'],blue:['#4a7dff','#6a9bff'],purple:['#b45aff','#c98aff'],gold:['#ffcf5a','#ffe08a']};
// is a chair, shelf or wall between the camera and this face?
const ray=new THREE.Raycaster();
function furniture(f,p){let n=0;const to=new THREE.Vector3(),d=new THREE.Vector3(),sx=(p.z-f.z),sz=-(p.x-f.x),m=Math.hypot(sx,sz)||1;for(const[a,b]of[[0,0],[-.22,0],[.22,0],[0,-.35],[0,.12]]){to.set(f.x+a*f.k*sx/m,f.y+b*f.k,f.z+a*f.k*sz/m);d.subVectors(to,p);const L=d.length();ray.set(p,d.normalize());ray.near=0;ray.far=Math.max(.05,L-.4*f.k);if(ray.intersectObject(P.group,true).some(h=>h.object.visible&&!h.object.material.transparent))n++}return n>1?1:0}
function setup(t){
 P.update(t);
 // lights
 let L=1;if(on('dark',t))L=.24;for(const f of F)if(f.name==='flicker'&&t>=f.t0&&t<f.t1)L*=noise(t*17,3)> -.15?1:.3;
 P.dim=L;P.lamps.forEach(l=>{if(!P.marks.fire||L<1)l.intensity=l.userData.base*L});const tint=TINT[Object.keys(TINT).find(k=>on(k,t))];P.tint=tint;[P.hemi,P.key,P.fill].forEach((l,i)=>l.intensity=P.base[i]*(P.inside?lerp(.32,1,L):lerp(.6,1,L)));P.hemi.color.set(tint?tint[0]:P.hc||(P.hc='#'+P.hemi.color.getHexString()));P.key.color.set(tint?tint[1]:P.kc||(P.kc='#'+P.key.color.getHexString()));
 for(const k in P.doors||{}){let o=0;for(const f of F)if(f.door===k||(f.door===true&&k==='door')){if(f.name==='opendoor'&&t>=f.t0)o=back((t-f.t0)/.5);if(f.name==='closedoor'&&t>=f.t0)o=1-smooth((t-f.t0)/.22)}P.doors[k].rotation.y=o*1.75}
 for(const a of Object.values(cast)){a.pose(t,a.S,where);for(const h of a.props)h.g.visible=t>=h.t0&&t<h.t1}
 toys?.update(t);
 scene.updateMatrixWorld(true);
 // these always hang or stand straight, whatever the hand does
 for(const a of Object.values(cast))for(const h of a.props)if(h.g.visible&&UPRIGHT.has(h.prop)){h.g.parent.getWorldQuaternion(QQ).invert();h.g.quaternion.copy(QQ);h.g.userData.tick?.(t);h.g.rotateY(a.root.rotation.y);h.g.rotateZ(.05*Math.sin(t*2.3));h.g.updateMatrixWorld(true)}
 const fall=(q,h,sp,sw,fn)=>{q.g.visible=true;for(const o of q.L){const y=h-((o.b*h+t*sp*(.8+.4*o.c))%h);o.m.position.set((o.a-.5)*9+Math.sin(t*(.6+o.c)+o.b*9)*sw,y,(o.c-.5)*8+.6);fn&&fn(o)}};
 if(rain){rain.g.visible=false;if(on('rain',t))fall(rain,5,11,0)}if(snow){snow.g.visible=false;if(on('snow',t))fall(snow,4.6,.8,.35)}
 if(conf){conf.g.visible=false;const f=F.find(f=>f.name==='confetti'&&t>=f.t0&&t<f.t1);if(f){conf.g.visible=true;const u=t-f.t0;for(const o of conf.L){o.m.position.set((o.a-.5)*6+Math.sin(u*3+o.b*9)*.12,3.4-u*(1+o.c)+o.b*1.4,(o.c-.5)*4+.8);o.m.rotation.set(u*6*o.a,u*5*o.b,0)}}}
 if(smoke){smoke.g.visible=false;const f=F.find(f=>f.name==='smoke'&&t>=f.t0&&t<f.t1);if(f){smoke.g.visible=true;const u=t-f.t0,m=f.at?(where(f.at,t)||mark('center')):mark('center');for(const o of smoke.L){const r=.2+Math.min(1,u*2.2)*(.35+o.a*.6),an=o.b*6.28;o.m.position.set(m.x+Math.cos(an)*r,(m.y||.6)-.5+o.c*.9+u*.5,m.z+Math.sin(an)*r);o.m.scale.setScalar(clamp(u*5)*(.3+o.a*.5)*(1+u*.3));o.m.material.opacity=.4*clamp(1.3-u/(f.t1-f.t0)*1.3)}}}
 for(const o of dust.L)o.m.position.set((o.a-.5)*6+Math.sin(t*.3+o.b*9)*.3,.3+((o.b*2.6+t*.05*(.5+o.c))%2.6),(o.c-.5)*4+.8);
 // camera
 let sh=S.shots[0];for(const s of S.shots)if(s.t0<=t+1e-4)sh=s;
 const freeze=subject(sh.who,t)||subject(Object.keys(cast).find(k=>cast[k].root.visible)||Object.keys(cast)[0],t)||{x:0,y:1.3,z:0,ry:0,k:1};
 // a steady subject: follow walking people, ignore small head movement
 const a=cast[sh.who];if(a&&sh.type!=='extreme'){const lie=freeze.y-a.root.position.y<a.headY*.72;freeze.x=lerp(freeze.x,a.root.position.x,lie?0:.7);freeze.z=lerp(freeze.z,a.root.position.z,lie?0:.7);if(!lie)freeze.y=a.root.position.y+a.headY*(a.J.hips.position.y<a.hipY-.12?.84:1)-.0}
 sh.yaw??=freeze.ry;let dy=((freeze.ry-sh.yaw+Math.PI)%6.28318+6.28318)%6.28318-Math.PI;sh.yaw+=clamp(dy,-1,1)*.03;const own=freeze.ry;freeze.ry=['behind'].includes(sh.type)?own:sh.yaw;
 const quake=F.reduce((m,f)=>f.name==='shake'&&t>=f.t0&&t<f.t1?Math.max(m,(f.power||1)*(1-(t-f.t0)/(f.t1-f.t0))):m,0);
 const frame=(side,uu,ty)=>{const r=shot(ty||sh.type,freeze,sh.other?subject(sh.other,t):null,uu??clamp((t-sh.t0)/Math.max(.5,sh.t1-sh.t0)),t,tall,{side,shake:Math.max(quake*2.2,sh.shake||0)});clampCam(r.p,r.l);return r};
 let r=frame(sh.side);
 // nobody may stand between the camera and the person it looks at: try the other side, else leave that person out of this shot
 // look at the start, middle and end of the shot, from both sides and closer, and take the clearest view
 if(!/wide|two|top|ots|pov|behind/.test(sh.type)&&!sh.checked){sh.checked=1;const s0=sh.side||1;let best=null;
  for(const[ty,sd]of[[sh.type,s0],[sh.type,-s0],['close',s0],['close',-s0]]){const who=new Set();let f=0;for(const u of[.02,.25,.5,.75,1]){const q=frame(sd,u,ty);blockers(sh.who,freeze,q.p).forEach(x=>who.add(x));f+=furniture(freeze,q.p)}
   const c=f*3+who.size+(ty!==sh.type?1.5:0)+(sd!==s0?.1:0);if(!best||c<best.c)best={c,ty,sd,who:[...who]};if(!c)break}
  sh.type=best.ty;sh.side=best.sd;sh.hide=best.who;r=frame(sh.side)}
 // the camera must never end up inside a head: leave that person out of the rest of this shot
 if(sh.type!=='pov')for(const id in cast)if(id!==sh.who&&cast[id].root.visible&&!(sh.hide||[]).includes(id)){const h=subject(id,t);if(h&&Math.hypot(h.x-r.p.x,h.y-r.p.y,h.z-r.p.z)<(sh.type==='ots'?.55:.8)*h.k)sh.hide=[...(sh.hide||[]),id]}
 for(const id of sh.hide||[])cast[id].root.visible=false;
 cam.position.copy(r.p);if(soft)soft.position.set(r.p.x,r.p.y+.5,r.p.z);cam.fov=r.fov;cam.up.set(0,1,0);cam.lookAt(r.l);if(r.roll)cam.rotateZ(r.roll);
 if(tall)cam.setViewOffset(W,H,0,Math.round(H*(sh.type==='wide'||sh.type==='two'||sh.type==='top'?.0:.055)),W,H);cam.updateProjectionMatrix();
 for(const i of icons){const u=t-i.t0;i.s.visible=u>=0&&t<i.t1&&!!cast[i.who]?.root.visible;if(i.s.visible){const q=subject(i.who,t);i.s.position.set(q.x+.32*q.k,q.y+.46*q.k+.04*Math.sin(u*4),q.z+.1);i.s.scale.setScalar(.36*q.k*back(u/.18))}}
}
function overlay(t){
 g.drawImage(cv,0,0);g.fillStyle=vg;g.fillRect(0,0,W,H);
 for(const f of F){if(f.name==='flash'&&t>=f.t0&&t<f.t1){g.fillStyle=`rgba(255,255,255,${.9*(1-(t-f.t0)/(f.t1-f.t0))})`;g.fillRect(0,0,W,H)}}
 const fade=Math.max(S.fadein?1-smooth((t-S.t0)/S.fadein):0,S.fadeout?smooth((t-(S.t1-S.fadeout))/S.fadeout):0);if(fade>0){g.fillStyle=`rgba(0,0,0,${fade})`;g.fillRect(0,0,W,H)}
 for(const c of S.cards||[])titleCard(g,c.text,c.sub,env(t,c.t0,c.t1,.2,.3),W,H);
 drawCaption(g,job.caps||[],t,W,H,job.kind||(tall?'short':'film'));
}
const draw=t=>{setup(t);R.info.reset();comp.render();overlay(t)};
if(job.stills){for(const[i,t]of job.stills.entries()){draw(t);const b=await new Promise(r=>out.toBlob(r,'image/jpeg',.86));await post(`/file?name=${job.name||'still'}_${String(i).padStart(2,'0')}.jpg`,b)}return post('/done','{}')}
const n0=Math.round(job.t0*fps),n1=Math.round(job.t1*fps),T0=performance.now();let last=T0;
for(let n=n0;n<n1;n++){draw(n/fps);await post('/frame',g.getImageData(0,0,W,H).data);if(performance.now()-last>1000){last=performance.now();await post('/progress',JSON.stringify({done:n-n0,total:n1-n0}))}}
await post('/framesdone','');await post('/done',JSON.stringify({frames:n1-n0,sec:(performance.now()-T0)/1000,calls:R.info.render.calls,tris:R.info.render.triangles}));
}
addEventListener('error',e=>post('/error',''+(e.error?.stack||e.message)));main().catch(e=>post('/error',''+(e.stack||e)));
