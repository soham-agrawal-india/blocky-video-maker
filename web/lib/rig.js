// Our own blocky people ("Blockfolk"): big rounded heads, drawn faces, bending arms and legs. Everything is made in code.
import * as THREE from 'three';
import {RoundedBoxGeometry} from '/vendor/js/addons/geometries/RoundedBoxGeometry.js';
import {clamp,lerp,smooth,hash,noise,at,env,back} from './util.js';
import {MOTIONS} from './motions.js';
import {punch,liven} from './lively.js';
const geo=new Map();
export function rbox(w,h,d,r=.06){const k=[w,h,d,r].join();if(!geo.has(k))geo.set(k,new RoundedBoxGeometry(w,h,d,3,Math.min(r,w/2.01,h/2.01,d/2.01)));return geo.get(k)}
const mats=new Map();
export function mat(c,rough=.72,o={}){const k=c+rough+JSON.stringify(o);if(!mats.has(k))mats.set(k,new THREE.MeshStandardMaterial({color:c,roughness:rough,metalness:0,...o}));return mats.get(k)}
export function box(w,h,d,c,x=0,y=0,z=0,r=.04,o){const m=new THREE.Mesh(rbox(w,h,d,r),typeof c==='object'?c:mat(c,.72,o));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;return m}
const G=(x=0,y=0,z=0)=>{const g=new THREE.Group();g.position.set(x,y,z);return g};
const shade=(c,f)=>'#'+new THREE.Color(c).multiplyScalar(f).getHexString();

export const EMO={ // brow tilt (+ = sad), brow height, eye open, pupil size, mouth curve, cheek
 neutral:[0,0,1,1,.15,0],happy:[.05,.25,.92,1.08,.9,.5],excited:[.05,.6,1.18,1.15,1,.6],sad:[.75,.05,.78,1.05,-.75,0],crying:[.95,.1,.5,1,-1,.3],angry:[-.95,-.35,.82,.85,-.7,0],
 scared:[.7,.65,1.28,.62,-.55,0],shocked:[.25,.95,1.4,.55,-.1,0],worried:[.6,.25,1.02,.95,-.4,0],confused:[.15,.35,1,1,-.15,0],smug:[-.25,.1,.62,1,.55,0],evil:[-.8,-.1,.7,.8,.8,0],
 sleepy:[.2,-.15,.42,1,-.05,0],disgusted:[-.3,-.1,.6,.9,-.6,0],embarrassed:[.5,.3,.85,1,.2,1],laughing:[.1,.5,.14,1,1,.6],calm:[.05,.05,.85,1.02,.3,0],suspicious:[-.35,-.15,.5,.9,-.15,0],proud:[-.05,.3,.72,1,.7,.2],dead:[0,.1,1,.3,-.05,0],love:[.2,.35,.95,1.3,.85,1],dreamy:[.35,.4,.6,1.2,.5,.5],guilty:[.7,.05,.7,.9,-.3,.3],furious:[-1.15,-.55,.95,.55,-1,.4],hopeful:[.45,.45,1.12,1.2,.45,.2],bored:[-.05,-.2,.45,1,-.25,0],panic:[.85,.9,1.42,.42,-.8,0],mischief:[-.55,.2,.7,.95,.95,.3]};
const VIS={X:[0,0,0],M:[0,.02,0],A:[.5,.95,0],E:[.72,.42,0],O:[.34,.8,.7],U:[.22,.42,1],F:[.5,.18,0],S:[.6,.24,0],H:[.42,.38,0]};

class Face{
 constructor(look){this.c=document.createElement('canvas');this.c.width=512;this.c.height=480;this.g=this.c.getContext('2d');this.t=new THREE.CanvasTexture(this.c);this.t.colorSpace=THREE.SRGBColorSpace;this.t.anisotropy=4;this.look=look;this.key=''}
 draw(s){const k=JSON.stringify(s,(k,v)=>typeof v==='number'?Math.round(v*50)/50:v);if(k===this.key)return;this.key=k;
  const g=this.g,L=this.look,iris=L.eyes||'#4a3020';g.clearRect(0,0,512,480);
  const ey=212,ex=104,rx=L.toy?46:48,ry=58*s.open;
  if(s.cheek>0||L.cheeks){g.fillStyle=`rgba(255,96,96,${.16+.3*s.cheek})`;for(const d of[-1,1]){g.beginPath();g.ellipse(256+d*158,300,42,24,0,0,7);g.fill()}}
  if(L.freckles){g.fillStyle='rgba(140,70,40,.5)';for(const d of[-1,1])for(let i=0;i<3;i++){g.beginPath();g.arc(256+d*(130+i*22),286+(i%2)*14,5,0,7);g.fill()}}
  for(const d of[-1,1]){const x=256+d*ex;
   if(s.dead){g.strokeStyle='#1b1420';g.lineWidth=14;g.lineCap='round';g.beginPath();g.moveTo(x-28,ey-28);g.lineTo(x+28,ey+28);g.moveTo(x+28,ey-28);g.lineTo(x-28,ey+28);g.stroke();continue}
   if(ry<9){g.strokeStyle='#1b1420';g.lineWidth=13;g.lineCap='round';g.beginPath();if(s.curve>.6){g.arc(x,ey+22,38,Math.PI*1.12,Math.PI*1.88)}else{g.arc(x,ey-18,42,Math.PI*.18,Math.PI*.82)}g.stroke();continue}
   g.save();g.beginPath();g.ellipse(x,ey,rx,ry,0,0,7);g.fillStyle='#fff';g.fill();g.clip();
   const px=x+s.gx*20,py=ey+s.gy*18+4,pr=31*s.pupil;g.fillStyle=iris;g.beginPath();g.ellipse(px,py,pr,pr*1.18,0,0,7);g.fill();g.fillStyle='#120c14';g.beginPath();g.ellipse(px,py,pr*.62,pr*.78,0,0,7);g.fill();
   g.fillStyle='#fff';g.beginPath();g.arc(px-10*s.pupil,py-14*s.pupil,9*s.pupil,0,7);g.fill();g.beginPath();g.arc(px+10*s.pupil,py+12*s.pupil,4.5,0,7);g.fill();
   g.fillStyle='rgba(30,20,50,.16)';g.fillRect(x-60,ey-ry,120,ry*.42);g.restore();
   g.strokeStyle='#1b1420';g.lineWidth=L.lashes?15:11;g.beginPath();g.ellipse(x,ey,rx,ry,0,Math.PI*1.04,Math.PI*1.96);g.stroke();
   if(L.lashes){g.lineWidth=9;g.lineCap='round';g.beginPath();g.moveTo(x+d*44,ey-ry*.4);g.lineTo(x+d*64,ey-ry*.62);g.stroke()}
   if(s.tears>0){g.fillStyle='rgba(120,200,255,.85)';const ty=ey+ry+((s.tears*140)%130);g.beginPath();g.ellipse(x+d*14,ty,9,15,0,0,7);g.fill()}
  }
  g.strokeStyle=L.brow||shade(L.hair||'#3a2418',.75);g.lineWidth=L.thickbrow?26:19;g.lineCap='round';
  for(const d of[-1,1]){const x=256+d*ex,y=ey-74-s.browY*22+(s.oneBrow&&d>0?-20:0),k=s.brow*24;g.beginPath();g.moveTo(x-d*38,y-k);g.quadraticCurveTo(x,y-9,x+d*40,y+k*.8);g.stroke()}
  // mouth: width, opening, roundness, curve
  const my=358,w=lerp(lerp(74,92,clamp(s.curve)),40,s.round)*(.8+.42*s.mw),op=s.mo*62,cv=s.curve*24*(1-s.round*.7);
  g.lineWidth=11;g.strokeStyle='#3b1218';g.lineJoin='round';
  if(op<6){g.beginPath();g.moveTo(256-w,my-cv*.55);g.quadraticCurveTo(256,my+cv*1.5,256+w,my-cv*.55+(s.smirk?-12:0));g.stroke()}
  else{g.beginPath();if(s.round>.5){g.ellipse(256,my+6,w*.92,op*.72+12,0,0,7)}else{g.moveTo(256-w,my-cv*.6);g.quadraticCurveTo(256,my-op*.28+cv*.25,256+w,my-cv*.6);g.quadraticCurveTo(256+w*.72,my+op+cv,256,my+op+cv);g.quadraticCurveTo(256-w*.72,my+op+cv,256-w,my-cv*.6)}g.closePath();g.fillStyle='#5a1420';g.fill();g.save();g.clip();
   if(op>14&&s.round<.5){g.fillStyle='#fff';g.fillRect(256-w*.74,my-op*.4-cv*.5,w*1.48,15+op*.3)}g.fillStyle='#e8697a';g.beginPath();g.ellipse(256,my+op+cv+8,w*.62,op*.48,0,0,7);g.fill();g.restore();g.stroke()}
  if(L.mustache){g.fillStyle=L.brow||L.hair;g.beginPath();g.ellipse(214,326,52,18,-.18,0,7);g.ellipse(298,326,52,18,.18,0,7);g.fill()}
  this.t.needsUpdate=true}
}

function hair(h,L,W,H,D){const c=mat(L.hair||'#3a2418',.62),g=G();h.add(g);const add=(w,hh,d,x,y,z,r=.07,rz=0,rx=0)=>{const m=box(w,hh,d,c,x,y,z,r);m.rotation.z=rz;m.rotation.x=rx;g.add(m);return m};
 const T=H/2,s=L.style||'short',cap=()=>{add(W+.06,.17,D+.06,0,T-.02,-.005,.085);add(W+.05,H*.62,.12,0,.06,-D/2+.015,.06)};
 let swing=null;const sw=()=>{swing=G(0,T*.5,-D/2+.02);g.add(swing);return swing};
 if(s==='short'){cap();add(W+.05,.13,.1,0,T-.09,D/2,.05);add(.07,.2,D*.6,W/2,T-.16,-.06,.035);add(.07,.2,D*.6,-W/2,T-.16,-.06,.035)}
 if(s==='side'){cap();add(W*.72,.15,.12,-.07,T-.08,D/2+.005,.06,.16);add(.07,.24,D*.55,W/2,T-.17,-.05,.035);add(.07,.24,D*.55,-W/2,T-.17,-.05,.035)}
 if(s==='spiky'){cap();for(let i=0;i<7;i++){const a=(i/6-.5);add(.13,.22,.14,a*W*.95,T+.09-Math.abs(a)*.08,.1-(i%2)*.2,.03,-a*.9,.25-(i%2)*.4)}add(W*.9,.11,.09,0,T-.07,D/2,.04)}
 if(s==='curly'){cap();for(let i=0;i<16;i++){const a=i/16*6.283,q=(i%2)*.1;add(.19,.19,.19,Math.cos(a)*(W/2-.02),T-.02+q,Math.sin(a)*(D/2-.02),.09)}for(let i=0;i<5;i++)add(.2,.17,.2,(i-2)*.11,T+.1,(i%2)*.1-.05,.09)}
 if(s==='bob'){cap();add(W*.98,.15,.1,0,T-.09,D/2+.005,.05);for(const d of[-1,1])add(.1,H*.95,D*.8,d*(W/2+.015),-.04,-.05,.05);add(W+.08,H*.95,.13,0,-.04,-D/2,.06)}
 if(s==='long'||s==='pony'){cap();add(W*.8,.14,.1,.03,T-.08,D/2+.005,.05,-.1);for(const d of[-1,1])add(.08,H*.6,D*.5,d*(W/2+.01),.03,-.04,.04);const k=sw();if(s==='long'){const m=box(W+.06,.62,.13,c,0,-.36,0,.06);k.add(m)}else{k.position.y=T*.7;k.add(box(.16,.13,.16,L.tie||'#e8505b',0,-.02,-.06,.05));k.add(box(.2,.52,.18,c,0,-.32,-.13,.08))}}
 if(s==='buns'){cap();add(W*.9,.14,.1,0,T-.09,D/2+.005,.05);for(const d of[-1,1])add(.22,.22,.22,d*W*.42,T+.12,-.04,.1)}
 if(s==='bun'){cap();add(W*.9,.12,.09,0,T-.07,D/2,.05);add(.24,.22,.24,0,T+.14,-.08,.1)}
 if(s==='balding'){for(const d of[-1,1])add(.07,.2,D*.8,d*(W/2+.01),-.02,-.04,.035);add(W+.04,.22,.09,0,-.02,-D/2,.04)}
 const hc=L.hatcolor||'#d9443f',hat=L.hat;
 if(hat==='cap'){g.add(box(W+.09,.2,D+.09,hc,0,T+.05,0,.09));g.add(box(W*.8,.045,.26,hc,0,T-.02,D/2+.13,.02))}
 if(hat==='beanie'){g.add(box(W+.09,.25,D+.09,hc,0,T+.06,0,.11));g.add(box(W+.12,.09,D+.12,shade(hc,.8),0,T-.05,0,.04));g.add(box(.13,.13,.13,'#ffffff',0,T+.23,0,.06))}
 if(hat==='tophat'){g.add(box(W+.24,.05,D+.24,hc,0,T+.03,0,.02));g.add(box(W*.82,.42,D*.82,hc,0,T+.25,0,.04));g.add(box(W*.85,.08,D*.85,'#b8323a',0,T+.1,0,.02))}
 if(hat==='witch'){g.add(box(W+.3,.05,D+.3,hc,0,T+.03,0,.02));for(let i=0;i<4;i++){const m=box(W*(.8-i*.19),.17,D*(.8-i*.19),hc,i*i*.02,T+.12+i*.15,0,.03);g.add(m)}}
 if(hat==='crown'){const m=mat('#f5c542',.3,{metalness:.6});g.add(box(W*.9,.1,D*.9,m,0,T+.08,0,.02));for(let i=0;i<4;i++)g.add(box(.09,.12,.09,m,(i%2?1:-1)*W*.37,T+.17,(i<2?1:-1)*D*.37,.02))}
 if(hat==='chef'){g.add(box(W*.9,.14,D*.9,'#fff',0,T+.07,0,.04));g.add(box(W*1.02,.24,D*1.02,'#fff',0,T+.24,0,.11))}
 if(hat==='hood'){g.add(box(W+.14,H*.8,.2,hc,0,.12,-D/2+.02,.08));g.add(box(W+.14,.14,D+.1,hc,0,T+.05,-.03,.07))}
 return swing}

export class Actor{
 constructor(id,L){this.id=id;L={skin:'#f2c49b',hair:'#4a2d1c',top:'#e8505b',pants:'#38507a',shoes:'#2a2a33',...L};this.look=L;const R=this.root=G();
  const k=this.scale=L.scale||1;R.scale.setScalar(k);const wide=L.wide||1,skin=mat(L.skin,.6),top=mat(L.top,.8),pants=mat(L.pants,.8);
  const kind=L.kind||'person';this.kind=kind;
  this.hipY=kind==='blob'||kind==='ghost'?.12:kind==='lamp'?1.32:.6;
  const J=this.J={};J.hips=G(0,this.hipY,0);R.add(J.hips);J.spine=G(0,.02,0);J.hips.add(J.spine);
  const TW=.46*wide,TH=.5,TD=.29*Math.sqrt(wide);
  if(kind==='blob'){J.spine.add(box(.85*wide,.95,.7,L.fur||L.top,0,.45,0,.28));for(let i=0;i<14;i++){const a=i/14*6.283;J.spine.add(box(.16,.16,.16,shade(L.fur||L.top,.9),Math.cos(a)*.38*wide,.12,Math.sin(a)*.3,.06))}}
  else if(kind==='ghost'){const gm=new THREE.MeshStandardMaterial({color:L.top,transparent:true,opacity:.9,emissive:L.top,emissiveIntensity:.3});J.spine.add(box(.6,.8,.46,gm,0,.4,0,.2));for(let i=0;i<3;i++)J.spine.add(box(.19,.26,.3,gm,(i-1)*.195,.02-(i===1?.05:0),0,.09))}
  else if(kind==='lamp'){const pm=mat('#2f3440',.5,{metalness:.4});R.add(box(.1,1.7,.1,pm,0,.85,0,.03));R.add(box(.34,.14,.34,pm,0,.07,0,.04));J.spine.add(box(.22,.09,.22,pm,0,.33,0,.03))}
  else{J.spine.add(box(TW,TH,TD,top,0,TH/2,0,.08));J.hips.add(box(TW*.96,.16,TD*.98,pants,0,-.01,0,.06));
   if(L.shirt)J.spine.add(box(TW*.34,.2,.02,L.shirt,0,TH-.1,TD/2+.002,.01));
   if(L.zip)J.spine.add(box(.025,TH*.9,.012,L.zip,0,TH/2,TD/2+.004,.005));if(L.stripe)J.spine.add(box(TW+.012,.1,TD+.012,L.stripe,0,TH*.52,0,.05));
   if(L.apron){J.spine.add(box(TW*.8,TH*.86,.03,L.apron,0,TH*.4,TD/2+.008,.02));J.hips.add(box(TW*.86,.24,.03,L.apron,0,-.1,TD/2+.008,.02))}
   if(L.tie2){J.spine.add(box(.075,.28,.03,L.tie2,0,TH-.2,TD/2+.012,.02))}
   if(L.badge){const m=label(L.badge,'#ffffff','#22324a',256,96);const p=new THREE.Mesh(new THREE.PlaneGeometry(.19,.071),new THREE.MeshStandardMaterial({map:m,roughness:.5}));p.position.set(-.1,TH-.14,TD/2+.026);J.spine.add(p)}
   if(L.logo){const m=label(L.logo,'rgba(0,0,0,0)','#ffffff',256,128);const p=new THREE.Mesh(new THREE.PlaneGeometry(.3,.15),new THREE.MeshStandardMaterial({map:m,transparent:true}));p.position.set(0,TH*.55,TD/2+.02);J.spine.add(p)}
   if(L.scarf){J.spine.add(box(TW*.82,.11,TD+.1,L.scarf,0,TH-.005,.01,.05));J.spine.add(box(.11,.3,.05,L.scarf,.1,TH-.18,TD/2+.04,.02))}
   if(L.pack){J.spine.add(box(TW*.8,.4,.17,L.pack,0,TH*.5,-TD/2-.08,.06));for(const d of[-1,1])J.spine.add(box(.055,.34,.02,L.pack,d*.13,TH*.66,TD/2+.008,.01))}
   if(L.cape){this.cape=G(0,TH-.02,-TD/2-.02);this.cape.add(box(TW*1.1,.85,.03,L.cape,0,-.42,0,.015));J.spine.add(this.cape)}}
  // head
  const HW=.56,HH=.5,HD=.48;J.neck=G(0,kind==='blob'?.42:kind==='ghost'?.29:TH,0);J.spine.add(J.neck);J.head=G(0,kind==='person'?.255:.2,0);J.neck.add(J.head);
  if(kind==='person'||kind==='robot'){J.head.add(box(HW,HH,HD,kind==='robot'?mat(L.skin,.35,{metalness:.5}):skin,0,0,0,.13));if(kind==='person')for(const d of[-1,1])J.head.add(box(.06,.13,.1,skin,d*HW/2,-.02,-.01,.03));
   J.head.add(box(.2,.09,.18,shade(L.skin,.85),0,-HH/2-.02,0,.03));if(kind==='person')this.swing=hair(J.head,L,HW,HH,HD);
   if(kind==='robot'){J.head.add(box(.04,.16,.04,'#8a93a5',0,HH/2+.07,0,.01));J.head.add(box(.09,.09,.09,mat('#ff5555',.4,{emissive:'#ff2222',emissiveIntensity:1.5}),0,HH/2+.18,0,.045))}
   if(kind==='person'&&!L.nonose)J.head.add(box(.075,.06,.05,shade(L.skin,.93),0,-.055,HD/2+.012,.025))}
  if(kind==='lamp'){const pm=mat('#2f3440',.5,{metalness:.4}),gl=new THREE.MeshBasicMaterial({color:'#ffc052'});J.head.add(box(.54,.5,.46,gl,0,0,0,.08));J.head.add(box(.66,.07,.58,pm,0,.27,0,.03));J.head.add(box(.44,.09,.38,pm,0,.34,0,.03));J.head.add(box(.09,.1,.09,pm,0,.42,0,.03));J.head.add(box(.6,.06,.52,pm,0,-.26,0,.03));const li=this.light=new THREE.PointLight('#ffcf80',5,7,1.6);li.position.set(0,1.1,.9);R.add(li)}
  if(kind==='blob'&&!L.nohorns)for(const d of[-1,1]){const m=box(.11,.26,.11,'#f3e6c4',d*.26,.42,0,.04);m.rotation.z=-d*.35;J.head.add(m)}
  this.face=new Face(L);const fw=kind==='blob'?.62:kind==='ghost'?.46:.5,fz=kind==='blob'?.362:kind==='ghost'?.236:HD/2+.006;
  const fm=new THREE.Mesh(new THREE.PlaneGeometry(fw,fw*480/512),kind==='lamp'?new THREE.MeshBasicMaterial({map:this.face.t,transparent:true,polygonOffset:true,polygonOffsetFactor:-2}):new THREE.MeshStandardMaterial({map:this.face.t,transparent:true,roughness:.55,polygonOffset:true,polygonOffsetFactor:-2,...(L.glow||kind==='ghost'?{emissive:'#ffffff',emissiveMap:this.face.t,emissiveIntensity:.35}:{})}));fm.position.set(0,kind==='person'?-.012:0,fz);J.head.add(fm);
  if(L.glasses){const m=mat(L.glasses,.35);for(const d of[-1,1]){for(const [w,h,x,y] of[[.15,.02,0,.07],[.15,.02,0,-.07],[.02,.15,-.075,0],[.02,.15,.075,0]])J.head.add(box(w,h,.02,m,d*.102+x,.025+y,HD/2+.035,.008))}J.head.add(box(.06,.02,.02,m,0,.04,HD/2+.035,.008))}
  if(L.beard){J.head.add(box(HW*.82,.17,.1,L.beard,0,-HH/2+.03,HD/2-.02,.05))}
  // limbs
  const slim=L.sleeve==='short',arm=(d)=>{const S=G(d*(kind==='blob'?.46*wide:kind==='ghost'?.32:TW/2+.065),kind==='person'||kind==='robot'?TH-.07:kind==='ghost'?.3:.42,0);J.spine.add(S);const c=kind==='person'?top:mat(L.fur||L.top,.8);
   S.add(box(.15,.27,.16,c,0,-.1,0,.06));const E=G(0,-.225,0);S.add(E);E.add(box(.13,.22,.14,slim?skin:c,0,-.09,0,.055));const Hn=G(0,-.225,0);E.add(Hn);Hn.add(box(.135,.13,.135,kind==='person'?(L.gloves?mat(L.gloves):skin):c,0,-.02,0,.05));Hn.add(box(.05,.07,.05,kind==='person'?(L.gloves?mat(L.gloves):skin):c,-d*.075,-.005,.035,.02));return[S,E,Hn]};
  [J.lS,J.lE,J.lH]=arm(1);[J.rS,J.rE,J.rH]=arm(-1);if(kind==='lamp')J.lS.visible=J.rS.visible=false;
  if(kind==='person'||kind==='robot'){const leg=d=>{const T=G(d*.115*wide,-.05,0);J.hips.add(T);T.add(box(.185,.29,.2,pants,0,-.12,0,.06));const K=G(0,-.26,0);T.add(K);K.add(box(.17,.24,.18,L.shorts?skin:pants,0,-.1,0,.055));const F=G(0,-.235,0);K.add(F);F.add(box(.19,.11,.29,L.shoes,0,-.005,.045,.045));return[T,K,F]};[J.lT,J.lK,J.lF]=leg(1);[J.rT,J.rK,J.rF]=leg(-1)}
  if(kind==='blob')for(const d of[-1,1])R.add(box(.26,.14,.34,shade(L.fur||L.top,.7),d*.2,.07,.06,.06));
  const b=this.shadow=new THREE.Mesh(new THREE.PlaneGeometry(1.15,.95),new THREE.MeshBasicMaterial({map:blobTex(),transparent:true,depthWrite:false,opacity:.42}));b.rotation.x=-Math.PI/2;b.position.y=.012;R.add(b);
  this.headY=(this.hipY+TH+.3)*k;this.height=(this.hipY+TH+.55)*k;this.held={}}
 // state S = this actor's compiled tracks from the job
 pose(t,S,world){const J=this.J,s={};const P=S.keys;let a=P[0],b=P[0];for(let i=0;i<P.length;i++){if(P[i].t<=t){a=P[i];b=P[i+1]||P[i]}}
  let x=a.x,z=a.z,y=a.y||0,ry=a.ry||0,go=0,run=0,phase=0;
  if(b!==a&&b.move){const D=Math.hypot(b.x-a.x,b.z-a.z),T=b.t-a.t,q=clamp((t-a.t)/T),e=T>1?(()=>{const r=.18/T*1.4;return q<r?q*q/(2*r*(1-r)):q>1-r?1-(1-q)*(1-q)/(2*r*(1-r)):(q-r/2)/(1-r)})():smooth(q);x=lerp(a.x,b.x,e);z=lerp(a.z,b.z,e);y=lerp(a.y||0,b.y||0,e);
   if(D>.05){const sp=D/T,dir=b.back?Math.atan2(a.x-b.x,a.z-b.z):Math.atan2(b.x-a.x,b.z-a.z);go=Math.min(smooth((t-a.t)/.18),smooth((b.t-t)/.2));run=smooth((sp-2.1)/.9);phase=e*D/(run>.5?.95:.62)*Math.PI*(b.back?-1:1);
    const turn=(f,g,w)=>{let d=((g-f+Math.PI)%(6.28318)+6.28318)%6.28318-Math.PI;return f+d*w};ry=turn(a.ry||0,dir,smooth((t-a.t)/.25));if(b.ry!=null)ry=turn(ry,b.ry,smooth((t-b.t+.05)/.28));
   }else ry=a.ry}
  // turning on the spot
  for(const r of S.turns||[])if(t>=r.t){let d=((r.ry-ry+Math.PI)%(6.28318)+6.28318)%6.28318-Math.PI;ry+=d*smooth((t-r.t)/.32);if(t<r.t+.32)s.step=Math.sin((t-r.t)/.32*Math.PI)}
  this.root.position.set(x,y,z);this.root.rotation.y=ry;
  // base: breathing + weight shift
  const id=hash(this.id)*10,br=Math.sin((t+id)*1.9),p={hx:0,hy:0,hz:0,px:0,pz:0,sx:.012*br,sy:noise(t*.3+id,1)*.05,sz:noise(t*.35+id,2)*.025,nx:noise(t*.45+id,3)*.05,ny:noise(t*.4+id,4)*.1,nz:noise(t*.5+id,5)*.04,
   lx:.04+.03*br,lz:.09+.012*br,ly:0,le:-.18,rx:.04+.03*Math.sin((t+id)*1.9+.5),rz:.09,ry:0,re:-.18,lt:0,lk:0,rt:0,rk:0,lo:.02,ro:.02,lh:0,rh:0,up:0,sq:1};
  const add=(q,w)=>{for(const k in q)if(k in p)p[k]=lerp(p[k],q[k],w)};
  if(go>0){const c=Math.sin(phase),c2=Math.cos(phase),A=lerp(.55,.95,run);add({lt:-c*A,rt:c*A,lk:Math.max(0,c2)*lerp(.75,1.5,run)+.05,rk:Math.max(0,-c2)*lerp(.75,1.5,run)+.05,lx:c*lerp(.55,1,run),rx:-c*lerp(.55,1,run),le:lerp(-.35,-1.5,run),re:lerp(-.35,-1.5,run),sx:lerp(.05,.24,run),sy:c*.1,sz:c2*.02,up:Math.abs(c2)*lerp(.03,.075,run)-.02,ny:-c*.05,nx:-.03},go)}
  if(s.step){p.lt-=.3*s.step;p.lk+=.5*s.step;p.up+=.02*s.step}
  const face={brow:0,browY:0,open:1,pupil:1,curve:.1,cheek:0,tears:0,gx:0,gy:0,mw:0,mo:0,round:0};let emo='neutral',e0=EMO.neutral,te=-9;
  for(const e of S.emo||[])if(e.t<=t){e0=EMO[emo]||EMO.neutral;emo=e.e;te=e.t}
  const E=EMO[emo]||EMO.neutral,ew=smooth((t-te)/.16);[face.brow,face.browY,face.open,face.pupil,face.curve,face.cheek]=E.map((v,i)=>lerp(e0[i],v,ew));
  if(emo==='confused')face.oneBrow=1;if(emo==='smug')face.smirk=1;if(emo==='crying')face.tears=t*.9;if(emo==='dead')face.dead=1;
  // speech
  let talk=null;for(const l of S.speech||[])if(t>=l.t0&&t<l.t1)talk=l;
  if(talk){const u=t-talk.t0,A=at(talk.vis,u),i=talk.vis.indexOf(A),N=talk.vis[i+1]||A,m=VIS[A?A[1]:'X']||VIS.X,n=VIS[N?N[1]:'X']||VIS.X,w=N&&A?smooth(((u-A[0])/Math.max(.03,N[0]-A[0])-.55)/.45):0,loud=talk.loud||1;
   face.mw=lerp(m[0],n[0],w);face.mo=lerp(m[1],n[1],w)*loud;face.round=lerp(m[2],n[2],w);
   const bt=noise(u*1.7,talk.t0),b2=noise(u*2.3,talk.t0+3);p.nx+=.07*bt-.02;p.nz+=.05*b2;p.ny+=.06*noise(u*1.1,7);p.sy+=.05*b2;
   if(!(S.acts||[]).some(a=>t>=a.t0-.1&&t<=a.t1&&a.name!=='sit'&&a.name!=='nod'&&a.name!=='shake')&&!(this.holding&&this.holding(t))){const g=smooth(u/.3)*smooth((talk.t1-t)/.3)*(1-go*.8),k=Math.floor(u/1.5+talk.t0)%3,q=.5+.5*Math.sin(u*4.2);if(k===0)add({rx:-.55-.25*q,re:-1.25+.35*q,rz:.16,rh:-.2},g);else if(k===1)add({lx:-.5-.25*q,le:-1.2+.3*q,lz:.18,rx:-.35-.15*q,re:-1.0,rz:.18},g);else add({lx:-.55-.2*q,le:-1.3+.4*q,lz:.2},g)}}
  // gestures
  let sit=0;for(const m of S.acts||[]){const f=MOTIONS[m.name];if(!f)continue;const w=m.hold?smooth((t-m.t0)/.25)*(t>m.t1?0:1)*smooth((m.t1-t)/.25+(m.last?9:0)):env(t,m.t0,m.t1,Math.min(.2,(m.t1-m.t0)*.3),Math.min(.26,(m.t1-m.t0)*.35));if(w<=0)continue;const q=f(t-m.t0,m.t1-m.t0,p,face,m)||{};add(q,this.lively?punch(m,t,w):w);if(q.face)for(const k in q.face)face[k]=lerp(face[k]||0,q.face[k],w);if(m.name==='sit')sit=w}
  // look: eyes and head follow a target
  let look=null;for(const l of S.looks||[])if(l.t<=t)look=l;
  if(look&&look.at&&world){const q=world(look.at,t);if(q){const dx=q.x-x,dz=q.z-z,dy=q.y-(y+this.headY);let yaw=Math.atan2(dx,dz)-ry;yaw=((yaw+Math.PI)%6.28318+6.28318)%6.28318-Math.PI;const w=smooth((t-look.t)/.28),yy=clamp(yaw,-1,1);p.ny+=yy*.5*w*(1-Math.min(1,go*.5));p.nx+=clamp(-Math.atan2(dy,Math.hypot(dx,dz)),-.5,.6)*.7*w;face.gx+=clamp(yaw*1.1,-1,1)*.75*w;face.gy+=clamp(-dy*.6,-1,1)*w}}
  face.gx+=noise(t*.7+id,9)*.12;
  if(this.lively)liven(p,face,{t,talk,acts:S.acts||[],te,emo,go,phase,id,k:this.kind==='person'?1:.6});
  // blink
  const n=Math.floor((t+id)/2.9),bt=n*2.9-id+hash(n+this.id)*2.2,q=Math.abs(t-bt-.07)/.085;if(q<1&&emo!=='laughing'&&emo!=='dead')face.open*=1-(1-q*q)*.99;
  this.face.draw(face);
  J.hips.position.y=this.hipY+p.up;J.hips.rotation.set(p.hx,p.hy,p.hz);J.hips.position.x=p.px;J.hips.position.z=p.pz;J.spine.rotation.set(p.sx,p.sy,p.sz);J.neck.rotation.set(p.nx,p.ny,p.nz);J.spine.scale.set(2-p.sq,p.sq,2-p.sq);if(this.kind==='blob'||this.kind==='ghost'){J.spine.rotation.x+=p.nx*.35;J.spine.rotation.y+=p.ny;J.spine.rotation.z+=p.nz*.5;J.neck.rotation.set(0,0,0)}
  J.lS.rotation.set(p.lx,p.ly,p.lz);J.rS.rotation.set(p.rx,-p.ry,-p.rz);J.lE.rotation.x=p.le;J.rE.rotation.x=p.re;J.lH.rotation.x=p.lh;J.rH.rotation.x=p.rh;
  if(J.lT){J.lT.rotation.set(p.lt,0,p.lo);J.rT.rotation.set(p.rt,0,-p.ro);J.lK.rotation.x=p.lk;J.rK.rotation.x=p.rk;J.lF.rotation.x=clamp(-p.lt-p.lk,-.6,.5)*(go>0?.5:1);J.rF.rotation.x=clamp(-p.rt-p.rk,-.6,.5)*(go>0?.5:1);
   // plant the lower foot on the floor
   if(!p.noplant){const d=(a,k)=>.26*Math.cos(a)+.235*Math.cos(a+k);const drop=.495-Math.max(d(p.lt,p.lk),d(p.rt,p.rk));if(sit<=0)J.hips.position.y-=drop*(1-(p.air||0))}}
  if(this.kind==='ghost'){J.hips.position.y+=.18+.07*Math.sin(t*2+id)}
  if(this.swing){this.swing.rotation.x=.05+go*.22+run*go*.4+noise(t*1.3+id,6)*.06+Math.abs(p.up)*1.5;this.swing.rotation.z=noise(t*1.1+id,8)*.07-p.ny*.12}
  if(this.cape)this.cape.rotation.x=.12+go*.5+run*go*.6+noise(t*2+id,3)*.08;
  this.shadow.position.y=.012/this.scale-y/this.scale;this.shadow.material.opacity=.42*clamp(1-(p.up+y)*1.2,0,1);
  this.root.visible=t>=(S.in??-1)&&t<(S.out??1e9)}
}
export function label(text,bg,fg,w=512,h=256,font='Arial Black',edge=0){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.fillStyle=bg;g.fillRect(0,0,w,h);g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';const L=String(text).split('|');let s=h/L.length*.72;do{g.font=`${s}px "${font}"`;s-=2}while(Math.max(...L.map(l=>g.measureText(l).width))>w*.9&&s>8);L.forEach((l,i)=>{const y=h*(i+.5)/L.length+s*.06;if(edge){g.lineJoin='round';g.lineWidth=edge;g.strokeStyle='#1b1420';g.strokeText(l,w/2,y);g.lineWidth=edge*.55;g.strokeStyle='#ffffff';g.strokeText(l,w/2,y)}g.fillText(l,w/2,y)});const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
let bt;function blobTex(){if(!bt){const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d'),r=g.createRadialGradient(64,64,4,64,64,62);r.addColorStop(0,'rgba(0,0,0,1)');r.addColorStop(.5,'rgba(0,0,0,.55)');r.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=r;g.fillRect(0,0,128,128);bt=new THREE.CanvasTexture(c)}return bt}
