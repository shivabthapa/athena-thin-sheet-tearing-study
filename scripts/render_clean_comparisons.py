#!/usr/bin/env python3
"""Render uncluttered Jz/Az and Vy comparison movies from saved ATHDF files.

This dashboard-only renderer reuses the audited native field reader and Az
reconstruction from scripts/render_notebook_8panel.py. It does not touch model
outputs. Axis convention follows Athena++: x is inflow (vertical), y is
outflow (horizontal), and Bx=dAz/dy, By=-dAz/dx.
"""
from pathlib import Path
import argparse, importlib.util, json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter

HERE=Path(__file__).resolve().parent
SITE=HERE.parent
STUDY=SITE.parent
ASSETS=SITE/"assets"
RUNS={f"Q{i}":STUDY/"runs"/f"Q{i}"/"run" for i in range(1,8)}
RUNS["Q10"]=STUDY/"runs"/"Q10"/"run"
MODSPEC=importlib.util.spec_from_file_location("native_render",STUDY/"scripts"/"render_notebook_8panel.py")
native=importlib.util.module_from_spec(MODSPEC); MODSPEC.loader.exec_module(native)
native.RUNS.update({k:v for k,v in RUNS.items() if k in ("Q6","Q7","Q10")})

def fast_read(path):
    """Vectorized block assembly; numerically identical to the notebook reader."""
    with native.h5py.File(path,"r") as h:
        xb=np.asarray(h["x1v"]); yb=np.asarray(h["x2v"])
        x=np.unique(np.round(xb.ravel(),12)); y=np.unique(np.round(yb.ravel(),12))
        nb,nx=xb.shape; ny=yb.shape[1]
        ix=np.searchsorted(x,np.round(xb[:,0],12)); iy=np.searchsorted(y,np.round(yb[:,0],12))
        rr=iy[:,None,None]+np.arange(ny)[None,:,None]
        cc=ix[:,None,None]+np.arange(nx)[None,None,:]
        variables=native.names(h.attrs["VariableNames"])
        datasets=native.names(h.attrs["DatasetNames"])
        counts=np.asarray(h.attrs["NumVariables"],int); wanted=["rho","press","vel1","vel2","Bcc1","Bcc2"]
        src={}; offset=0
        for ds,nv in zip(datasets,counts):
            names=variables[offset:offset+nv]
            for v in wanted:
                if v in names: src[v]=(ds,names.index(v))
            offset+=nv
        F={}
        for v,(ds,k) in src.items():
            blocks=np.asarray(h[ds][k,:,0,:,:])
            grid=np.empty((len(y),len(x)),dtype=blocks.dtype)
            grid[rr,cc]=blocks; F[v]=grid
        t=float(np.asarray(h.attrs["Time"]).ravel()[0])
    if any(not np.isfinite(a).all() for a in F.values()):
        raise ValueError("non-finite or incomplete ATHDF block assembly")
    return t,x,y,F

# Retain the audited flux/current implementation, but use the exact-equivalent
# vectorized block reader above. A Q7-field comparison is bitwise exact.
native.read=fast_read

def make_contour_levels(A):
    """Five broad levels plus three near the X/O sheet flux range."""
    finite=A[np.isfinite(A)]
    lo,hi=np.percentile(finite,[12,88])
    broad=np.linspace(lo,hi,5)
    # The local levels resolve island flux without drawing the dense family of
    # near-identical contours used in the legacy eight-panel rendering.
    mid=float(np.median(A[max(0,A.shape[0]//2-2):A.shape[0]//2+3,
                           max(0,A.shape[1]//2-8):A.shape[1]//2+9]))
    span=max(float(np.ptp(finite))*0.025,1.e-8)
    local=mid+np.array([-1.,0.,1.])*span
    return np.unique(np.r_[broad,local])

def render(case, output, max_frames=None, preview_dir=None):
    # Freeze this list at invocation so a live Q7 append cannot alter the clip
    # halfway through rendering. If its newest ATHDF is still being written,
    # step back to the newest file that opens and has finite reconstructed data.
    files=list(native.sample_paths(case))
    while files:
        try:
            native.fields(files[-1])
            break
        except (OSError, KeyError, ValueError):
            files.pop()
    if max_frames: files=files[:max_frames]
    if not files: raise RuntimeError(f"No readable saved fields for {case}")
    t0,x,y,F0=native.fields(files[0]); extent=[y[0],y[-1],x[0],x[-1]]
    limits=json.loads((STUDY/"movies"/"color_limits.json").read_text())
    group=("Q1_Q2" if case in ("Q1","Q2") else
           "Q1_Q4" if case=="Q4" else "Q1_Q5" if case=="Q5" else
           "Q4_Q6" if case in ("Q6","Q10") else "Q3" if case=="Q3" else "Q7")
    lim=limits[group] if group in limits else {"Jz":[-16.5,16.5],"Vy":[-.30,.30]}
    jlim=lim["Jz"]
    # For Q7, use the dashboard's archived field scale; current sheets can
    # exceed a robust percentile scale, so retain the verified fixed limits.
    vlim=lim["Vy"]
    plt.rcParams.update({"font.family":"serif","mathtext.fontset":"stix",
                         "font.size":12,"axes.labelsize":13,
                         "xtick.labelsize":11,"ytick.labelsize":11,
                         "axes.titlesize":13})
    # Q6 spans 4:1 in physical y:x. Put the two full-domain panels in a
    # vertical stack so equal map aspect remains legible without large blank
    # areas. The other cases use the compact side-by-side layout.
    if case in ("Q6", "Q10"):
        fig,axs=plt.subplots(2,1,figsize=(12.8,8.0),constrained_layout=True)
    else:
        fig,axs=plt.subplots(1,2,figsize=(12.8,5.8),constrained_layout=True)
    fig.patch.set_facecolor("white")
    title=fig.suptitle(f"{case}  |  t = {t0:.2f}  |  contours: reconstructed $A_z$",
                       fontsize=16,fontweight="medium")
    imj=axs[0].imshow(F0["Jz"].T,origin="lower",extent=extent,aspect="equal",
                      cmap="RdBu_r",vmin=jlim[0],vmax=jlim[1],interpolation="nearest")
    imv=axs[1].imshow(F0["Vy"].T,origin="lower",extent=extent,aspect="equal",
                      cmap="RdBu_r",vmin=vlim[0],vmax=vlim[1],interpolation="nearest")
    levels=make_contour_levels(F0["Az"])
    c0=axs[0].contour(y,x,F0["Az"].T,levels=levels,colors="#101820",linewidths=.85,alpha=.88)
    c1=axs[1].contour(y,x,F0["Az"].T,levels=levels,colors="#263640",linewidths=.70,alpha=.72)
    for ax,label in zip(axs,[r"$J_z$ with $A_z$ contours",r"Outflow velocity $V_y/V_A$"]):
        ax.set_title(label,loc="left",pad=8)
        ax.set_xlabel(r"$y$ (outflow; code length)")
        ax.set_ylabel(r"$x$ (inflow; code length)")
        ax.tick_params(direction="in",top=True,right=True)
    cbar_shrink=1.0
    cb0=fig.colorbar(imj,ax=axs[0],pad=.025,fraction=.048,shrink=cbar_shrink)
    cb0.set_label(r"$J_z$ (code units)")
    cb1=fig.colorbar(imv,ax=axs[1],pad=.025,fraction=.048,shrink=cbar_shrink)
    cb1.set_label(r"$V_y/V_A$")
    if preview_dir:
        preview_dir.mkdir(parents=True,exist_ok=True)
        marks=(0,5,10,15,25,50)
    else: marks=()
    # Use the available MPEG-4 Part 2 encoder. This FFmpeg build advertises
    # OpenH264 but its runtime library is version-incompatible; browser playback
    # therefore remains a separate unverified check.
    writer=FFMpegWriter(fps=6,codec="mpeg4",bitrate=2600,
                        extra_args=["-pix_fmt","yuv420p","-movflags","+faststart"])
    actual=[]
    with writer.saving(fig,str(output),dpi=150):
        for i,path in enumerate(files):
            t,x,y,F=native.fields(path); actual.append(t)
            imj.set_data(F["Jz"].T); imv.set_data(F["Vy"].T)
            # Matplotlib 3.7 (Discovery's batch environment) exposes contour
            # artists through their collections; newer versions also support
            # QuadContourSet.remove(). Collection removal works on both.
            for cs in (c0,c1):
                for coll in cs.collections: coll.remove()
            levels=make_contour_levels(F["Az"])
            c0=axs[0].contour(y,x,F["Az"].T,levels=levels,colors="#101820",linewidths=.85,alpha=.88)
            c1=axs[1].contour(y,x,F["Az"].T,levels=levels,colors="#263640",linewidths=.70,alpha=.72)
            title.set_text(f"{case}  |  t = {t:.2f}")
            if preview_dir:
                for mark in marks:
                    if abs(t-mark)<=.051:
                        fig.savefig(preview_dir/f"{case}_clean_t{mark:05.2f}.png",dpi=180)
            if i==len(files)-1 and preview_dir:
                fig.savefig(preview_dir/f"{case}_clean_latest_t{t:.2f}.png",dpi=180)
            writer.grab_frame()
    plt.close(fig)
    return len(files),actual[0],actual[-1]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("cases",nargs="*",default=[f"Q{i}" for i in range(1,8)])
    ap.add_argument("--max-frames",type=int)
    ap.add_argument("--preview-only",action="store_true")
    args=ap.parse_args()
    outdir=ASSETS/"movies"; outdir.mkdir(parents=True,exist_ok=True)
    prev=SITE/"qa"/"clean_movie_previews"
    for case in args.cases:
        if case not in RUNS: raise SystemExit(f"Unknown run: {case}")
        out=outdir/f"{case}_Jz_Vy_clean.mp4"
        n,t0,t1=render(case,out,args.max_frames,prev if args.preview_only or not args.max_frames else None)
        print(f"{case}: frames={n}, t={t0:.6f}..{t1:.6f}, bytes={out.stat().st_size}, path={out.relative_to(SITE)}",flush=True)
if __name__=="__main__": main()
