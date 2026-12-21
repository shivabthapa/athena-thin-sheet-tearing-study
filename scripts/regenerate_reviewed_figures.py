#!/usr/bin/env python3
"""Regenerate selected dashboard figures with explicit units and overlap cues.

Reads frozen diagnostic CSVs and HST histories; writes only dashboard assets.
Original analysis data, figures, and reports are not modified.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

STUDY=Path(__file__).resolve().parents[2]
SITE=STUDY/'research_dashboard'
FIG=SITE/'assets/figures'
AN=STUDY/'analysis'
plt.rcParams.update({'font.family':'serif','mathtext.fontset':'stix','font.size':11,
 'axes.labelsize':12,'axes.titlesize':12,'xtick.labelsize':10,'ytick.labelsize':10,
 'legend.fontsize':9,'axes.linewidth':.9,'savefig.dpi':240})
colors={'Q1':'#2166ac','Q2':'#d95f02'}
labs={'Q1':'Q1: 5% seed, no noise','Q2':r'Q2: 5% seed, $\epsilon=10^{-4}$'}
def save(fig,name):
 fig.savefig(FIG/f'{name}.pdf',bbox_inches='tight');fig.savefig(FIG/f'{name}.png',dpi=220,bbox_inches='tight');plt.close(fig)

# Q1/Q2 traces are nearly coincident. Sparse hollow Q2 markers expose both
# measurements without moving either curve or changing the underlying data.
D={c:pd.read_csv(AN/f'{c}_timeseries.csv') for c in ('Q1','Q2')}
fig,ax=plt.subplots(2,1,figsize=(8.2,7.0),sharex=True,layout='constrained')
for c,d in D.items():
 marker='o' if c=='Q2' else None; me=24 if c=='Q2' else None
 ax[0].plot(d.time,d.delta_B_half,color=colors[c],lw=2,label=labs[c],marker=marker,
            markevery=me,ms=3.6,mfc='white',mec=colors[c],mew=.9)
 ax[0].plot(d.time,d.delta_J_HWHM,color=colors[c],lw=1.5,ls='--',alpha=.8,
            marker=marker,markevery=me,ms=3.2,mfc='white',mec=colors[c],mew=.8)
 ax[1].plot(d.time,d.Jz_peak_sheet,color=colors[c],lw=2,label=labs[c],marker=marker,
            markevery=me,ms=3.6,mfc='white',mec=colors[c],mew=.9)
ax[0].axhline(0.00390625,color='.35',ls='-.',lw=1,label=r'$\Delta x$')
ax[0].set_ylabel('Half-width (code length)');ax[0].set_title(r'(a) Magnetic $|B_y|$ half-amplitude width (solid); $|J_z|$ HWHM (dashed)')
ax[1].set_ylabel(r'Peak $|J_z|$ near sheet (code units)');ax[1].set_xlabel(r'$t$ (code units)');ax[1].set_title('(b) Peak out-of-plane current density')
for a in ax:a.grid(alpha=.22);a.legend(frameon=False,loc='best')
save(fig,'Q1_Q2_width_current_histories')

fig,ax=plt.subplots(4,1,figsize=(8.2,10.2),sharex=True,layout='constrained')
for c,d in D.items():
 marker='o' if c=='Q2' else None; me=24 if c=='Q2' else None
 ax[0].semilogy(d.time,np.maximum(d.A_mode1,1e-9),color=colors[c],lw=1.8,label=labs[c],marker=marker,markevery=me,ms=3.4,mfc='white',mec=colors[c])
 ax[1].plot(d.time,d.max_abs_Vy,color=colors[c],lw=1.8,label=labs[c],marker=marker,markevery=me,ms=3.4,mfc='white',mec=colors[c])
 h=np.loadtxt(STUDY/'runs'/c/'run'/f'{c.lower()}.hst',comments='#')
 ax[2].plot(h[:,0],(h[:,2]-h[0,2])/h[0,2],color=colors[c],lw=1.6,label=labs[c],marker=marker,markevery=24 if c=='Q2' else None,ms=3.1,mfc='white',mec=colors[c])
 ax[3].plot(h[:,0],(h[:,9]-h[0,9])/h[0,9],color=colors[c],lw=1.6,label=labs[c],marker=marker,markevery=24 if c=='Q2' else None,ms=3.1,mfc='white',mec=colors[c])
ax[0].set_ylabel(r'$|A_{z,n=1}|$');ax[0].set_title('(a) Seeded reconnecting-flux Fourier amplitude (not an exponential fit)')
ax[1].set_ylabel(r'$\max |V_y|/V_A$');ax[1].set_title('(b) Maximum outflow speed')
ax[2].set_ylabel(r'$\Delta M/M_0$');ax[2].set_title('(c) Global mass change')
ax[3].set_ylabel(r'$\Delta E/E_0$');ax[3].set_xlabel(r'$t$ (code units)');ax[3].set_title('(d) Total-energy change; open boundaries permit net flux')
for a in ax:a.grid(alpha=.22);a.legend(frameon=False,ncol=2)
save(fig,'Q1_Q2_modes_flows_conservation')

# Q3 finite-valid-interval comparison: make code-time units explicit.
D3=pd.read_csv(AN/'Q3_SP_timeseries.csv'); blue='#0072B2';orange='#D55E00';green='#009E73';purple='#7A3E9D'
fig,ax=plt.subplots(2,2,figsize=(9.0,6.3),constrained_layout=True)
a=ax[0,0];a.plot(D3.time,D3.delta_B_grad,color=blue,lw=2,label=r'$B_{up}/|\partial_x B_y|$');a.plot(D3.time,D3.delta_J_HWHM,color=purple,lw=1.8,label=r'$J_z$ half-width')
L=1.0;dsp=np.sqrt(D3.eta_X*L/D3.VA_up);a.plot(D3.time,dsp,color='.2',ls='--',lw=1.4,label=r'$\delta_{SP}$ using box $L_{1/2}=1$ (reference)')
a.set(ylabel='Half-thickness (code length)',xlabel='Time (code units)');a.set_title('(a) Sheet width and box-scale SP reference');a.grid(alpha=.23);a.legend(frameon=False)
a=ax[0,1];a.plot(D3.time,D3.Vin_mean/D3.VA_up,color=orange,lw=1.8,label=r'$V_{in}/V_{A,up}$');a.plot(D3.time,D3.Vout_upper/D3.VA_up,color=green,lw=1.8,label=r'$V_{out,+}/V_{A,up}$');a.plot(D3.time,D3.Vout_lower/D3.VA_up,color=blue,lw=1.4,ls=':',label=r'$|V_{out,-}|/V_{A,up}$');a.plot(D3.time,np.sqrt(D3.eta_X/(L*D3.VA_up)),color='.2',ls='--',lw=1.4,label=r'$S^{-1/2}$ using box half-length');a.set(ylabel='Speed normalized by local $V_A$',xlabel='Time (code units)');a.set_title('(b) Inflow/outflow versus SP rates');a.grid(alpha=.23);a.legend(frameon=False)
a=ax[1,0];a.plot(D3.time,D3.Ez_ohm_X,color=purple,lw=1.8,label=r'$\eta J_z$ at sheet center');a.plot(D3.time,D3.Vin_mean*D3.Bup,color=orange,lw=1.5,label=r'$V_{in}B_{up}$ proxy');a.set(ylabel=r'$E_z$ scale (code units)',xlabel='Time (code units)');a.set_title('(c) Resistive field vs upstream ideal proxy');a.grid(alpha=.23);a.legend(frameon=False)
a=ax[1,1];a.plot(D3.time,D3.mass_flux_out_in_ratio,color=blue,lw=1.8);a.axhline(1,color='.2',ls='--',lw=1.2);a.set(ylabel='Outflow / inflow mass-flux proxy',xlabel='Time (code units)');a.set_title('(d) Fixed control-volume flux ratio');a.grid(alpha=.23)
for a in ax.flat:a.axvline(10.7,color='.5',lw=1,ls=':')
fig.suptitle(r'Q3 driven inflow: finite-state interval $0\leq t\leq10.7$; boundary collapse follows',fontsize=14)
save(fig,'Q3_SP_diagnostics')

# Q6 modal figure: explicitly label time units and shorten its top title.
M=pd.read_csv(STUDY/'tearing_mode_growth_test/data/Q6_tearing_modes.csv')
fig,axs=plt.subplots(1,2,figsize=(9.3,4.0),constrained_layout=True);cc=plt.cm.tab10(np.arange(6))
for m,c in enumerate(cc,1):axs[0].plot(M.time,M[f'Az_m{m}'],label=f'm={m}',color=c,lw=1.5)
axs[0].set(xlabel='Time (code units)',ylabel=r'$|A_m|$ (native-face $B_x$ integral)',title='Fourier amplitude (linear)');axs[0].legend(ncol=2,frameon=False)
for m,c in enumerate(cc,1):axs[1].semilogy(M.time,np.maximum(M[f'Az_m{m}'],1e-12),label=f'm={m}',color=c,lw=1.5)
axs[1].axvline(33.5,color='.3',ls=':',lw=1,label='first persistent closed island');axs[1].set(xlabel='Time (code units)',ylabel=r'$|A_m|$',title='Fourier amplitude (log scale)');axs[1].legend(ncol=2,frameon=False)
fig.suptitle('Q6: native-face mode amplitudes at sheet center',fontsize=13);save(fig,'Q6_native_modes')

# Q6 width/current plot: only explicit code-time units are changed; data and
# interval annotations are preserved from the frozen time-series table.
T=pd.read_csv(SITE/'assets/data/Q6_plasmoid_timeseries.csv'); fig,axs=plt.subplots(2,1,figsize=(9.0,5.8),sharex=True,constrained_layout=True)
axs[0].plot(T.time,T.delta_J,color='#2166ac',lw=1.8,label=r'current HWHM proxy $\delta_J$');axs[0].plot(T.time,T.delta_B,color='#d87922',lw=1.7,label=r'field-slope width proxy $\delta_B$')
axs[0].axvspan(8.3,19.6,color='.8',alpha=.25);axs[0].text(14,.29,'localized interval\n(no thinning)',ha='center',va='center',fontsize=9,
  bbox={'facecolor':'white','edgecolor':'none','alpha':.82,'pad':2.5});axs[0].set_ylabel('Half-width (code length)');axs[0].legend(frameon=False,loc='upper left')
axs[1].plot(T.time,T.Jz_max,color='#8b2e2e',lw=1.8,label=r'$\max |J_z|$');axr=axs[1].twinx();valid=np.isfinite(T.aspect_L_over_delta);axr.plot(T.time[valid],T.aspect_L_over_delta[valid],color='#27865b',lw=1.5,label='current aspect proxy')
axs[1].set_ylabel(r'$\max |J_z|$');axr.set_ylabel('Current aspect proxy');axs[1].set_xlabel('Time (code units)');axs[0].set_title('Q6: sheet width and current evolution');axs[1].grid(alpha=.22)
hh,ll=axs[1].get_legend_handles_labels();h2,l2=axr.get_legend_handles_labels();axs[1].legend(hh+h2,ll+l2,frameon=False,loc='upper right',ncol=2,fontsize=8.5)
save(fig,'Q6_width_current_history')
print('Regenerated five dashboard figures from frozen diagnostics with explicit time units and Q1/Q2 overlap markers.')
