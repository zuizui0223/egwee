#!/usr/bin/env node
// FA01 exact finite-state structural intervention; frozen before execution.
function runFA01(prior) {
  const C=6,R=4,N=784,eps=1e-10;
  const comb=[1,6,15,20,15,6,1];
  const choose=(n,k)=>{let z=1;for(let j=1;j<=k;j++)z=z*(n-j+1)/j;return z};
  const pairs=[];for(let a=0;a<=6;a++)for(let b=a;b<=6;b++)pairs.push([a,b]);
  const X=[];for(const a of pairs)for(const b of pairs)X.push([...a,...b]);
  const ix=new Map(X.map((x,i)=>[x.join(","),i]));
  const total=X.map(x=>x.reduce((a,b)=>a+b,0)),B=X.map(x=>x.filter(a=>a>=2).length);
  const H=ix.get("0,1,1,6"), S2=ix.get("0,1,0,1"),S4=ix.get("1,1,1,1");
  const profiles=[[.45,.45,.45,.45],[.45,.45,.85,.85],[.85,.85,.45,.45],[.85,.85,.85,.85]];
  let rowErr=0,meanErr=0,benchmarkErr=0,benchmarkChecks=0,oldEqualityErr=0,minimumMonotone=0,minimumNaiveGap=0,checks=0;
  const assert=(b,msg)=>{if(!b)throw new Error(msg)};
  function supply(x,c,m){
    const K=x.reduce((a,b)=>a+b,0);
    return x.map(n=>n===0?0:n*(1-Math.pow(1-c,n-1)*Math.pow(1-c*m,K-n)));
  }
  for(let i=0;i<N;i++)for(const c of [.5,1]){
    const a=supply(X[i],c,0), z=supply(X[i],c,.1), all=supply(X[i],c,1);
    assert(a.every((v,j)=>Math.abs(v-(X[i][j]>1?X[i][j]*(1-Math.pow(1-c,X[i][j]-1)):0))<eps),"m0 supply");
    assert((z.reduce((a,b)=>a+b,0)>0)===(total[i]>=2),"true sterile states");
    assert(Math.abs(all.reduce((a,b)=>a+b,0)-(total[i]>0?total[i]*(1-Math.pow(1-c,total[i]-1)):0))<eps,"m1 invariance");
  }
  function stab(p,rho) {
    const t=[];for(let n=0;n<=6;n++){const a=new Float64Array(7);for(let k=0;k<=n;k++){
      let v=choose(n,k);if(rho===0){v*=Math.pow(p,k)*Math.pow(1-p,n-k)}
      else {const al=p*(1/rho-1),be=(1-p)*(1/rho-1);for(let j=0;j<k;j++)v*=al+j;for(let j=0;j<n-k;j++)v*=be+j;for(let j=0;j<n;j++)v/=al+be+j}
      a[k]=v;
    }assert(Math.abs(a.reduce((a,b)=>a+b,0)-1)<eps,"survival table mass");t.push(a)}return t;
  }
  function local(q,t){
    const a=new Float64Array(7);
    for(let n=0;n<=6;n++){let v=comb[n]*Math.pow(q,n)*Math.pow(1-q,6-n);for(let k=0;k<=n;k++)a[k]+=v*t[n][k]}
    return a;
  }
  function pair(a,b){
    return pairs.map(([u,v])=>a[u]*b[v]+(u!==v?a[v]*b[u]:0));
  }
  function matrix(beta,c,d,rho,m,p){
    const W=Array.from({length:4},(_,i)=>Array.from({length:4},(_,j)=>(i===j?1-d:0)+d*(beta/4+(Math.floor(i/2)===Math.floor(j/2)?(1-beta)/2:0))));
    const tab=p.map(z=>stab(z,rho));
    const T=new Float64Array(N*N);
    for(let i=0;i<N;i++){
      const f=supply(X[i],c,m);
      const q=W.map(w=>-Math.expm1(-R*w.reduce((a,v,j)=>a+v*f[j],0)/C));
      const ps=q.map((v,j)=>local(v,tab[j]));
      const a=pair(ps[0],ps[1]),b=pair(ps[2],ps[3]);
      let mass=0,mu=0,k=i*N;
      for(let u=0;u<28;u++)for(let v=0;v<28;v++){const x=a[u]*b[v];assert(x>=0,"negative prob");T[k]=x;mass+=x;mu+=x*total[k-i*N];k++}
      rowErr=Math.max(rowErr,Math.abs(mass-1));meanErr=Math.max(meanErr,Math.abs(mu-C*q.reduce((a,v,j)=>a+v*p[j],0)));
      if(total[i]<=1 || (m===0&&B[i]===0))assert(T[i*N]===1,"sterile row");
      if(m>0&&total[i]>=2)assert(T[i*N]<1,"nonsterile state");
    }
    assert(rowErr<eps&&meanErr<eps,"row normalization/mean");
    return T;
  }
  function solve(Ta,Tb,initial,oldZero,r=.9){
    // Metrics: recovery before true terminal, recovery before old B=0, terminal failure before target, census nonextinction.
    const size=4*N;let v0=new Float64Array(size),v1=new Float64Array(size);
    for(let i=0;i<N;i++){v0[4*i]=v0[4*i+1]=+(B[i]>=3);v0[4*i+2]=+(total[i]<=1);v0[4*i+3]=+(total[i]>0)}v1.set(v0);
    const A=new Float64Array(size),D=new Float64Array(size),w0=new Float64Array(size),w1=new Float64Array(size),stay=(1+r)/2;
    const trace={};
    function apply(T,mix,w,old){
      for(let i=0;i<N;i++){
        let a=0,b=0,c=0,d=0,idx=i*N;
        for(let j=0;j<N;j++){const t=T[idx+j];const q=4*j;a+=t*mix[q];b+=t*mix[q+1];c+=t*mix[q+2];d+=t*mix[q+3]}
        let q=4*i;
        if(B[i]>=3){a=b=1;c=0}
        if(total[i]<=1){a=0;c=1}
        if(B[i]===0)b=0;
        assert(a>=-eps&&a<=1+eps&&b>=-eps&&b<=1+eps&&c>=-eps&&c<=1+eps&&d>=-eps&&d<=1+eps&&a+c<=1+eps,"bounds");
        assert(a+eps>=old[q]&&b+eps>=old[q+1]&&c+eps>=old[q+2],"first passage monotonic");
        minimumNaiveGap=Math.min(minimumNaiveGap,a-b);
        assert(a+eps>=b,"premature stop cannot improve recovery");
        if(oldZero){oldEqualityErr=Math.max(oldEqualityErr,Math.abs(a-b));assert(Math.abs(a-b)<eps,"m0 boundary equivalence")}
        w[q]=a;w[q+1]=b;w[q+2]=c;w[q+3]=d;
      }
    }
    const pack=(a,j)=>{const i=4*j;return {recovery:a[i],old_boundary_recovery:a[i+1],discarded_recovery:a[i]-a[i+1],true_terminal_failure:a[i+2],nonextinct:a[i+3]}};
    for(let t=1;t<=20;t++){
      for(let i=0;i<size;i++){A[i]=stay*v0[i]+(1-stay)*v1[i];D[i]=(1-stay)*v0[i]+stay*v1[i]}
      apply(Ta,A,w0,v0);apply(Tb,D,w1,v1);
      v0.set(w0);v1.set(w1);
      if([1,5,20].includes(t)){
        trace[t]=initial.map(j=>{const low=pack(v0,j),high=pack(v1,j);return {low,high,stationary:Object.fromEntries(Object.keys(low).map(k=>[k,(low[k]+high[k])/2]))}});
      }
    }
    return {trace,final:[v0,v1]};
  }
  const rows=[],dids=[];
  const oldRows=prior.primary_rows;
  assert(oldRows.length===16,"archived row count");
  for(const c of [.5,1])for(const d of [.25,.75])for(const rho of [0,.5]){
    const did={c,d,rho,by_m:[]};
    const all={};
    for(const beta of [.1,1]){
      const archived=oldRows.find(x=>x.c===c&&x.d===d&&x.rho===rho&&x.beta===beta);
      assert(archived,"archived key");
      let baselineFinal={};
      for(const m of [0,.1]){
        const T=profiles.map(p=>matrix(beta,c,d,rho,m,p));
        const rec={beta,c,d,rho,m};
        for(const s of [-1,1]){
          // Order supported regimes by right-block state (low, high).
          const inds=s===-1?[2,1]:[0,3];
          const q=solve(T[inds[0]],T[inds[1]],[H],m===0);
          const z=q.trace[20][0];rec[s===-1?"anti":"sync"]=z;
          if(m===0){
            baselineFinal[s]=q.final;
            for(const [name,field] of [["low","initial_low"],["high","initial_high"],["stationary","stationary"]])for(const [metric,am] of [["recovery","recovery"],["nonextinct","nonextinct_L"]]){
              const expected=archived[am][field][s===-1?"exposed":"baseline"];
              benchmarkErr=Math.max(benchmarkErr,Math.abs(z[name][metric]-expected));benchmarkChecks++;
            }
          } else {
            for(let e=0;e<2;e++)for(let i=0;i<N;i++){
              const delta=q.final[e][4*i]-baselineFinal[s][e][4*i];
              minimumMonotone=Math.min(minimumMonotone,delta);assert(delta>=-eps,"pollen accessibility monotonicity");
              checks++;
            }
          }
        }
        rec.anti_minus_sync=Object.fromEntries(["low","high","stationary"].map(k=>[k,rec.anti[k].recovery-rec.sync[k].recovery]));
        rows.push(rec);all[`${beta}/${m}`]=rec;
      }
    }
    for(const m of [0,.1]){
      const weak=all[`.1/${m}`]||all[`0.1/${m}`],strong=all[`1/${m}`];
      did.by_m.push({m,weak:weak.anti_minus_sync.low,strong:strong.anti_minus_sync.low,did:strong.anti_minus_sync.low-weak.anti_minus_sync.low});
    }
    dids.push(did);
  }
  assert(benchmarkChecks===192&&benchmarkErr<eps,"archived J benchmark "+benchmarkChecks+" "+benchmarkErr);
  const factorial=[];
  for(const m of [0,.1])for(const d of [0,.75]){
    const T=matrix(1,.5,d,0,m,[.65,.65,.65,.65]);
    const z=solve(T,T,[S2,S4],m===0,0);
    const item={m,d,trace:Object.fromEntries(Object.entries(z.trace).map(([t,v])=>[t,{two_singletons:v[0].stationary,four_singletons:v[1].stationary}]))};
    if(m===0||d===0)assert(item.trace[20].two_singletons.recovery<eps,"two singleton obstruction");
    else assert(item.trace[1].two_singletons.recovery>0,"strict complementarity");
    factorial.push(item);
  }
  const mRows=rows.filter(x=>x.m===.1);
  const summary={};
  for(const regime of ["low","high","stationary"]){
    const gaps=mRows.flatMap(x=>[x.anti[regime].discarded_recovery,x.sync[regime].discarded_recovery]);
    const increments=mRows.flatMap(x=>{const a=rows.find(y=>y.m===0&&y.beta===x.beta&&y.c===x.c&&y.d===x.d&&y.rho===x.rho);return [x.anti[regime].recovery-a.anti[regime].recovery,x.sync[regime].recovery-a.sync[regime].recovery]});
    summary[regime]={comparison_count:gaps.length,discarded_min:Math.min(...gaps),discarded_max:Math.max(...gaps),discarded_mean:gaps.reduce((a,b)=>a+b,0)/gaps.length,discarded_positive:gaps.filter(v=>v>eps).length,increment_min:Math.min(...increments),increment_max:Math.max(...increments)};
  }
  return {status:"FA01_EXACT_STRUCTURAL_TEST_COMPLETE",hypothetical_not_fitted:true,independent_field_validation:false,states:N,prior_source_blob:"715593cd87b74c9e9458ae25d491503cfaa7d6fd",biological_kernels:16,rows:rows.length,environment_cells:rows.length*2,checks:{benchmarkChecks,benchmarkErr,rowErr,meanErr,oldEqualityErr,minimumMonotone,minimumNaiveGap,monotone_state_checks:checks},summary,factorial,dids,full_rows:rows};
}
if(typeof require!=="undefined"&&require.main===module){const fs=require("fs"),path=require("path");const prior=JSON.parse(fs.readFileSync(path.join(__dirname,"ECH02J_EXECUTED_ASYNCHRONOUS_REFUGE_20261205.json"),"utf8"));console.log(JSON.stringify(runFA01(prior),null,2));}
