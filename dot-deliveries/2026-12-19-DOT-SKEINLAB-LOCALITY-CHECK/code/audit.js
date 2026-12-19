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
let num=0, mid=null, face=[]; let adj=es.map(()=>0).slice(0,n);for(let k=0;k<es.length;k++)if(u>>BigInt(k)&1n){let [a,b]=es[k];adj[a]|=1<<b;adj[b]|=1<<a;}
function rec(a,vs,t,first){if(vs===(1<<n)-1){if(first<a&&(adj[a]&1)){t|=bit(a,0);if((t&c)===c){let i=m.get(t);if(i===undefined)throw Error('tour absent');if(i!==0&&i!==j){num++;face.push(i);let ix=m.get(d^t);if(ix!==undefined&&ix!==0&&ix!==j){if((ts[ix]&c)!==c||(ts[ix]&u)!==ts[ix]||((ts[i]&ts[ix])!==c)||((ts[i]|ts[ix])!==u))throw Error('bad midpoint');mid??=[i,ix];}}}}return;}
let q=adj[a]&~vs; while(q){let z=q&-q;q^=z;let b=31-Math.clz32(z);rec(b,vs|z,t|bit(a,b),first||b);}}
rec(0,1,0n,0);
out.faceHist[num]=(out.faceHist[num]??0)+1;
if(mid){out.mid++;out.witness.push([j,...mid]);} else if(num===0){out.adj++;out.witness.push([j]);}else{out.open++;out.witness.push([j,0,...face]);}}
return out;}
const result=[];
for(let n=4;n<=10;n++){
  const a=audit(n);
  const expected=[3,12,60,360,2520,20160,181440][n-4];
  if(a.tours!==expected || a.above!==a.mid || a.open!==0 || a.adj!==0) throw Error('incomplete at '+n);
  result.push(a);
}
const fs=require('node:fs');
fs.writeFileSync('midpoint-witnesses.json',JSON.stringify(result)+'\n');
for (const {witness,...summary} of result) console.log(JSON.stringify(summary));

