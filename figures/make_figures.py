import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Rectangle
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+"/"; INST=os.path.join(HERE,"..","src","triangle_instances.txt")
BOXES=os.path.join(HERE,"boxes_n3.txt")   # create with: DUMP=figures/boxes_n3.txt ./bnb 2 2.13608 7.35 50 0 1 1e-9 1024 "" 1 0
BLUE,ORANGE,AQUA="#257de0","#f47230","#00b894"; INK,INK2,GRID="#191919","#666666","#e6e6e6"
plt.rcParams.update({"font.family":["Fira Sans","DejaVu Sans"],"font.size":11,"axes.edgecolor":INK2,"axes.labelcolor":INK,
  "xtick.color":INK2,"ytick.color":INK2,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,
  "grid.color":GRID,"grid.linewidth":0.8,"axes.axisbelow":True,"savefig.dpi":200,"figure.dpi":100})
def title(ax,t,sub=None):
    ax.set_title(t,loc="left",fontsize=14,fontweight="semibold",color=INK,pad=(10+15*(sub.count("\n")+1)) if sub else 10)
    if sub: ax.text(0,1.02,sub,transform=ax.transAxes,fontsize=10.5,color=INK2,va="bottom")

# ---------- Fig 1: best ratio within triangular instances, by number of buyers
fig,ax=plt.subplots(figsize=(8,4.6))
proved=[(2,2.0,2.0),(3,2.136076,2.13608),(4,2.159604,2.15970)]
numeric=[(5,2.163199),(6,2.163604),(9,2.163641),(13,2.163640)]
ax.axhline(2.16364,color=INK2,lw=1,ls=(0,(4,3)))
ax.text(13.3,2.16364+0.003,"best known lower bound on Γ ≈ 2.16364\n(mithril-logic/anonymous-reserve-gap)",ha="right",va="bottom",fontsize=9.5,color=INK2)
ax.plot([p[0] for p in proved],[p[2] for p in proved],"o",ms=9,color=BLUE,mec="white",mew=2,zorder=3,label="value proved (lower and upper bound)")
ax.plot([p[0] for p in numeric],[p[1] for p in numeric],"o",ms=9,mfc="white",mec=ORANGE,mew=2,zorder=3,label="numerical optimum (lower bound certified, no upper bound)")
ax.plot([2,3,4,5,6,9,13],[2.0,2.136077,2.159606,2.163199,2.163604,2.163641,2.163640],color=INK2,lw=1,zorder=2,alpha=.5)
for n,lo,hi in proved:
    lab="exactly 2" if n==2 else f"{lo:.6f} – {hi:.5f}"
    ax.annotate(lab,(n,hi),xytext=(10,-4 if n==2 else -18),textcoords="offset points",fontsize=10,color=INK)
ax.set_xlim(1.5,13.6); ax.set_ylim(1.975,2.185); ax.set_xticks([2,3,4,5,6,7,8,9,10,11,12,13])
ax.set_xlabel("number of buyers n"); ax.set_ylabel("sup OPT / AR over triangular instances")
ax.legend(loc="lower right",frameon=False,fontsize=9.5)
title(ax,"Within triangular instances, n = 3 and n = 4 are now pinned to within 10⁻⁴","Blue: value proved here (the upper bounds are new). Orange: numerical only.\nThe overall upper bound on Γ, 2.6202, is far above this scale.")
fig.tight_layout(); fig.savefig(OUT+"fig1_ratio_by_buyers.png"); plt.close(fig)

# ---------- Fig 2: history of the bounds on Gamma
fig,ax=plt.subplots(figsize=(8,4.4))
lo=[(2009,2.0),(2018,2.1596),(2026,2.16364)]; hi=[(2009,4.0),(2015,np.e),(2018,2.6202)]
def steps(pts,end=2027.0):
    xs,ys=[],[]
    for i,(x,y) in enumerate(pts):
        nx=pts[i+1][0] if i+1<len(pts) else end; xs+= [x,nx]; ys+=[y,y]
    return xs,ys
x,y=steps(hi); ax.plot(x,y,color=ORANGE,lw=2); x2,y2=steps(lo); ax.plot(x2,y2,color=BLUE,lw=2)
ax.fill_between([2018,2027],[2.16364 if False else 2.1596]*2,[2.6202]*2,color=GRID,alpha=.0)
for (xx,yy,t,dy) in [(2009,4.0,"4  Hartline & Roughgarden (EC 2009)",-14),(2015,np.e,"e ≈ 2.718  Alaei et al. (arXiv 2015)",8),(2018,2.6202,"2.6202  Jin, Lu, Qi, Tang, Xiao (arXiv 2018)",8)]:
    ax.plot(xx,yy,"o",color=ORANGE,ms=7,mec="white",mew=1.5); ax.annotate(t,(xx,yy),xytext=(6,dy),textcoords="offset points",fontsize=9.5,color=INK)
for (xx,yy,t,dy) in [(2009,2.0,"2  Hartline & Roughgarden (EC 2009)",8),(2018,2.1596,"2.1596  Jin, Lu, Tang, Xiao (arXiv 2018)",8),(2026,2.16364,"2.16364  mithril-logic (GitHub 2026)",-17)]:
    ax.plot(xx,yy,"o",color=BLUE,ms=7,mec="white",mew=1.5); ax.annotate(t,(xx,yy),xytext=(-6 if xx==2026 else 6,dy),textcoords="offset points",fontsize=9.5,color=INK,ha="right" if xx==2026 else "left")
ax.text(2009,4.09,"upper bound",color=ORANGE,ha="left",fontsize=10,fontweight="semibold")
ax.text(2009,1.90,"lower bound",color=BLUE,ha="left",fontsize=10,fontweight="semibold")
ax.annotate("open gap ≈ 0.46",xy=(2025.1,2.38),ha="right",fontsize=10.5,color=INK2)
ax.annotate("",xy=(2025.4,2.615),xytext=(2025.4,2.17),arrowprops=dict(arrowstyle="<->",color=INK2,lw=1))
ax.set_xlim(2008,2027.2); ax.set_ylim(1.82,4.2); ax.set_xticks(range(2009,2028,2)); ax.set_xlabel("year the bound first appeared"); ax.set_ylabel("bound on Γ = sup OPT / AR")
title(ax,"Known bounds on the Myerson vs. anonymous-reserve gap Γ","This repository does not move these bounds; it settles the small-n cases inside triangular instances (Fig. 1).")
fig.tight_layout(); fig.savefig(OUT+"fig2_history_of_bounds.png"); plt.close(fig)

# ---------- instance for Figs 3-4
rows=[];on=False
for l in open(INST):
    l=l.strip()
    if l.startswith("##"): on=(l.split("=")[1].strip()=="9"); continue
    if on and l: rows.append(tuple(map(float,l.split())))
V=np.array([r[0] for r in rows]); Q=np.array([r[1] for r in rows]); A=V*Q/(1-Q)
def p2(t):
    act=(V[None,:]>t[:,None]); a=np.where(act,A[None,:],0.0)
    f=np.concatenate([(t/(t+1))[:,None],np.where(act,t[:,None]/(t[:,None]+a),1.0)],axis=1)
    pr=np.prod(f,axis=1); s=np.sum((1-f)/f,axis=1); return np.clip(1-pr-pr*s,0,1)
def pmax_ge(r):
    act=(V[None,:]>=r[:,None]); f=np.where(act,r[:,None]/(r[:,None]+A[None,:]),1.0)
    return 1-np.prod(f,axis=1)*(r/(r+1))
tg=np.geomspace(0.3,V[0],200001); P=p2(tg); I=np.concatenate([np.cumsum(((P[1:]+P[:-1])/2*np.diff(tg))[::-1])[::-1],[0]])
AR=tg*pmax_ge(tg)+I
fig,ax=plt.subplots(figsize=(8,4.4))
ax.plot(tg,AR,color=BLUE,lw=2,label="AR(r): second-price auction with anonymous reserve r")
tt=np.linspace(V[0],6,400); ax.plot(tt,tt/(tt+1),color=BLUE,lw=2)
ax.axhline(1.0,color=INK2,lw=1,ls=(0,(4,3)))
for i,v in enumerate(V):
    k=np.searchsorted(tg,v); Iv=np.interp(v,tg,I); ARv=v*pmax_ge(np.array([v]))[0]+Iv
    ax.plot(v,ARv,"o",ms=7,color=ORANGE,mec="white",mew=1.5,zorder=3)
ax.text(5.9,1.006,"AR = 1 at every atom v₁ … v₈  (all constraints tight)",ha="right",fontsize=10,color=INK)
ax.text(2.15,0.93,"r > v₁: only the top buyer can\nclear the reserve, AR(r) = r/(r+1) < 1",ha="left",fontsize=9.5,color=INK2)
ax.set_xscale("log"); ax.set_xlim(0.3,6); ax.set_ylim(0.6,1.05)
ax.set_xticks([0.3,0.5,1,2,4,6]); ax.set_xticklabels(["0.3","0.5","1","2","4","6"]); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.set_xlabel("anonymous reserve r (log scale)"); ax.set_ylabel("expected revenue (AR)")
ax.plot([],[],"o",color=ORANGE,label="atoms v₁ … v₈ of the triangular buyers"); ax.legend(loc="lower left",frameon=False,fontsize=9.5)
title(ax,"The best reserve is always at an atom (Lemma A)","9-buyer instance, OPT/AR = 2.16364. Between atoms AR(r) rises, then drops just past each atom.")
fig.tight_layout(); fig.savefig(OUT+"fig3_reserve_revenue_curve.png"); plt.close(fig)

surv=np.concatenate([[1.0],np.cumprod(1-Q)[:-1]]); contrib=V*Q*surv
fig,ax=plt.subplots(figsize=(8,4.0))
labels=["top buyer\nTRI(∞)"]+[f"buyer {i+1}" for i in range(len(V))]; vals=np.concatenate([[1.0],contrib])
ax.bar(range(len(vals)),vals,width=0.6,color=BLUE,zorder=2)
for i,v in enumerate(vals): ax.text(i,v*1.35,f"{v:.2g}" if v<1e-4 else (f"{v:.5f}".rstrip("0") if v<0.01 else f"{v:.3f}"),ha="center",fontsize=9.5,color=INK)
ax.set_yscale("log"); ax.set_ylim(5e-6,4); ax.set_xticks(range(len(vals))); ax.set_xticklabels(labels,fontsize=9.5)
ax.set_ylabel("contribution to OPT (log scale)")
title(ax,"Each extra buyer adds less, and the drop accelerates","Contributions to OPT = 2.16364 in the 9-buyer instance.\nExtrapolated, buyers beyond the 9th would add less than 2×10⁻⁶ in total.")
fig.tight_layout(); fig.savefig(OUT+"fig4_contributions_decay.png"); plt.close(fig)

# ---------- Fig 5: the n=3 branch-and-bound cover
B=np.loadtxt(BOXES); w=np.maximum(B[:,1]-B[:,0],B[:,3]-B[:,2])
fig,ax=plt.subplots(figsize=(8,7.4)); ax.grid(False)
cmap=matplotlib.colors.LinearSegmentedColormap.from_list("seqblue",["#0b3d78","#257de0","#cfe2fa"])
norm=matplotlib.colors.LogNorm(vmin=w.min(),vmax=w.max())
pc=PatchCollection([Rectangle((b[0],b[2]),b[1]-b[0],b[3]-b[2]) for b in B],facecolor=cmap(norm(w)),edgecolor=["white" if x>2e-2 else "none" for x in w],linewidth=0.3)
ax.add_collection(pc)
r3=[];on=False
for l in open(INST):
    l=l.strip()
    if l.startswith("##"): on=(l.split("=")[1].strip()=="3"); continue
    if on and l: r3.append(tuple(map(float,l.split())))
v1,q1=r3[0]; a1=v1*q1/(1-q1); X,Y=v1/(1+v1),a1/(1+a1)
ax.plot(X,Y,"o",ms=12,mfc="none",mec=ORANGE,mew=2.5,zorder=4)
ax.annotate("worst 3-buyer instance (Jin, Lu, Tang, Xiao)\nratio 2.136077",(X,Y),xytext=(0.05,0.88),textcoords="axes fraction",fontsize=10.5,color=INK,
            bbox=dict(boxstyle="round,pad=0.35",fc="white",ec="none",alpha=.92),arrowprops=dict(arrowstyle="-",color=INK,lw=1))
ax.set_xlim(0,1); ax.set_ylim(0,1); ax.set_aspect("equal")
ax.set_xlabel("x = v₁ / (1 + v₁)      (x = 1 means v₁ = ∞)"); ax.set_ylabel("y = a₁ / (1 + a₁)")
cb=fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm,cmap=cmap),ax=ax,fraction=0.035,pad=0.03); cb.set_label("box width (log scale); small = deep refinement",color=INK); cb.outline.set_visible(False)
title(ax,f"3 buyers cannot beat 2.13608: {len(B):,} certified boxes",
      "Every box is proved to stay below the target. Boxes shrink only near the optimum.\nThe third parameter (the last buyer's value) is swept analytically inside each box.")
fig.tight_layout(); fig.savefig(OUT+"fig5_branch_and_bound_n3.png"); plt.close(fig)
print("done")
