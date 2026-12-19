// Finite K6 certificate proposal and exact replay. See the accompanying verifier.

const E=Array.from({length:6},(_,a)=>Array.from({length:5-a},(_,i)=>''+a+(a+1+i))).flat();
const C=E.map(e=>['03','14','25'].includes(e)?0:['01','12','34','45'].includes(e)?1:['02','35'].includes(e)?2:10);
const tours=[];
function rec(p,left){
 if(!left.length) {if(p[1]>p[5])return; tours.push([p.join(''),p.map((v,i)=>[v,p[(i+1)%6]].sort().join('')).map(e=>E.indexOf(e))]);}
 else for(const v of left)rec([...p,v],left.filter(w=>w!==v));
}
rec([0],[1,2,3,4,5]);
const label=(c)=>{let min=Infinity,forced=E.map(()=>Infinity), winners=[];for(const [p,ix] of tours){const w=ix.reduce((a,i)=>a+c[i],0);if(w<min){min=w;winners=[];}if(w===min)winners.push(p);for(const i of ix)forced[i]=Math.min(forced[i],w);}return{min,forced,winners}};

function simplex(A,b,c) {
  const m=b.length,n=c.length,B=b.map((_,i)=>n+i),N=[...c.map((_,i)=>i),-1],D=A.map((a,i)=>[...a,-1,b[i]]);
  D.push([...c.map(x=>-x),0,0],[...c.map(()=>0),1,0]);
  const ep=1e-8;
  function pivot(r,s) {
    const inv=1/D[r][s];
    for(let i=0;i<m+2;i++)if(i!==r)for(let j=0;j<n+2;j++)if(j!==s)D[i][j]-=D[r][j]*D[i][s]*inv;
    for(let j=0;j<n+2;j++)if(j!==s) D[r][j]*=inv;
    for(let i=0;i<m+2;i++)if(i!==r) D[i][s]*=-inv;
    D[r][s]=inv;[B[r],N[s]]=[N[s],B[r]];
  }
  function run(p) {
    let k=p===1?m+1:m;
    for(let iter=0;iter<100000;iter++) {
      let s=-1,r=-1;
      for(let j=0;j<=n;j++)if(!(p===2&&N[j]===-1)&&D[k][j]<-ep&&(s<0||N[j]<N[s]))s=j;
      if(s<0)return true;
      for(let i=0;i<m;i++)if(D[i][s]>ep){
        const d=D[i][n+1]/D[i][s],dr=r<0?Infinity:D[r][n+1]/D[r][s];
        if(d<dr-ep||Math.abs(d-dr)<ep&&B[i]<B[r])r=i;
      }
      if(r<0)return false;pivot(r,s);
    }
    throw Error("pivot limit");
  }
  const r=b.indexOf(Math.min(...b));
  if(D[r][n+1]<-ep) {
    pivot(r,n);
    if(!run(1)||Math.abs(D[m+1][n+1])>ep)throw Error("infeasible");
    const ar=B.indexOf(-1);
    if(ar>=0){let s=N.findIndex((id,j)=>id>=0&&Math.abs(D[ar][j])>ep);if(s>=0)pivot(ar,s);}
  }
  if(!run(2))throw Error("unbounded");
  const x=c.map((_,i)=>{const r=B.indexOf(i);return r<0?0:D[r][n+1]});
  const y=b.map((_,i)=>{const j=N.indexOf(n+i);return j<0?0:D[m][j]});
  return {x,y};
}
function matrices(forced) {
  const A=[],b=[],names=[];
  function add(a,r,name){A.push(a);b.push(r);names.push(name);}
  for(let v=0;v<6;v++){
    const a=E.map(e=>e.includes(''+v)?1:0);
    add(a,2,'deg+'+v);add(a.map(x=>-x),-2,'deg-'+v);
  }
  for(let mask=1;mask<63;mask+=2)add(E.map(e=>-(((mask>>+e[0])^(mask>>+e[1]))&1)),-2,'cut'+mask);
  E.forEach((e,i)=>add(E.map((_,j)=>i===j?1:0),1,'ub'+e));
  if(forced>=0)add(E.map((_,i)=>i===forced?-1:0),-1,'forced'+E[forced]);
  return{A,b,names};
}
function verified(c,forced) {
  const {A,b,names}=matrices(forced),d=c.map(x=>-x),{x,y}=simplex(A,b,d);
  const close=(arr,k)=>arr.every(v=>Math.abs(v*k-Math.round(v*k))<1e-5);
  const den=Array.from({length:720},(_,i)=>i+1).find(k=>close(x,k)&&close(y,k));
  if(!den)throw Error("no common denominator");
  const p=x.map(v=>Math.round(v*den)),q=y.map(v=>Math.round(v*den));
  if (![...p,...q].every(Number.isSafeInteger))throw Error("unsafe");
  const X=p.map(BigInt),Y=q.map(BigInt),D=BigInt(den),Z=d.map(BigInt),R=b.map(BigInt),M=A.map(row=>row.map(BigInt));
  const dot=(a,b)=>a.reduce((r,v,i)=>r+v*b[i],0n);
  if(X.some(v=>v<0n)||Y.some(v=>v<0n)||M.some((row,r)=>dot(row,X)>R[r]*D)||X.some((_,j)=>dot(M.map(row=>row[j]),Y)<Z[j]*D)||dot(X,Z)!==dot(Y,R))throw Error("certificate rejection");
  return {value:[-Number(dot(X,Z)),den],primal:p,dual:q.flatMap((v,i)=>v?[[names[i],v]]:[])};
}
const start=Date.now(), rows=[];
for(let i=-1;i<E.length;i++)for(const delta of i===-1?[0]:[-1,1]) {
  if(i>=0&&C[i]+delta<0)continue;
  if(Date.now()-start>120000)throw Error("screen cap");
  const c=C.map((v,j)=>v+(i===j?delta:0));
  const sols=[];for(let forced=-1;forced<E.length;forced++){
    if(Date.now()-start>120000)throw Error("screen cap");
    sols.push(verified(c,forced));
  }
  const t=label(c);
  const misses=E.filter((e,j)=>{
    const [a,b]=sols[0].value,[f,g]=sols[j+1].value;
    return a*g===f*b && t.forced[j]>t.min;
  });
  const [a,b]=sols[0].value;
  rows.push({edge:E[i]??'base',delta,tour:t,lp:sols[0].value,lpTight:a===b*t.min,misses,certificates:sols});
}
const result={edges:E,costs:C,elapsed_ms:Date.now()-start,rows};

console.log(JSON.stringify(result,null,2));
