#!/usr/bin/env python3
"""Publication-style Q6/Q10 comparison from existing native-field analyses."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
S=Path(__file__).resolve().parents[1]; A=S.parent/'analysis'; F=S/'assets/figures'; D=S/'assets/data'
F.mkdir(exist_ok=True);D.mkdir(exist_ok=True)
q6=pd.read_csv(A/'Q6_plasmoid_timeseries.csv');q10=pd.read_csv(A/'Q10_plasmoid_timeseries.csv')
t6=pd.read_csv(A/'Q6_topology.csv');t10=pd.read_csv(A/'Q10_topology.csv')
colors={'Q6':'#694b85','Q10':'#16846b'}
plt.rcParams.update({'font.family':'serif','mathtext.fontset':'stix','font.size':11,'axes.labelsize':12,'axes.titlesize':12,'xtick.labelsize':10,'ytick.labelsize':10,'legend.fontsize':9,'axes.linewidth':.9})
def style(ax):
 ax.grid(True,alpha=.20,lw=.55);ax.tick_params(direction='in',top=True,right=True);ax.xaxis.set_major_locator(MaxNLocator(6))
fig,ax=plt.subplots(2,2,figsize=(9.8,7.1),constrained_layout=True)
for name,d in [('Q6',q6),('Q10',q10)]:
 c=colors[name]; ls='-' if name=='Q6' else '--'
 ax[0,0].plot(d.time,d.delta_B,color=c,ls=ls,lw=1.65,label=name)
 ax[0,1].plot(d.time,d.delta_J,color=c,ls=ls,lw=1.65,label=name)
 ax[1,0].plot(d.time,d.Jz_max,color=c,ls=ls,lw=1.65,label=name)
 ax[1,1].plot(d.time,d.Vin,color=c,ls=ls,lw=1.25,label=f'{name}: $V_{{in}}$')
 ax[1,1].plot(d.time,d.Vout,color=c,ls=':' if name=='Q10' else '-.',lw=1.35,label=f'{name}: $V_{{out}}$')
labels=[(r'$t$ (code units)',r'$\delta_B$ (code length)','(a) Magnetic-slope half-width'),(r'$t$ (code units)',r'$\delta_J$ (code length)','(b) Current half-width'),(r'$t$ (code units)',r'$max |J_z|$','(c) Peak current'),(r'$t$ (code units)',r'Velocity / $V_A$','(d) Center-cut flow proxies')]
for a0,(x,y,t) in zip(ax.flat,labels):a0.set(xlabel=x,ylabel=y,title=t);style(a0)
for a0 in ax[:1].flat:a0.legend(frameon=False)
ax[1,0].legend(frameon=False);ax[1,1].legend(frameon=False,ncol=2,fontsize=8)
fig.savefig(F/'Q6_Q10_width_current_flow.pdf');fig.savefig(F/'Q6_Q10_width_current_flow.png',dpi=240);plt.close(fig)

fig,ax=plt.subplots(1,2,figsize=(9.6,4.1),constrained_layout=True)
for name,d in [('Q6',q6),('Q10',q10)]:
 c=colors[name]; relative=100*(d.mode1_Az/d.mode1_Az.iloc[0]-1)
 ax[0].plot(d.time,relative,color=c,ls='-' if name=='Q6' else '--',lw=1.6,label=name)
for name,d in [('Q6',t6),('Q10',t10)]:
 c=colors[name]; ax[1].plot(d.time,d.max_island_flux,color=c,ls='-' if name=='Q6' else '--',lw=1.5,label=name)
ax[0].axhline(0,color='black',lw=.65,alpha=.5);ax[0].set(xlabel=r'$t$ (code units)',ylabel='Change from seeded $m=1$ amplitude (%)',title='(a) Global seeded mode');style(ax[0]);ax[0].legend(frameon=False)
ax[1].set(xlabel=r'$t$ (code units)',ylabel='Largest enclosed flux (code units)',title='(b) Primary closed-flux proxy');style(ax[1]);ax[1].legend(frameon=False)
fig.savefig(F/'Q6_Q10_mode_topology.pdf');fig.savefig(F/'Q6_Q10_mode_topology.png',dpi=240);plt.close(fig)
cols=['run','time','delta_B','delta_J','L_half_J','aspect_L_over_delta','S_eff','Jz_max','Vin','Vout','Ez_etaJ_at_center','mode1_Az','n_closed_islands','max_island_flux','max_island_width']
q6.assign(run='Q6')[cols].to_csv(D/'Q6_Q10_timeseries.csv',index=False,mode='w')
q10.assign(run='Q10')[cols].to_csv(D/'Q6_Q10_timeseries.csv',index=False,mode='a',header=False)
t6.assign(run='Q6')[['run','time','nX','nO','n_closed_islands','max_island_flux','max_island_width']].to_csv(D/'Q6_Q10_topology.csv',index=False,mode='w')
t10.assign(run='Q10')[['run','time','nX','nO','n_closed_islands','max_island_flux','max_island_width']].to_csv(D/'Q6_Q10_topology.csv',index=False,mode='a',header=False)
print('figures and compact CSVs written')
