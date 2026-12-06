#!/usr/bin/env python3
"""Render v0.3 main Figures 1–3 and Supplement Figure S1 from frozen receipts.

No source data downloads, model fitting, simulation, or author code execution.
Figure choices are editorial, not additional hypothesis tests.
"""
import json,hashlib,subprocess,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import TwoSlopeNorm, LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator, PercentFormatter
from matplotlib.patches import FancyBboxPatch

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/"research/molecular_conservation"
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/"figures_v0_3"
OUT.mkdir(parents=True,exist_ok=True)
LOCK="0da3b3530a69c41e1a86f8fc739069d6b9e3a7af"
FILES={
"A":("ECH02A_EXECUTED_STAGE_TRANSFER_20261202.json","5e6fb0142df2414c81e14096e826e0dacb070982"),
"B":("ECH02B_EXECUTED_THINNING_REFERENCE_20261202.json","700914bf0400b0eba4fcfbb0b97b7feb10272e6e"),
"C":("ECH02C_EXECUTED_COVERAGE_20261202.json","01208072b4edacae8e2d0f177942e2a8fee9d09d"),
"R":("RICH02_EXECUTED_FIXED_DISTANCE_REFERENCE_20261206.json","f663c42869cfbbe9212b97a974500c66cdef61cb"),
"E":("ECH02E_EXECUTED_MATCHED_BUDGET_CARRYOVER_20261202.json","dce9d488570db0c9af63ef24c9f4f7f8f172d9bf"),
"I":("ECH02I_EXECUTED_TEMPORAL_ENVIRONMENT_20261205.json","10f6a8cbf44bfea4393cdd1319f0ea5f29cc1826"),
"J":("ECH02J_EXECUTED_ASYNCHRONOUS_REFUGE_20261205.json","715593cd87b74c9e9458ae25d491503cfaa7d6fd"),
}
receipts={};manifest={}
for key,(name,sha) in FILES.items():
    raw=(BASE/name).read_bytes()
    gitsha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    assert gitsha==sha,(name,gitsha,sha)
    receipts[key]=json.loads(raw)
    manifest[key]={"file":name,"git_blob_sha":sha,"sha256":hashlib.sha256(raw).hexdigest(),"verified_run":receipts[key]["verified_run"]}
A,B,C,R,E,I,J=(receipts[k] for k in "ABCREIJ")
assert (C["initial_seedlings"],C["total_age8_survivors"],C["observed_positive_circles"],C["observed_within_circle_pairs"])==(914,98,56,81)
assert R["matched_seedlings"]==883 and R["age8_source_disagreements"]==1
assert A["initial_found"]["decision"]==A["age8_alive"]["decision"]=="NO_SUPPORTED_INCREMENT"
assert A["conditional_surviving_fraction"]["status"]=="SUPPORT_STOP"
assert E["cell_count"]==216 and E["factorial_contrast_count"]==96 and I["cell_count"]==24 and J["cells_count"]==144
assert all(z["hypothetical_not_fitted"] for z in (E,I,J))
# Source-pinned, machine-readable plotting records; no raw individual data.
ref=C["conditional_scenarios"][0]
refrows=[dict(cohort="Full",reference="Uniform",n=914,k=98,U=56,pairs=81,
              mean_U=ref["expected_positive_circles"],interval_U=[ref["positive_circles_q025_median_q975"][i] for i in (0,2)],
              mean_pairs=ref["expected_within_circle_survivor_pairs"])]
for endpoint,label in (("legacy","Matched / legacy"),("richardson","Matched / Richardson")):
    z=R[endpoint]
    for typ,lab in (("uniform","Uniform"),("fixed_distance_odds","Distance odds")):
        r=z["references"][typ]
        refrows.append(dict(cohort=label,reference=lab,n=883,k=z["observed_survivors"],U=z["observed_positive_circles"],pairs=z["observed_pairs"],
                            mean_U=r["expected_positive_circles"],interval_U=[r["positive_circles_q025_median_q975"][i] for i in (0,2)],mean_pairs=r["expected_pairs"]))
stage=[]
for k,label in (("initial_found","Initial finds"),("age8_alive","Age-eight alive")):
    z=A[k]
    stage.append(dict(stage=label,relative_gain=z["relative_mse_reduction"],M0_MSE=z["M0_MSE"],M1_MSE=z["M1_MSE"],
                      positive_folds=z["positive_site_folds"],folds=z["site_folds"],decision=z["decision"],
                      absolute_gain_bootstrap=z["fixed_residual_site_bootstrap_95pct"]))
initial=E["initial_distributions"]
sl=E["fixed_rho05_slice"];assert len(sl)==24
irows=[x for x in I["primary_contrasts_at20"] if x["r"]==.9];assert len(irows)==8
example=next(x["at20"] for x in irows if (x["c"],x["d"],x["rho"])==(.5,.75,0))
jrows=J["primary_rows"];did=J["crossblock_difference_in_differences"]
assert len(jrows)==16 and len(did)==8
(OUT/"figure_data.json").write_text(json.dumps({"source_commit":LOCK,"source_manifest":manifest,
 "supplement_figure_s1":{"cohort":{"circles":1278,"positive_initial_circles":306,"initial_seedlings":914,"age8_alive":98,"positive_survivor_circles":56,"sites":14,"mating_years":7},
 "references":refrows,"stage":stage,"conditional_fraction":A["conditional_surviving_fraction"],"thinning_reference":B["references"]["site_year"]},
 "figure1":{"initial_distributions":initial,"fixed_rho05_slice":sl,"full_factorial_counts":E["additional_descriptive_summary"]},
 "figure2":{"contrasts":irows,"example":example},"figure3":{"contrasts":jrows,"difference_in_differences":did}},indent=2)+"\n")

BLUE="#176B99";ORANGE="#CA672B";DARK="#263645";GRAY="#9BA7B1";LIGHT="#E6EAEE";TEAL="#398577"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.5,"axes.labelsize":8.5,"axes.titlesize":10,
 "axes.titleweight":"bold","axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.8,
 "xtick.labelsize":8,"ytick.labelsize":8,"xtick.major.size":3,"ytick.major.size":3,
 "xtick.direction":"out","ytick.direction":"out","axes.labelcolor":DARK,"text.color":DARK,
 "xtick.color":DARK,"ytick.color":DARK,"pdf.fonttype":42,"ps.fonttype":42,"svg.fonttype":"none",
 "figure.facecolor":"white","axes.facecolor":"white","savefig.facecolor":"white","legend.fontsize":8})
figures=[]
LABELS={1:"S1",2:"1",3:"2",4:"3"}
def panel(ax,letter,title):
    ax.set_title(letter+"   "+title,loc="left",pad=9)
def banner(fig,no,scope,title):
    fig.text(.055,.964,f"FIGURE {LABELS[no]}  |  {scope.upper()}",fontsize=8.2,color=TEAL if no==1 else BLUE,weight="bold")
    fig.text(.055,.922,title,fontsize=13,weight="bold",color=DARK)
def foot(fig,text):
    fig.text(.055,.025,text,fontsize=7.2,color="#4C5964",va="bottom")
def group_axes(ax):
    ax.set_axisbelow(True);ax.grid(axis="x",color=LIGHT,lw=.65)
def marks(ax):
    ax.axvline(0,color="#6C7580",lw=.8,ls="--",zorder=0)
    group_axes(ax)
def finish(fig,no):
    stem=OUT/f"Figure_{LABELS[no]}"
    fig.savefig(stem.with_suffix(".pdf"))
    fig.savefig(stem.with_suffix(".svg"))
    fig.savefig(stem.with_suffix(".png"),dpi=240)
    figures.append(fig)

# Figure 1 — observational, identical source denominator where possible.
fig=plt.figure(figsize=(7.6,7.9))
banner(fig,1,"Observational reanalysis","Survivor concentration persists under distance-weighted allocation")
gs=fig.add_gridspec(3,2,left=.085,right=.96,bottom=.11,top=.85,
                    height_ratios=[.68,1.18,1.0],width_ratios=[1,1],hspace=.65,wspace=.42)
ax=fig.add_subplot(gs[0,:]);panel(ax,"A","Cohort and analysis units");ax.set_axis_off()
# Different denominator labels: individuals and circles are not interchangeable.
for y,desc,left,right,sub in [
 (.68,"Tracked juveniles",914,98,"initially found  →  alive at age eight"),
 (.13,"Circle-year units",306,56,"positive initial count  →  ≥1 age-eight survivor")]:
    ax.text(.00,y+.09,desc,transform=ax.transAxes,weight="bold",fontsize=9.2)
    for x,num,col in ((.37,left,DARK),(.67,right,TEAL)):
        ax.text(x,y+.16,f"{num:,}",transform=ax.transAxes,fontsize=19,weight="bold",ha="center",va="center",color=col)
    ax.annotate("",xy=(.61,y+.16),xytext=(.43,y+.16),xycoords="axes fraction",
                arrowprops=dict(arrowstyle="->",color=GRAY,lw=1.3))
    ax.text(.52,y-.03,sub,ha="center",transform=ax.transAxes,fontsize=8,color="#53616D")
ax.text(.99,.96,"1,278 sampled circles\n14 sites · 7 mating years",transform=ax.transAxes,ha="right",va="top",fontsize=8.2)
ax=fig.add_subplot(gs[1,:]);ax.set_title("B   Survivor-positive circle-years",loc="left",y=1.17,pad=4)
y=np.arange(5)[::-1]
lab=["Full cohort · uniform","Matched legacy · uniform","Matched legacy · distance odds",
     "Matched Richardson · uniform","Matched Richardson · distance odds"]
for yy,z in zip(y,refrows):
    lo,hi=z["interval_U"];color=ORANGE if z["reference"]=="Distance odds" else BLUE
    ax.plot([lo,hi],[yy,yy],color=color,lw=2,solid_capstyle="round")
    ax.scatter(z["mean_U"],yy,color=color,marker="o",s=29,zorder=3)
    ax.scatter(z["U"],yy,color=DARK,marker="D",s=27,zorder=3)
    ax.text(z["U"]-1.0,yy,f'{z["U"]}',va="center",ha="right",fontsize=8)
    ax.text(hi+.7,yy,f'{z["mean_U"]:.2f}',va="center",fontsize=8,color=color)
ax.set_yticks(y,lab);ax.set_xlim(50,82);ax.set_ylim(-.65,4.65);ax.set_xlabel("Number of survivor-positive circle-years")
ax.spines.left.set_visible(False);ax.tick_params(axis="y",length=0);group_axes(ax)
ax.legend(handles=[Line2D([0],[0],marker="D",color="none",markerfacecolor=DARK,markeredgecolor=DARK,label="Observed",markersize=5),
                   Line2D([0],[0],marker="o",color=BLUE,label="Reference mean / central 95% range",markersize=5)],
          loc="lower center",bbox_to_anchor=(.5,1.005),ncol=2,frameon=False,fontsize=7.4)
# Move wide forest panel right enough to avoid clipping long labels.
pos=ax.get_position();ax.set_position([.33,pos.y0,.63,pos.height])
ax=fig.add_subplot(gs[2,0]);panel(ax,"C","Within-circle survivor pairs")
labels=["Full","Matched\nlegacy","Matched\nRichardson"]
obs=[refrows[k]["pairs"] for k in (0,1,3)]
uniform=[refrows[k]["mean_pairs"] for k in (0,1,3)]
weighted=[np.nan,refrows[2]["mean_pairs"],refrows[4]["mean_pairs"]]
x=np.arange(3);w=.24
ax.bar(x-w,obs,w,color=DARK,label="Observed")
ax.bar(x,uniform,w,color=BLUE,label="Uniform")
ax.bar(x+w,weighted,w,color=ORANGE,label="Distance odds")
ax.set_xticks(x,labels);ax.set_ylim(0,125);ax.set_ylabel("Pair count");ax.yaxis.set_major_locator(MaxNLocator(5));ax.grid(axis="y",color=LIGHT);ax.set_axisbelow(True)
ax.legend(loc="upper center",bbox_to_anchor=(.5,1.005),frameon=False,ncol=2,fontsize=7.1,columnspacing=.8,handlelength=1.3)
ax=fig.add_subplot(gs[2,1]);panel(ax,"D","Held-site-out prediction")
yy=np.arange(2)[::-1];vals=[100*z["relative_gain"] for z in stage]
ax.barh(yy,vals,color=[BLUE,ORANGE],height=.44)
marks(ax);ax.set_xlim(-.65,1.75);ax.set_ylim(-.9,1.65);ax.set_yticks(yy,[z["stage"] for z in stage]);ax.set_xlabel("MSE reduction from adding mating potential (%)")
for y0,v,z in zip(yy,vals,stage):
    ax.text(.05,y0-.30,f'{v:+.2f}% · {z["positive_folds"]}/{z["folds"]} sites improved',fontsize=7.5,ha="left",va="top")
ax.text(.04,-.77,"Neither passed the fixed gate.",transform=ax.get_yaxis_transform(),fontsize=7.4,weight="bold")
foot(fig,"Matched endpoints: 883 shared individuals; 97/98 survivors, one discordant status.\nRanges in B describe conditional allocation, not confidence intervals. Conditional survivor-fraction model: support stop.")
finish(fig,1)

# Figure 2 — fixed survivor budgets, hypothetical.
fig=plt.figure(figsize=(7.6,8.0))
banner(fig,2,"Hypothetical model","Survivor arrangement and repeated risk have distinct consequences")
gs=fig.add_gridspec(2,2,left=.11,right=.93,bottom=.12,top=.84,hspace=.63,wspace=.43,height_ratios=[.75,1.2])
for j,(key,ylab,title) in enumerate([("expected_occupied","Expected occupied patches","Coverage"),("expected_pairs","Expected local survivor pairs","Local pair opportunities")]):
    ax=fig.add_subplot(gs[0,j]);panel(ax,"AB"[j],title)
    for K,col,mark in ((8,BLUE,"o"),(16,ORANGE,"s")):
        z=sorted([a for a in initial if a["K"]==K],key=lambda a:a["rho_i"])
        ax.plot([a["rho_i"] for a in z],[a[key] for a in z],color=col,marker=mark,label=f"K = {K}",lw=1.8,ms=5)
    ax.set_xticks([0,.2,.5]);ax.set_xlabel("Initial shared-risk ICC, "+r"$\rho_i$")
    ax.set_ylabel(ylab);ax.grid(axis="y",color=LIGHT);ax.set_axisbelow(True)
    if j==0:ax.set_ylim(2.25,4.15);ax.legend(frameon=False,loc="lower left")
    else:ax.set_ylim(0,36)
ax=fig.add_subplot(gs[1,0]);panel(ax,"C","Initial and renewed risk")
cases=[(8,.5,1.),(16,.5,1.),(8,1.,0.),(16,1.,0.)]
rows=[next(z for z in sl if (z["K"],z["c"],z["d"])==key)["nonextinct"] for key in cases]
xx=np.arange(4); offsets=[-.27,-.09,.09,.27]
cols=[BLUE,ORANGE,GRAY,DARK]
keys=["initial_only","renewal_only","interaction","total"]
for off,key,col in zip(offsets,keys,cols):
    ax.bar(xx+off,[100*r[key] for r in rows],.17,color=col,label={"initial_only":"Initial","renewal_only":"Renewed","interaction":"Interaction","total":"Total"}[key])
ax.axhline(0,lw=.85,color=GRAY);ax.grid(axis="y",color=LIGHT);ax.set_axisbelow(True)
ax.set_xticks(xx,["K=8","K=16","K=8","K=16"]);ax.set_ylim(-83,34)
ax.set_ylabel("Change in 20-generation\nnonextinction (percentage points)")
ax.text(.5,-.14,"c=.5, d=1",transform=ax.get_xaxis_transform(),ha="center",fontsize=7.6)
ax.text(2.5,-.14,"c=1, d=0",transform=ax.get_xaxis_transform(),ha="center",fontsize=7.6)
ax.legend(loc="upper center",bbox_to_anchor=(.5,1.04),frameon=False,ncol=2,fontsize=7.5)
ax=fig.add_subplot(gs[1,1]);panel(ax,"D","All strong-risk scenarios")
rowkeys=[(K,c) for K in (8,16) for c in (.15,.5,1.)];ds=[0,.25,.75,1.]
mat=np.array([[100*next(z["nonextinct"]["total"] for z in sl if (z["K"],z["c"],z["d"])==(K,c,d)) for d in ds] for K,c in rowkeys])
cmap=LinearSegmentedColormap.from_list("opposed",[ORANGE,"#FAFAFA",BLUE])
im=ax.imshow(mat,cmap=cmap,norm=TwoSlopeNorm(vmin=-80,vcenter=0,vmax=80),aspect="auto")
for i in range(6):
    for j in range(4):
        v=mat[i,j]
        ax.text(j,i,("~0" if abs(v)<.05 else f"{v:+.1f}"),ha="center",va="center",fontsize=7.5,color="white" if abs(v)>42 else DARK)
ax.set_xticks(range(4),["0",".25",".75","1"]);ax.set_yticks(range(6),[f"K={K}, c={c:g}" for K,c in rowkeys]);ax.set_xlabel("Global mixing, d")
ax.tick_params(length=0);ax.axhline(2.5,color="white",lw=2)
cb=fig.colorbar(im,ax=ax,fraction=.048,pad=.035,shrink=.84);cb.set_label("Total change (pp)",fontsize=7.7);cb.ax.tick_params(labelsize=7)
foot(fig,"K fixed within each comparison. Scenario ICCs are preconditioning settings, not estimates.\nC–D: initial and renewed ICC = 0.5 vs 0; c = usable-mate parameter; d = offspring mixing. No significance tests.")
finish(fig,2)

# Figure 3 — temporal persistence; all eight biological kernels.
def paramlabel(z):
    return f"{z['c']:g}   {z['d']:g}   {z['rho']:g}"
irows=sorted(irows,key=lambda z:(z["c"],z["d"],z["rho"]))
fig=plt.figure(figsize=(7.6,5.15))
banner(fig,3,"Hypothetical model","Environmental persistence changes recovery and census survival")
gs=fig.add_gridspec(1,2,left=.17,right=.97,bottom=.15,top=.76,wspace=.42,width_ratios=[1.12,1])
ax=fig.add_subplot(gs[0,0]);panel(ax,"A","Recovery response to persistence")
y=np.arange(8)[::-1]
for yy,z in zip(y,irows):
    a=z["at20"]["recovery"];lo=100*a["initial_low_delta"];hi=100*a["initial_high_delta"];m=100*a["delta"]
    ax.plot([lo,hi],[yy,yy],lw=.8,color=GRAY)
    ax.scatter(lo,yy,s=30,color=ORANGE,marker="s",zorder=3)
    ax.scatter(hi,yy,s=30,color=BLUE,marker="o",zorder=3)
    ax.scatter(m,yy,s=20,color=DARK,marker="D",zorder=3)
ax.set_yticks(y,[paramlabel(z) for z in irows]);ax.set_xlabel("Change in first recovery (pp)")
ax.set_xlim(-32,39);marks(ax)
ax.text(-.06,1.02,r"$c$     $d$     $\rho$",transform=ax.transAxes,fontsize=7.6,ha="right")
handles=[Line2D([0],[0],marker=m,color="none",markerfacecolor=c,markeredgecolor=c,label=l,markersize=5) for m,c,l in [("s",ORANGE,"Initially low"),("o",BLUE,"Initially high"),("D",DARK,"Stationary mean")]]
ax.legend(handles=handles,loc="lower center",bbox_to_anchor=(.5,1.075),ncol=2,frameon=False,fontsize=7.4)
ax=fig.add_subplot(gs[0,1]);panel(ax,"B","Census and function diverge")
keys=["loss","recovery","zero_before_recovery","low_start_nonextinct"]
labs=["Loss\n(H start)","Recovery\n(L start)","B=0 before\nrecovery","Alive t=20\n(L start)"]
x=np.arange(4);wid=.35
for k,lab,col,shift in [("baseline","r=0",GRAY,-wid/2),("exposed","r=.9",BLUE,wid/2)]:
    ax.bar(x+shift,[100*example[q][k] for q in keys],wid,label=lab,color=col)
ax.set_xticks(x,labs,fontsize=7);ax.set_ylim(0,104);ax.set_ylabel("Probability (%)");ax.grid(axis="y",color=LIGHT);ax.set_axisbelow(True)
ax.legend(loc="lower center",bbox_to_anchor=(.5,1.065),ncol=2,frameon=False)
foot(fig,"Marginal survival .65; temporal correlation r: 0 → .9. H=(2,2,2,2), L=(0,1,1,6), both N=8.\nFirst loss: B≤1; recovery: B≥3 before B=0, B = patches with ≥2 adults. B: c=.5, d=.75, ρ=0.")
finish(fig,3)

# Figure 4 — all paired biological kernels, strong/weak cross-block mixing.
fig=plt.figure(figsize=(7.6,7.15))
banner(fig,4,"Hypothetical model","Refuge benefit depends on connectivity and the source regime")
gs=fig.add_gridspec(2,2,left=.15,right=.96,bottom=.12,top=.815,wspace=.39,hspace=.57)
order=sorted(did,key=lambda z:(z["c"],z["d"],z["rho"]))
y=np.arange(8)[::-1]
for ax,letter,field,title in [(fig.add_subplot(gs[0,0]),"A","initial_low","Initially low source"),
                             (fig.add_subplot(gs[0,1]),"B","initial_high","Initially high source"),
                             (fig.add_subplot(gs[1,0]),"C","stationary","Stationary environment")]:
    panel(ax,letter,title)
    for yy,row in zip(y,order):
        vals=[]
        for beta in (.1,1.):
            z=next(x for x in jrows if (x["beta"],x["c"],x["d"],x["rho"])==(beta,row["c"],row["d"],row["rho"]))
            vals.append(100*z["recovery"][field]["delta"])
        ax.plot(vals,[yy,yy],color=GRAY,lw=1)
        ax.scatter(vals[0],yy,marker="s",s=30,color=ORANGE,zorder=3)
        ax.scatter(vals[1],yy,marker="o",s=30,color=BLUE,zorder=3)
    ax.set_xlim(-30,55);ax.set_ylim(-.5,7.5);marks(ax)
    ax.set_yticks(y,[paramlabel(z) for z in order] if letter in ("A","C") else [])
    if letter in ("A","C"):
        ax.text(-.05,1.015,r"$c$     $d$     $\rho$",transform=ax.transAxes,ha="right",fontsize=7.3)
    ax.set_xlabel("Anti-phase − synchronous recovery (pp)")
ax=fig.add_subplot(gs[1,1]);panel(ax,"D","Connectivity interaction")
for yy,z in zip(y,order):
    v=100*z["difference_in_differences"]
    ax.plot([0,v],[yy,yy],color=LIGHT,lw=2)
    ax.scatter(v,yy,s=31,color=TEAL,zorder=3)
ax.set_xlim(-30,55);ax.set_ylim(-.5,7.5);ax.set_yticks([]);marks(ax)
ax.set_xlabel("Difference in differences (pp)")
fig.legend(handles=[Line2D([0],[0],marker="s",color=ORANGE,lw=0,markersize=5,label=r"Restricted cross-block mixing ($\beta=.1$)"),
                    Line2D([0],[0],marker="o",color=BLUE,lw=0,markersize=5,label=r"Unrestricted cross-block mixing ($\beta=1$)")],
           loc="upper center",bbox_to_anchor=(.52,.902),frameon=False,ncol=2,fontsize=8)
foot(fig,"r=.9; s=−1 vs +1; per-block mean survival .65. Positive change denotes improved first recovery.\nCross-block offspring fraction = dβ/2. D compares A's two mixing effects within each of the eight kernels.")
finish(fig,4)

with PdfPages(OUT/"Figures_1-3_v0_3.pdf",metadata={"Title":"Functional accessibility v0.3 - Main Figures 1-3","Subject":"Frozen aggregate results; no analyses rerun"}) as pdf:
    for fig in figures[1:]:pdf.savefig(fig)
for fig in figures:plt.close(fig)
# Exact output digests, useful even when vector files have metadata differences.
(OUT/"render_manifest.json").write_text(json.dumps({"status":"FIGURES_RENDERED","source_commit":LOCK,"manuscript_version":"0.3",
 "figure_reassignment":{"v0.2_1":"S1","v0.2_2":"1","v0.2_3":"2","v0.2_4":"3"},"numerical_inputs_unchanged":True,
 "source_manifest":manifest,"matplotlib":matplotlib.__version__,"analysis_rerun":False,
 "artifacts":{p.name:{"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(OUT.iterdir()) if p.is_file() and p.name!="render_manifest.json"}},indent=2)+"\n")
print((OUT/"render_manifest.json").read_text())
