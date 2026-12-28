import {back} from './util.js';
const cache=new Map();
function wrap(g,text,max){const L=[];let c='';for(const w of text.split(' ')){const t=(c+' '+w).trim();if(c&&g.measureText(t).width>max){L.push(c);c=w}else c=t}L.push(c);
  if(L.length===2){const ws=text.split(' ');let b=1e9,r=L;for(let i=1;i<ws.length;i++){const p=[ws.slice(0,i).join(' '),ws.slice(i).join(' ')],d=Math.abs(g.measureText(p[0]).width-g.measureText(p[1]).width);if(d<b){b=d;r=p}}return r}return L}
// Shorts: big centred words with the speaker's name; films: one or two lines at the bottom
export function drawCaption(g,cues,t,W,H,kind){
  const c=cues.find(c=>t>=c.s&&t<c.e); if(!c)return;
  g.save();g.textAlign='center';g.textBaseline='alphabetic';g.lineJoin='round';
  if(kind==='short'){
    const text=c.text.toUpperCase(),S=W/1080;let size=104*S,L;
    for(;;){g.font=`${size}px "Arial Black"`;L=wrap(g,text,W-130*S);if((L.length<=2&&Math.max(...L.map(l=>g.measureText(l).width))<=W-130*S)||size<=60*S)break;size-=6*S}
    const lh=size*1.12,y0=H*.655-(L.length-1)*lh/2,pop=.86+.14*back((t-c.s)/.13);
    g.translate(W/2,y0);g.scale(pop,pop);g.translate(-W/2,-y0);
    if(c.who){g.font=`${58*S}px "Arial Black"`;g.lineWidth=16*S;g.strokeStyle='#000';g.fillStyle=c.color||'#ffd640';const y=y0-size*.98;g.strokeText(c.who.toUpperCase().replace(/\s*\d+$/,'')+':',W/2,y);g.fillText(c.who.toUpperCase().replace(/\s*\d+$/,'')+':',W/2,y);g.font=`${size}px "Arial Black"`}
    g.lineWidth=22*S;g.strokeStyle='#000';g.fillStyle=c.gold?'#ffd640':'#fff';
    L.forEach((l,i)=>{g.strokeText(l,W/2,y0+i*lh);g.fillText(l,W/2,y0+i*lh)});
  }else{
    const size=Math.round(W/40);g.font=`bold ${size}px Arial`;const L=wrap(g,c.text,W*.78),lh=size*1.28;
    g.lineWidth=Math.max(6,size/5);g.strokeStyle='#000';g.fillStyle='#fff';
    L.forEach((l,i)=>{const y=H-size*1.35-(L.length-1-i)*lh;g.strokeText(l,W/2,y);g.fillText(l,W/2,y)});
  }
  g.restore();
}
export function titleCard(g,text,sub,a,W,H){ if(a<=0)return; g.save();g.globalAlpha=a;g.textAlign='center';g.lineJoin='round';const s=Math.min(W*.1,H*.12);g.font=`${s}px "Arial Black"`;
  const L=wrap(g,text.toUpperCase(),W*.86);g.lineWidth=s*.22;g.strokeStyle='#000';g.fillStyle='#ffd640';L.forEach((l,i)=>{const y=H*(W<H?.2:.44)+i*s*1.1;g.strokeText(l,W/2,y);g.fillText(l,W/2,y)});
  if(sub){g.font=`bold ${s*.42}px Arial`;g.fillStyle='#fff';g.lineWidth=s*.12;const y=H*(W<H?.2:.44)+L.length*s*1.1-s*.3;g.strokeText(sub,W/2,y);g.fillText(sub,W/2,y)}g.restore()}
