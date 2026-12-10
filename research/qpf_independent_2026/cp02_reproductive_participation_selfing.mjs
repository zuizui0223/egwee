// CP02 deterministic reproduction; no empirical Ne inference.
function runCP02(){
  const tol=1e-12;
  const check=(x,msg)=>{if(!x)throw Error(msg)};
  const approx=(x,y,t=tol)=>Math.abs(x-y)<=t;
  function exactLaw(N,m,s,law){
    const q=Array.from({length:m},(_,i)=>Array.from({length:N},(_,j)=>j===i?s/m:((law==="broad"||j<m)?(1-s)/(m*((law==="broad"?N:m)-1)):0)));
    const v=Array(N).fill(0);
    let total=0,self=0;
    for(let i=0;i<m;i++){
      let row=0;
      for(let j=0;j<N;j++){const z=q[i][j];v[j]+=z;row+=z;total+=z;if(i===j)self+=z;}
      check(approx(row,1/m),"Q mother margin");
    }
    check(approx(total,1,1e-10)&&approx(self,s,1e-10),"Q total or selfing");
    const w=v.map((x,j)=>(x+(j<m?1/m:0))/2);
    const S=w.reduce((a,b)=>a+b*b,0);
    const a=(N-2+N*s)/(2*(N-1));
    const formula=law==="broad"?1/N+a*a*(1/m-1/N):1/m;
    check(approx(S,formula),"direct Q versus concentration formula");
    return {q,S,formula};
  }
  function eig(S,s){
    const a=1-S,b=S,c=(1-s)/2,d=s/2;
    const root=Math.sqrt((a-d)**2+4*b*c);
    const l=(a+d+root)/2;
    check(Math.abs((l-a)*(l-d)-b*c)<tol,"eigen residual");
    return l;
  }
  function state(S,s,t=20){
    let B=1,A=.5,c=0,d=.5;
    for(let i=0;i<t;i++){
      [B,A]=[(1-S)*B+S*A,((1-s)*B+s*A)/2];
      [c,d]=[c+(d-c)*S,(1+c+(d-c)*s)/2];
      check(approx(B,1-c)&&approx(A,1-d),"direct kinship recurrence");
    }
    return {between_nonidentity:B,within_relative_heterozygosity:2*A};
  }
  function boundary(l0,s1){check(l0>.5,"threshold domain");return (1-l0)*(l0-s1/2)/(l0-.5)}
  function summary(N,m,s,law,S){
    const l=eig(S,s);
    return {N,m,s,law,S,D:1/S,lambda:l,Ne_eig:1/(2*(1-l)),first_generation_F:s/2,...state(S,s)};
  }
  function brute(N,m,s,law){
    const {q,S}=exactLaw(N,m,s,law);
    let c=0,d=0;
    for(let i=0;i<m;i++)for(let j=0;j<N;j++){
      const z=q[i][j];d+=z*(i===j?.75:.5);
      for(let k=0;k<m;k++)for(let h=0;h<N;h++)
        c+=z*q[k][h]*((i===k?1:0)+(i===h?1:0)+(j===k?1:0)+(j===h?1:0))/8;
    }
    check(approx(c,S/2)&&approx(d,(1+s/2)/2),"exhaustive gamete-parent test");
  }
  for(const N of [3,4,5])for(let m=2;m<=N;m++)for(const s of [0,.25,.5,.8,1])for(const law of ["broad","local"])brute(N,m,s,law);
  for(const N of [20,100]){
    check(approx(eig(1/N,1/N),1-1/(2*N)),"random union limit");
    check(approx(eig(1/N,1),1-1/N),"full self limit");
  }
  const grid=[],cases={},counts={improve:0,equal:0,worse:0};
  let lawChecks=0;
  for(const N of [20,100]){
    const cache=new Map;
    const get=(m,s,law)=>{const k=[m,s,law].join("|");if(!cache.has(k)){cache.set(k,exactLaw(N,m,s,law).S);lawChecks++}return cache.get(k)};
    for(const f0 of [.1,.25,.5,1]){
      const m0=Math.floor(N*f0);
      for(const law0 of ["broad","local"]){
        const base=summary(N,m0,0,law0,get(m0,0,law0));
        for(const law1 of ["broad","local"])for(const s1 of [.25,.5,.8,1]){
          const sc=boundary(base.lambda,s1);
          const cell={N,m0,law0,law1,s1,base_Ne:base.Ne_eig,base_D:base.D,Dcrit:1/sc,minimum_m1:null,counts:{improve:0,equal:0,worse:0},delta_Ne:[],lambda1:[]};
          for(let m1=m0;m1<=N;m1++){
            const S=get(m1,s1,law1),r=summary(N,m1,s1,law1,S);
            const dl=r.lambda-base.lambda,ds=sc-S;
            const sign=x=>x>tol?1:x< -tol?-1:0;
            check(sign(dl)===sign(ds),"analytic boundary sign");
            const key=sign(dl)>0?"improve":sign(dl)<0?"worse":"equal";
            counts[key]++;cell.counts[key]++;
            if(key==="improve"&&cell.minimum_m1===null)cell.minimum_m1=m1;
            cell.delta_Ne.push(r.Ne_eig-base.Ne_eig);cell.lambda1.push(r.lambda);
            if(N===100&&m0===10&&law0==="broad"&&law1==="broad"&&s1===.8&&[20,50].includes(m1))cases["m"+m1]={base,next:r,delta_Ne:r.Ne_eig-base.Ne_eig};
          }
          grid.push(cell);
        }
      }
    }
    if(N===100)for(const law of ["broad","local"])cases["same_m25_"+law]=summary(N,25,.8,law,get(25,.8,law));
  }
  const historical=[];
  for(const D0 of [10,25,50,100]){
    const t0=.691,s0=1-t0,l0=eig(1/D0,s0),N0=1/(2*(1-l0));
    for(const [island,t] of Object.entries({Toshima:.535,Niijima:.512,Kozushima:.366,Miyake:.157,Hachijo:.21866666666666668})){
      const Dcrit=1/boundary(l0,1-t);
      historical.push({D0,t0,baseline_Ne_eig:N0,island,t,Dcrit,ratio:Dcrit/D0,strict_compensation_possible_fixed_N100:Dcrit<100-tol});
    }
  }
  check(grid.length===128&&Object.values(counts).reduce((x,y)=>x+y,0)===4256,"grid count");
  return {status:"CP02_EXACT_FINITE_SCENARIO_COMPLETE",numerical_precision:"double; analytical sign tolerance 1e-12",checks:{unique_full_joint_laws:lawChecks,exhaustive_small_laws:90,all_grid_threshold_signs:4256,random_union_and_complete_self_limits:true,kinship_recurrence_identity:true},counts,grid,cases,historical,scope:"hypothetical neutral fixed census and iid offspring parent draws; no natural Ne or genetic effect inferred"};
}
console.log(JSON.stringify(runCP02(),null,2));
