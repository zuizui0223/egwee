#!/usr/bin/env node
// FA02 frozen exact route-order comparison.
function runFA02(prior){
 const C=6,R=4,p=.65,eps=1e-10;
 const X=[];for(let a=0;a<=C;a++)for(let b=a;b<=C;b++)for(let c=b;c<=C;c++)for(let d=c;d<=C;d++)X.push([a,b,c,d]);
 const N=X.length, IX=new Map(X.map((x,i)=>[x.join(","),i]));
 const ordered=[];for(let a=0;a<=C;a++)for(let b=0;b<=C;b++)for(let c=0;c<=C;c++)for(let d=0;d<=C;d++){let x=[a,b,c,d];ordered.push([x,IX.get([...x].sort((u,v)=>u-v).join(","))]);}
 const K=X.map(x=>x.reduce((a,b)=>a+b,0)),B=X.map(x=>x.filter(v=>v>=2).length);
 const hi=B.map(v=>+(v>=3)),dead=K.map(v=>+(v<=1)),alive=K.map(v=>+(v>0)),viable=K.map(v=>+(v>=2));
 const index={H:IX.get("2,2,2,2"),L:IX.get("0,1,1,6"),T:IX.get("0,0,1,1"),F:IX.get("1,1,1,1")};
 const assert=(b,msg)=>{if(!b)throw Error(msg)};
 assert(N===210&&ordered.length===2401,"state count");
 const sum=x=>x.reduce((a,b)=>a+b,0);
 const dot=(x,y)=>x.reduce((a,b,i)=>a+b*y[i],0);
 const choose=(n,k)=>{let z=1;for(let j=1;j<=k;j++)z=z*(n-j+1)/j;return z};
 let rowError=0,meanError=0,massError=0,exchangeError=0,benchmarkError=0,benchmarkChecks=0,overlapError=0;
 function supply(x,c,m){const k=sum(x);return x.map(n=>n===0?0:n*(1-Math.pow(1-c,n-1)*Math.pow(1-c*m,k-n)))}
 function survival(rho){
  const tab=[];for(let n=0;n<=C;n++){const z=new Float64Array(C+1);for(let k=0;k<=n;k++){
   let q=choose(n,k);
   if(rho===0)q*=Math.pow(p,k)*Math.pow(1-p,n-k);
   else {const a=p*(1/rho-1),b=(1-p)*(1/rho-1);for(let j=0;j<k;j++)q*=a+j;for(let j=0;j<n-k;j++)q*=b+j;for(let j=0;j<n;j++)q/=a+b+j;}
   z[k]=q;
  }assert(Math.abs(sum(z)-1)<eps&&Math.abs(dot(z,Array.from({length:7},(_,k)=>k))-n*p)<eps,"survival table");tab.push(z);}return tab;
 }
 function row(x,c,m,d,tab){
  const f=supply(x,c,m),mean=sum(f)/4;
  const q=f.map(z=>-Math.expm1(-R*((1-d)*z+d*mean)/C));
  const prob=q.map(a=>{const v=new Float64Array(7);for(let n=0;n<=C;n++){const t=choose(C,n)*Math.pow(a,n)*Math.pow(1-a,C-n);for(let k=0;k<=n;k++)v[k]+=t*tab[n][k]}return v});
  const t=new Float64Array(N);for(const [z,j] of ordered)t[j]+=prob[0][z[0]]*prob[1][z[1]]*prob[2][z[2]]*prob[3][z[3]];
  rowError=Math.max(rowError,Math.abs(sum(t)-1));meanError=Math.max(meanError,Math.abs(dot(t,K)-C*p*sum(q)));
  assert(t.every(v=>v>=0)&&rowError<eps&&meanError<eps,"row mass or mean");
  if(sum(x)<=1||(m===0&&x.every(n=>n<=1)))assert(Math.abs(t[0]-1)<eps,"sterile");
  return t;
 }
 function kernel(c,m,d,rho){const tab=survival(rho),T=X.map(x=>row(x,c,m,d,tab));for(const x of [[0,1,3,5],[0,1,1,6]]){const a=T[IX.get(x.join(","))],b=row([...x].reverse(),c,m,d,tab);exchangeError=Math.max(exchangeError,...a.map((v,i)=>Math.abs(v-b[i])))}assert(exchangeError<eps,"exchangeability");return T}
 function backward(T,g){return Float64Array.from(T,t=>dot(t,g))}
 function forward(v,T){const z=new Float64Array(N);for(let i=0;i<N;i++)if(v[i]>0)for(let j=0;j<N;j++)z[j]+=v[i]*T[i][j];massError=Math.max(massError,Math.abs(sum(z)-1));assert(massError<eps&&z.every(a=>a>=0),"forward mass");return z}
 function values(T,horizon){
  let u=Float64Array.from(hi),z=Float64Array.from(dead),a=Float64Array.from(alive),old=Float64Array.from(hi);
  const r={0:{u,z,a,old}};
  for(let t=1;t<=horizon;t++){
   const nu=backward(T,u),nz=backward(T,z),na=backward(T,a),no=backward(T,old);
   for(let i=0;i<N;i++){
    if(hi[i]){nu[i]=1;nz[i]=0;no[i]=1}
    if(dead[i]){nu[i]=0;nz[i]=1}
    if(B[i]===0)no[i]=0;
    assert(nu[i]>=u[i]-eps&&nz[i]>=z[i]-eps&&nu[i]+nz[i]<=1+eps&&nu[i]>=no[i]-eps,"first passage");
   }
   u=nu;z=nz;a=na;old=no;r[t]={u,z,a,old};
  }return r;
 }
 const delta=i=>{const v=new Float64Array(N);v[i]=1;return v};
 const tv=(a,b)=>a.reduce((s,v,i)=>s+Math.abs(v-b[i]),0)/2;
 function census(v,u){const q=Array(25).fill(0),r=Array(25).fill(0);for(let i=0;i<N;i++){q[K[i]]+=v[i];r[K[i]]+=v[i]*u[i]}return {q,r}}
 function decompose(a,b,u){
  const A=census(a,u),Z=census(b,u);
  let shared=0,residual=0,overlap=0,viableOverlap=0;
  const rows=[];
  for(let k=0;k<=24;k++){
   const pa=A.q[k],pb=Z.q[k],va=pa>0?A.r[k]/pa:0,vb=pb>0?Z.r[k]/pb:0,w=Math.min(pa,pb);
   const g=w*(va-vb),h=(pa-w)*va-(pb-w)*vb;
   shared+=g;residual+=h;overlap+=w;if(k>=2)viableOverlap+=w;
   rows.push({k,pa,pb,va:pa>0?va:null,vb:pb>0?vb:null,w,shared:g,residual:h});
  }
  const diff=dot(a,u)-dot(b,u);overlapError=Math.max(overlapError,Math.abs(diff-shared-residual));assert(overlapError<eps,"overlap identity");
  return {difference:diff,shared_census_component:shared,unmatched_census_component:residual,overlap_mass:overlap,viable_overlap_mass:viableOverlap,normalized_shared_viable_contrast:viableOverlap>0?shared/viableOverlap:null,by_census:rows}
 }
 function stats(v,c){return {expected_N:dot(v,K),expected_B:dot(v,B),nonextinct:dot(v,alive),viable:dot(v,viable),target:dot(v,hi),expected_open_mating_supply:dot(v,X.map(x=>sum(supply(x,c,.1))))}}
 function trace(start,seq,T,c,restore){
  let v=delta(index[start]);const snapshots=[{t:0,...stats(v,c)}];
  for(let t=0;t<seq.length;t++){v=forward(v,T[seq[t]]);if([3,6,8].includes(t+1))snapshots.push({t:t+1,...stats(v,c)})}
  const v8=v,at8=stats(v8,c),recovery=dot(v8,restore.u),failure=dot(v8,restore.z);
  for(let t=1;t<=10;t++)v=forward(v,T.O);
  const at18=stats(v,c);
  assert(Math.abs(dot(v8,restore.a)-at18.nonextinct)<eps&&recovery+failure<=1+eps&&recovery>=at8.target-eps,"restoration accounting");
  return {snapshots,at8,at18,first_target_after_open:recovery,already_target:at8.target,new_first_target:recovery-at8.target,competing_failure:failure,unresolved:1-recovery-failure,distribution8:Array.from(v8),distribution18:Array.from(v)}
 }
 const cases=[],benchmark=[];
 for(const c of [.5,1])for(const rho of [0,.5]){
  const T={};for(const [name,m,d] of [["O",.1,.75],["P",.1,0],["S",0,.75],["Z",0,0]])T[name]=kernel(c,m,d,rho);
  if(c===.5&&rho===0){
   for(const cell of prior.factorial){
    const label=cell.m===0?(cell.d===0?"Z":"S"):(cell.d===0?"P":"O");const v=values(T[label],20);
    for(const t of [1,5,20])for(const [start,key] of [["T","two_singletons"],["F","four_singletons"]]){
     const i=index[start],a=cell.trace[String(t)][key],s={recovery:v[t].u[i],old_boundary_recovery:v[t].old[i],true_terminal_failure:v[t].z[i],nonextinct:v[t].a[i]};
     for(const k of Object.keys(s)){benchmarkChecks++;benchmarkError=Math.max(benchmarkError,Math.abs(s[k]-a[k]));assert(Math.abs(s[k]-a[k])<eps,"FA01 benchmark "+k);}
     benchmark.push({label,t,start,...s});
    }
   }
  }
  const restore=values(T.O,10)[10];
  for(const [design,seqA,seqB] of [["balanced_swap","SSSPPPZZ","PPPSSSZZ"],["permanent_sequential","SSSZZZZZ","PPPZZZZZ"]])for(const start of ["H","L","T"]){
   const a=trace(start,seqA,T,c,restore),b=trace(start,seqB,T,c,restore),dec=decompose(a.distribution8,b.distribution8,restore.u);
   if(start==="T")assert(a.first_target_after_open===0&&b.first_target_after_open>0,"structural ordering counterexample");
   cases.push({design,c,rho,start,history_A:seqA,history_B:seqB,A:a,B:b,tv8:tv(a.distribution8,b.distribution8),tv18:tv(a.distribution18,b.distribution18),delta_recovery:a.first_target_after_open-b.first_target_after_open,delta_expected_N8:a.at8.expected_N-b.at8.expected_N,delta_target18:a.at18.target-b.at18.target,decomposition:dec});
  }
 }
 assert(benchmarkChecks===96&&cases.length===24,"complete comparisons");
 const compact=cases.map(x=>({design:x.design,c:x.c,rho:x.rho,start:x.start,A_recovery:x.A.first_target_after_open,B_recovery:x.B.first_target_after_open,delta_recovery:x.delta_recovery,A_N8:x.A.at8.expected_N,B_N8:x.B.at8.expected_N,A_nonextinct8:x.A.at8.nonextinct,B_nonextinct8:x.B.at8.nonextinct,A_already:x.A.already_target,B_already:x.B.already_target,A_new:x.A.new_first_target,B_new:x.B.new_first_target,A_target18:x.A.at18.target,B_target18:x.B.at18.target,tv8:x.tv8,tv18:x.tv18,shared:x.decomposition.shared_census_component,unmatched:x.decomposition.unmatched_census_component,overlap:x.decomposition.overlap_mass,viable_overlap:x.decomposition.viable_overlap_mass,shared_viable_contrast:x.decomposition.normalized_shared_viable_contrast}));
 return {status:"FA02_EXACT_ORDER_TEST_COMPLETE",hypothetical_not_fitted:true,independent_field_validation:false,prior_receipt_blob:"c1c3797e15a53d6466732622caf9c4b41ed30c00",states:N,ordered_states:ordered.length,checks:{rowError,meanError,massError,exchangeError,benchmarkError,benchmarkChecks,overlapError},definitions:{O:[.1,.75],P:[.1,0],S:[0,.75],Z:[0,0],first_target_horizon:[8,18],starts:{H:[2,2,2,2],L:[0,1,1,6],T:[0,0,1,1]}},state_order:X,benchmark,compact,cases};
}
if(typeof require!=="undefined"&&require.main===module){const fs=require("fs"),path=require("path");const prior=JSON.parse(fs.readFileSync(path.join(__dirname,"FA01_EXECUTED_POLLEN_OFFSPRING_ROUTE_20261209.json"),"utf8"));console.log(JSON.stringify(runFA02(prior),null,2));}
