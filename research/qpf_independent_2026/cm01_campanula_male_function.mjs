// CM01 — Node.js reproduction. Pass exact five raw source CSVs in documented order.
import fs from 'node:fs';
import crypto from 'node:crypto';
const sources=[["allocation","izu-core","legacy/pre-model3/data/two_breakpoint_evidence/inoue1990_sex_allocation.csv","2d9ee7892bd0b3011fb03ed2b6366a98e8a7cf88"],["phase","izu-core","legacy/pre-model3/data/two_breakpoint_evidence/inoue1990_dichogamy.csv","322d6f68f8cffec5f1308c7c21eebb75f38f518f"],["t","izu-core","legacy/pre-model3/data/two_breakpoint_evidence/inoue1990_outcrossing.csv","4a78f19255165d456096d647515a492a25e9249c"],["plants","shimahotarubukuro","results_shimask_all/plant_means.csv","4d40b0406a62280f97cfbd0fbc37d601402fc708"],["stats","shimahotarubukuro","results_shimask_all/island_analysis_stats.csv","a689de9c7cf52ecfb468996281931d2dd504831f"]];
function runCM01(data){
  const ck=(b,msg)=>{if(!b)throw Error(msg)};
  function csv(s){const lines=s.replace(/^\uFEFF/,"").trim().split(/\r?\n/);const head=lines.shift().split(",");return lines.map(l=>Object.fromEntries(l.split(",").slice(0,head.length).map((v,i)=>[head[i],v])));}
  const avg=x=>x.reduce((a,b)=>a+b,0)/x.length;
  const geo=x=>Math.exp(avg(x.map(Math.log)));
  const pct=(a,b)=>100*(b/a-1);
  const canonical=s=>({Kozu:"Kozushima",kozu:"Kozushima",oshima:"Oshima",toshima:"Toshima",niijima:"Niijima",shikine:"Shikinejima"}[s]||s);
  const a=csv(data.allocation),p=csv(data.phase),t=csv(data.t),plants=csv(data.plants),st=csv(data.stats);
  ck(a.length===8&&t.length===17&&plants.length===125,"source row counts");
  ck(new Set(plants.map(r=>[r.island,r.no,r.id].join("|"))).size===125,"plant keys not unique");
  const groups={mainland:["Chiba","Shizuoka"],Oshima:["Oshima"],north:["Toshima","Niijima"],north_geographic:["Toshima","Niijima","Kozushima"],south:["Miyake","Hachijo"]};
  const hist=a.map(r=>{
    const site=canonical(r.island_or_mainland),A=+r.androecium_mean_mg,G=+r.gynoecium_mean_mg;
    const tt=t.filter(x=>canonical(x.island)===site).map(x=>+x.outcrossing_t);
    ck(A>0&&G>0&&tt.length,"missing historical allocation/t");
    const ph={};
    for(const w of ["sunny","rainy","total"]){
      const rr=p.filter(x=>canonical(x.island_or_mainland)===site&&x.weather===w);
      if(!rr.length)continue;
      ck(rr.length===2&&new Set(rr.map(x=>x.phase)).size===2,"phase pair");
      ph[w]={male:+rr.find(x=>x.phase==="staminate").mean_days,female:+rr.find(x=>x.phase==="pistillate").mean_days};
      ph[w].male_fraction=ph[w].male/(ph[w].male+ph[w].female);
    }
    return {site,n:+r.n,A,G,A_G:A/G,reported_mean_male_effort:+r.male_reproductive_effort_mean,reported_mean_A_G:+r.androecium_to_gynoecium_ratio_mean,t:avg(tt),n_t_populations:tt.length,phase:ph};
  });
  const h=Object.fromEntries(hist.map(r=>[r.site,r]));
  const gr=Object.fromEntries(Object.entries(groups).map(([g,sites])=>{
    const rr=sites.map(x=>h[x]);const A=geo(rr.map(x=>x.A)),G=geo(rr.map(x=>x.G));
    const ph=rr.filter(x=>x.phase.sunny).map(x=>x.phase.sunny);
    const male=ph.length?avg(ph.map(x=>x.male)):null,female=ph.length?avg(ph.map(x=>x.female)):null;
    return [g,{sites,A_geo:A,G_geo:G,A_G_geo:A/G,mean_reported_male_effort:avg(rr.map(x=>x.reported_mean_male_effort)),mean_t:avg(rr.map(x=>x.t)),sunny_site_count:ph.length,male_sunny:male,female_sunny:female,male_sunny_fraction:ph.length?male/(male+female):null}];
  }));
  const contrast=[];
  for(const [from,to] of [["Oshima","north"],["north","south"],["Oshima","south"],["Oshima","north_geographic"],["north_geographic","south"],["mainland","Oshima"]]){
    const x=gr[from],y=gr[to],la=Math.log(y.A_geo/x.A_geo),lg=Math.log(y.G_geo/x.G_geo),lr=Math.log(y.A_G_geo/x.A_G_geo);
    ck(Math.abs(lr-(la-lg))<1e-12,"allocation decomposition closure");
    const comparable=x.sunny_site_count===x.sites.length&&y.sunny_site_count===y.sites.length;
    contrast.push({from,to,A_pct:pct(x.A_geo,y.A_geo),G_pct:pct(x.G_geo,y.G_geo),A_G_pct:pct(x.A_G_geo,y.A_G_geo),log_A:la,negative_log_G:-lg,log_ratio:lr,reported_male_effort_pp:100*(y.mean_reported_male_effort-x.mean_reported_male_effort),male_phase_pct:comparable?pct(x.male_sunny,y.male_sunny):null,female_phase_pct:comparable?pct(x.female_sunny,y.female_sunny):null,male_phase_fraction_pp:comparable?100*(y.male_sunny_fraction-x.male_sunny_fraction):null});
  }
  const rainy=hist.filter(x=>x.phase.rainy&&x.phase.sunny).map(x=>({site:x.site,male_days_change:x.phase.rainy.male-x.phase.sunny.male,female_days_change:x.phase.rainy.female-x.phase.sunny.female}));
  ck(rainy.length===4,"rainy matched support");
  const fields=["corolla_width_fulleq_mm","corolla_length_mm","organ_length_mm"];
  const modern=[];
  const modernSites=["Oshima","Toshima","Niijima","Shikinejima","Kozushima"];
  const orig={Oshima:"oshima",Toshima:"toshima",Niijima:"niijima",Shikinejima:"shikine",Kozushima:"kozu"};
  for(const site of modernSites){
    const rr=plants.filter(x=>canonical(x.island)===site);ck(rr.length>0,"empty island");
    const by={};for(const r of rr)(by[r.no]??=[]).push(r);
    const calc=(rr,k)=>{const vs=rr.map(x=>x[k]).filter(x=>x!==""&&x!==undefined).map(Number);ck(vs.length>0&&vs.every(Number.isFinite),"empty or invalid trait group");return avg(vs)};
    const pe={},se={},maxerr={},validCounts={};
    for(const k of fields){validCounts[k]=rr.filter(x=>x[k]!==""&&x[k]!==undefined).length;pe[k]=calc(rr,k);se[k]=avg(Object.values(by).map(x=>calc(x,k)));const s=st.find(x=>x.key===k);ck(!!s,"missing published statistic");maxerr[k]=Math.abs(pe[k]-Number(s["mean_"+orig[site]]));ck(maxerr[k]<=.02,"modern mean mismatch");}
    modern.push({site,n:rr.length,n_sites:Object.keys(by).length,plant_equal:pe,site_equal:se,validCounts,reported_rounding_error:maxerr});
  }
  ck(modern.reduce((s,r)=>s+r.n,0)===125,"modern sample total");
  const shared=modern.filter(x=>h[x.site]);
  ck(shared.length===4,"exact shared support");
  const cmp=shared.filter(x=>x.site!=="Oshima").map(x=>{
    const o=shared.find(r=>r.site==="Oshima"),hr=h[x.site],ho=h.Oshima;
    return {site:x.site,width_pct_plant_equal:pct(o.plant_equal[fields[0]],x.plant_equal[fields[0]]),width_pct_site_equal:pct(o.site_equal[fields[0]],x.site_equal[fields[0]]),historical_A_G_pct:pct(ho.A_G,hr.A_G),historical_sunny_male_phase_pct:hr.phase.sunny?pct(ho.phase.sunny.male,hr.phase.sunny.male):null}
  });
  const pairRank=(rows,mode,outcome)=>{
    const rr=rows.filter(x=>outcome(h[x.site])!==null);
    let concordant=0,discordant=0,tied=0;
    for(let i=0;i<rr.length;i++)for(let j=i+1;j<rr.length;j++){
      const v=(rr[i][mode][fields[0]]-rr[j][mode][fields[0]])*(outcome(h[rr[i].site])-outcome(h[rr[j].site]));
      if(v>1e-12)concordant++;else if(v< -1e-12)discordant++;else tied++;
    }
    return {n_regions:rr.length,concordant,discordant,tied};
  };
  const ranks={};
  for(const mode of ["plant_equal","site_equal"])ranks[mode]={width_vs_A_G:pairRank(shared,mode,x=>x.A_G),width_vs_sunny_male_duration:pairRank(shared,mode,x=>x.phase.sunny?.male??null)};
  return {status:"CM01_HISTORICAL_MODERN_DESCRIPTIVE_COMPLETE",historical:hist,groups:gr,contrasts:contrast,rainy_vs_sunny:rainy,modern,shared_region_contrasts:cmp,ranks,checks:{historical_regions:8,phase_sunny_regions:hist.filter(x=>x.phase.sunny).length,modern_plants:125,shared_regions:4,log_decompositions:contrast.length,maximum_modern_mean_rounding_error:Math.max(...modern.flatMap(x=>Object.values(x.reported_rounding_error)))},scope:"post hoc, region-level historical and contemporary unpaired summaries; not paternity, SI causation, genomic Ne, or Fst"};
}
if(process.argv.length!==7)throw Error('Usage: node script.mjs allocation.csv phase.csv outcrossing.csv plant_means.csv island_stats.csv');
const input={};for(let i=0;i<sources.length;i++){const b=fs.readFileSync(process.argv[i+2]);const sha=crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');if(sha!==sources[i][3])throw Error('Git blob mismatch: '+sources[i][0]);input[sources[i][0]]=b.toString('utf8');}
console.log(JSON.stringify(runCM01(input),null,2));
