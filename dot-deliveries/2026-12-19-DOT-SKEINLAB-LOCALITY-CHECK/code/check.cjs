function run(n) {
  const E=[], id=Array.from({length:n},()=>Array(n).fill(-1));
  for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){id[i][j]=id[j][i]=E.length;E.push([i,j]);}
  const m=E.length, V=Array.from({length:n},(_,i)=>i);
  const T=V, S=[0,...V.filter(i=>i%2),...V.filter(i=>i>0&&i%2===0).reverse()];
  function edges(p) {return p.map((v,i)=>id[v][p[(i+1)%n]]);}
  const t=edges(T), s=edges(S), d=E.map((_,i)=>Number(t.includes(i))-Number(s.includes(i)));
  const dot=(a,b)=>a.reduce((sum,x,i)=>sum+BigInt(x)*BigInt(b[i]),0n);
  const r=E.map((_,i)=>256n**BigInt(i)), dr=dot(d,r), dd=dot(d,d);
  const q=r.map((x,i)=>dd*x-dr*BigInt(d[i]));
  const abs=x=>x<0n?-x:x;
  const Q=q.reduce((z,x)=>z>abs(x)?z:abs(x),0n);
  const L=2*n-6, A=BigInt(2*n+L+1)*(Q+1n);
  const c0=E.map(([i,j],e)=>t.includes(e)||s.includes(e)?j-i:10*n);
  const c=E.map((_,i)=>BigInt(L+1)*(A*BigInt(c0[i])+q[i]));
  const mark=id[1][2];
  const plus=c.map((x,i)=>i===mark?x-1n:x), minus=c.map((x,i)=>i===mark?x+1n:x);
  if(plus.some(x=>x<0n)||minus.some(x=>x<0n))throw Error("negative price");
  const atoms=new Map(), vec=E.map(()=>0), layer=[];
  let raw=0;
  function save() {
    raw++;
    const h=vec.find(x=>x);
    if(h===undefined)return;
    const v=h>0?vec.slice():vec.map(x=>-x);
    atoms.set(v.join(","),v);
  }
  function walk(root,last,k,stop) {
    const u=k%2===0?1:-1;
    if(k+1===stop){if(root!==last){const e=id[root][last];vec[e]+=u;save();vec[e]-=u;}return;}
    for(const v of V)if(v!==last){const e=id[v][last];vec[e]+=u;walk(root,v,k+1,stop);vec[e]-=u;}
  }
  for(let len=2;len<=L;len+=2){for(const root of V)walk(root,root,0,len);layer.push([len,raw,atoms.size]);}
  let margin=null, pos=0;
  for(const a of atoms.values()){
    const p=dot(a,plus),u=dot(a,minus);
    if(p===0n||u===0n||(p<0n)!==(u<0n))throw Error("sign mismatch");
    pos+=Number(p>0n);
    const min=abs(p)<abs(u)?abs(p):abs(u);
    if(margin===null||margin>min)margin=min;
  }
  let numTours=0, vals=[plus,minus].map(()=>({min:null,second:null,opts:[]}));
  function enumTours(p) {
    if(p.length<n){for(const v of V)if(!p.includes(v))enumTours([...p,v]);return;}
    if(p[1]>p[n-1])return;
    numTours++;
    for(let i=0;i<2;i++){
      const weights=[plus,minus][i];
      const value=p.reduce((sum,u,j)=>sum+weights[id[u][p[(j+1)%n]]],0n);
      let x=vals[i];
      if(x.min===null||value<x.min){x.second=x.min;x.min=value;x.opts=[p];}
      else if(x.min===value)x.opts.push(p);
      else if(x.second===null||value<x.second)x.second=value;
    }
  }
  enumTours([0]);
  const target=[t,s].map(a=>a.slice().sort((i,j)=>i-j).join(","));
  for(let i=0;i<2;i++){
    const {opts,min,second}=vals[i];
    if(opts.length!==1||edges(opts[0]).sort((a,b)=>a-b).join(",")!==target[i]||second-min!==1n)
      throw Error("tour optima mismatch");
  }
  return {n,L,edges:E,layer,canonicalPositive:pos,minimumAbsoluteDot:margin,numTours,plus,minus,values:vals};
}
for(const n of [5,6,7])console.log(JSON.stringify(run(n),(_,x)=>typeof x==="bigint"?x.toString():x));
