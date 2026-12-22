#!/usr/bin/env python3
"""Render compact, consistent dashboard plots from the archived diagnostics."""
from pathlib import Path
import csv, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/"assets/figures"
COLORS={"Q1":"#216b84","Q4":"#c36a4f","Q5":"#b28a3b","Q6":"#66549d","Q7":"#287e7d","Q10":"#3273a7"}
STYLES={"Q1":"-","Q4":"--","Q5":"-.","Q6":"-","Q7":"--","Q10":"--"}
plt.rcParams.update({"font.family":"serif","font.serif":["DejaVu Serif"],"font.size":10.5,
 "axes.labelsize":11,"axes.titlesize":11,"xtick.labelsize":9.5,"ytick.labelsize":9.5,
 "legend.fontsize":9,"axes.linewidth":.8,"lines.linewidth":2.1,
 "figure.facecolor":"white","axes.facecolor":"white","savefig.facecolor":"white"})

def read(name):
    with (ROOT/"assets/data"/name).open() as f: return list(csv.DictReader(f))

def series(ax,rows,x,y,run,label=None):
    vals=[]
    for r in rows:
        if r.get("run")!=run: continue
        try: xx=float(r[x]); yy=float(r[y])
        except (ValueError,TypeError,KeyError): continue
        if math.isfinite(xx) and math.isfinite(yy): vals.append((xx,yy))
    if vals: ax.plot([p[0] for p in vals],[p[1] for p in vals],color=COLORS[run],ls=STYLES[run],label=label or run)

def axes(ax,title,xlabel,ylabel):
    ax.set_title(title,loc="left",color="#183f51",fontweight="semibold",pad=7)
    ax.set_xlabel(xlabel);ax.set_ylabel(ylabel);ax.grid(True,color="#dce4e6",lw=.65)
    ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
    ax.legend(frameon=False,ncol=3,loc="best")

def make(stem,title,panels):
    fig,axs=plt.subplots(2,1,figsize=(8,6),constrained_layout=True)
    fig.suptitle(title,fontsize=13,color="#183f51",fontweight="semibold")
    for ax,p in zip(axs,panels):
        rows,x,y,subtitle,ylabel,runs=p
        for run,label in runs: series(ax,rows,x,y,run,label)
        axes(ax,subtitle,"Time (code units)",ylabel)
    fig.savefig(FIG/(stem+".png"),dpi=180,bbox_inches="tight")
    fig.savefig(FIG/(stem+".pdf"),bbox_inches="tight")
    plt.close(fig)

d145=read("Q1_Q4_Q5_timeseries.csv")
d610=read("Q6_Q10_timeseries.csv")
dtop=read("Q6_Q10_topology.csv")
dq6=read("Q6_plasmoid_timeseries.csv")
dq7=read("Q7_tearing_modes.csv")
q67=[]
for r in dq6:
    q67.append({"run":"Q6","time":r["time"],"width":r["delta_B"],"peak":r["Jz_max"]})
for r in dq7:
    q67.append({"run":"Q7","time":r["time"],"width":r["delta_B_proxy"],"peak":r["Jz_peak_abs"]})
r145=[("Q1","Q1"),("Q4","Q4"),("Q5","Q5")]
r610=[("Q6","Q6"),("Q10","Q10")]
make("web_seed_comparison","Initial seed comparison",[
 (d145,"time","delta_B_half","Magnetic sheet half-width","Half-width δB",r145),
 (d145,"time","Jz_peak_sheet","Peak current density","Peak |Jz|",r145)])
make("web_noise_comparison","Q6 baseline and weak-noise Q10",[
 (d610,"time","delta_B","Magnetic sheet half-width","Half-width δB",r610),
 (d610,"time","Jz_max","Peak current density","Peak |Jz|",r610)])
make("web_mode_island","Mode and closed-flux evolution",[
 (d610,"time","mode1_Az","Seeded mode amplitude","m=1 flux amplitude",r610),
 (dtop,"time","max_island_flux","Largest closed-flux proxy","Enclosed flux proxy",r610)])
make("web_low_resistivity","Q6 and lower-resistivity Q7",[
 (q67,"time","width","Magnetic sheet half-width","Half-width δB",[("Q6","Q6"),("Q7","Q7 to t≤28.8")]),
 (q67,"time","peak","Peak current density","Peak |Jz|",[("Q6","Q6"),("Q7","Q7 to t≤28.8")])])
print("Rendered four 8×6 dashboard plots from existing diagnostic CSVs.")
