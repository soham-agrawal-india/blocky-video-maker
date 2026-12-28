// Camera shots. Each gives position, look point and lens for a time u (0..1) inside the shot. Vertical and wide films share them.
import * as THREE from 'three';
import {lerp,smooth,easeOut,noise,clamp} from './util.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
// A = subject {x,y (eye height),z,ry,k (size)}, Bp = the other person
export function shot(name,A,Bp,u,t,tall,s){
 const k=A.k,sd=s.side||1,q=smooth(u),f=V(Math.sin(A.ry),0,Math.cos(A.ry));
 // mostly front of the subject, never further round than about 50 degrees from the open side of the set
 let yaw=Math.atan2(f.x,f.z);yaw=clamp(yaw,-1.25,1.25)*.82;const dir=a=>V(Math.sin(a),0,Math.cos(a));const eye=V(A.x,A.y,A.z);
 // frame size: how much of the world fits across a tall frame / down a wide frame, in units of the person's size
 const near=(size,fov,a,h,drop,film)=>{const tn=2*Math.tan(fov*Math.PI/360),d=(tall?size/(tn*.5625):(film||size*1.12)/tn)*k+.12;const p=eye.clone().addScaledVector(dir(yaw+a),d);p.y=A.y+h*k*(d/2.5);return{p,l:eye.clone().add(V(0,-drop*k,0)),fov}};
 let r;
 switch(name){
  case'extreme':r=near(.66,38,.1*sd,.02,.03,.62);r.p.lerp(r.l,.06*q);break;
  case'close':r=near(1.0,40,.28*sd,.04,.13,1.05);r.p.lerp(r.l,.07*q);break;
  case'medium':r=near(1.42,42,.32*sd,.1,.3,1.6);r.p.addScaledVector(dir(yaw+1.57),.16*(u-.5)*sd);break;
  case'full':r=near(1.95,44,.25*sd,.08,.55,2.35);r.p.addScaledVector(dir(yaw+1.57),.3*(u-.5)*sd);break;
  case'low':r=near(1.25,46,.22*sd,-.42,.14,1.4);r.p.y=Math.max(.28,r.p.y-.05*q);break;
  case'high':r=near(1.6,44,.2*sd,.95,.35,1.9);break;
  case'push':r=near(lerp(1.75,.86,q),42,.22*sd,.06,lerp(.42,.1,q),lerp(1.9,.95,q));break;
  case'pull':r=near(lerp(.8,1.85,q),42,.22*sd,.08,lerp(.08,.45,q),lerp(.9,2.0,q));break;
  case'orbit':r=near(1.5,44,lerp(-.75,.75,q)*sd,.14,.32,1.7);break;
  case'reveal':r=near(1.45,44,.2,lerp(-.7,.1,q),.3,1.6);r.p.y=Math.max(.2,r.p.y);break;
  case'dutch':r=near(1.1,44,.3*sd,-.1,.14,1.25);r.roll=.2*sd;break;
  case'zoompunch':{const e=easeOut(u*5);r=near(lerp(1.5,.74,e),40,.1*sd,.03,lerp(.3,.05,e),lerp(1.6,.8,e));break}
  case'track':r=near(1.7,44,.75*sd,.08,.45,2.0);break;
  case'behind':{const p=eye.clone().addScaledVector(f,-1.7*k).add(V(.45*sd*k,.35*k,0));r={p,l:eye.clone().addScaledVector(f,2.2).add(V(0,-.35*k,0)),fov:46};break}
  case'ots':if(Bp){const a=V(A.x,A.y,A.z),b=V(Bp.x,Bp.y,Bp.z),d=a.clone().sub(b);d.y=0;const L=Math.max(.4,d.length());d.normalize();const side=V(d.z,0,-d.x).multiplyScalar(d.z*0+ (V(d.z,0,-d.x).z>=0?1:-1));const p=b.clone().addScaledVector(d,-1.15*Bp.k).addScaledVector(side,tall?.5*Bp.k:.7*Bp.k);p.y=Math.max(a.y,b.y)+.22*Bp.k;const ratio=Bp.k/A.k;if(p.z-a.z<.3*p.distanceTo(a)||ratio>2.2||ratio<.45){r=near(1.05,40,.28*sd,.04,.13,1.1);break}r={p,l:a.clone().add(V(0,-.24*k,0)),fov:tall?46:36};break}
   r=near(1.35,42,.3*sd,.08,.28,1.5);break;
  case'pov':if(Bp){r={p:V(Bp.x,Bp.y,Bp.z),l:eye.clone().add(V(0,-.12*k,0)),fov:46};break}
  case'two':if(Bp){const m=V((A.x+Bp.x)/2,(A.y+Bp.y)/2,(A.z+Bp.z)/2),w=Math.max(.9,Math.hypot(A.x-Bp.x,A.z-Bp.z))+.95*Math.max(k,Bp.k),fov=40,d=tall?w/(2*Math.tan(fov*Math.PI/360)*.5625)*.98:Math.max(2.5,w/(2*Math.tan(fov*Math.PI/360)*1.4));const p=m.clone().add(V(.35*sd+.25*(u-.5),.16,d*lerp(1.03,.95,q)));r={p,l:m.clone().add(V(0,-.42*Math.max(k,Bp.k),0)),fov};break}
   r=near(1.7,42,.2*sd,.1,.42,1.9);break;
  case'eyes':r=near(.58,36,.05*sd,.0,.02,.5);r.l.y+=.02*k;r.p.lerp(r.l,.05*q);break;
  case'hero':r=near(1.9,48,.12*sd,-.62,.2,2.1);r.p.y=Math.max(.2,r.p.y+.12*q);r.p.lerp(r.l,.12*q);break;
  case'circle':r=near(1.55,44,lerp(-1.25,1.25,q)*sd,.12,.3,1.75);break;
  case'crane':r=near(lerp(2.3,1.25,q),46,.25*sd,lerp(1.25,.06,q),lerp(.55,.2,q),lerp(2.8,1.35,q));break;
  case'drop':r=near(1.35,46,.2*sd,lerp(.9,-.35,q),.2,1.5);break;
  case'sidewalk':r=near(1.8,42,1.15*sd,.04,.45,2.1);break;
  case'spinout':{const e=easeOut(u*1.6);r=near(lerp(.75,1.7,e),44,lerp(1.1,.2,e)*sd,.08,lerp(.05,.4,e),lerp(.85,1.8,e));r.roll=(1-e)*.35*sd;break}
  case'top':r={p:V(A.x+.3,A.y+3.1*k,A.z+1.6),l:V(A.x,A.y-.8*k,A.z),fov:46};break;
  case'wide':default:{const cx=Bp?(A.x+Bp.x)/2:A.x*.6;r={p:V(cx+lerp(.9,.35,q)*sd,1.7,A.z+(tall?4.9:4.4)-.4*q),l:V(cx*.9,tall?1.25:1.1,A.z-.5),fov:tall?46:46}}
 }
 // hand-held life
 const h=s.shake||0;r.p.x+=noise(t*.55,11)*.022+noise(t*14,21)*.05*h;r.p.y+=noise(t*.5,12)*.016+noise(t*15,22)*.05*h;r.l.x+=noise(t*13,23)*.06*h;r.roll=(r.roll||0)+noise(t*12,24)*.02*h;
 return r}
