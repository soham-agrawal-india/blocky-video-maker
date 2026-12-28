export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,t)=>a+(b-a)*t;
export const smooth=t=>{t=clamp(t);return t*t*(3-2*t)}, easeOut=t=>1-Math.pow(1-clamp(t),3), easeIn=t=>Math.pow(clamp(t),3);
export const back=t=>{t=clamp(t);const c=1.7;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
export function hash(s){let h=2166136261;s=String(s);for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}h^=h>>>15;h=Math.imul(h,2246822507);h^=h>>>13;return (h>>>0)/4294967296}
export const rnd=seed=>{let s=Math.floor(hash(seed)*4294967296)>>>0;return()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}};
export const noise=(x,s=0)=>{const i=Math.floor(x),f=smooth(x-i);return lerp(hash(i+'n'+s),hash(i+1+'n'+s),f)*2-1};
// envelope: 0->1->0 over [a,b] with soft ends
export const env=(t,a,b,i=.22,o=.28)=>t<a||t>b?0:Math.min(smooth((t-a)/i),smooth((b-t)/o));
export const post=(u,b)=>fetch(u,{method:'POST',body:b});
// last entry of a sorted [[t,..]] list with time <= t
export function at(list,t){let a=0,b=list.length-1,r=null;while(a<=b){const m=(a+b)>>1;if(list[m][0]<=t){r=list[m];a=m+1}else b=m-1}return r}
