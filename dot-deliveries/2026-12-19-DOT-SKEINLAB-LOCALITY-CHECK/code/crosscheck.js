'use strict';
function audit(n){
let es=[],ei=Array.from({length:n},()=>[]);for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){ei[i][j]=ei[j][i]=es.length;es.push([i,j]);}
const bit=(i,j)=>1n<<BigInt(ei[i][j]);
let ts=[],ps=[], p=[0];function go(mask,vs){let a=p.at(-1);if(p.length===n){if(p[1]<a){ts.push(mask|bit(a,0));ps.push(p.slice());}return;}for(let j=1;j<n;j++)if(!(vs>>j&1)){p.push(j);go(mask|bit(a,j),vs|1<<j);p.pop();}}go(0n,1);
let f=ts[0], m=new Map(ts.map((t,i)=>[t,i])), out={n,tours:ts.length,above:0,mid:0,adj:0,open:0,faceHist:{},witness:[],counts:{}}; 
for(let j=1;j<ts.length;j++){let g=ts[j], d=f^g, u=f|g, c=f&g, deg=new Array(n).fill(0), par=deg.map((_,i)=>i), root=i=>par[i]==i?i:root(par[i]), h=0;
for(let k=0;k<es.length;k++)if(d>>BigInt(k)&1n){h++;let [a,b]=es[k];deg[a]++;deg[b]++;par[root(a)]=root(b);}
let cc=new Set(deg.map((z,i)=>z?root(i):-1).filter(i=>i>=0)).size, len=h+2*(cc-1), gap=len-(2*n-4);
if(gap<=0)continue;out.above++;out.counts[len]=(out.counts[len]??0)+1;
let num=0, mid=null, face=[]; for(let i=1;i<ts.length;i++){if(i===j)continue;let t=ts[i];if((t&c)!==c||(t&u)!==t)continue; num++;face.push(i);let ix=m.get(d^t);if(ix!==undefined&&ix!==0&&ix!==j)mid??=[i,ix];}
out.faceHist[num]=(out.faceHist[num]??0)+1;
if(mid){out.mid++;out.witness.push([j,...mid]);} else if(num===0){out.adj++;out.witness.push([j]);}else{out.open++;out.witness.push([j,0,...face]);}}
return out;}
const all=require('./midpoint-witnesses.json');
for(let n=4;n<=8;n++){if(JSON.stringify(audit(n))!==JSON.stringify(all[n-4])) throw Error('mismatch '+n); console.log('Full catalog scan agrees n='+n);}

