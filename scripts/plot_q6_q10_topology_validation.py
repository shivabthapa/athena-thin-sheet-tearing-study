from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
S=Path(__file__).resolve().parents[1]; root=S.parent; out=S/'assets/figures'
plt.rcParams.update({'font.family':'serif','mathtext.fontset':'stix','font.size':10,'axes.labelsize':11,'xtick.labelsize':9,'ytick.labelsize':9})
fig,axs=plt.subplots(2,1,figsize=(12.2,6.0),constrained_layout=True)
sets=[('Q6',root/'analysis/Q6_representative_maps.npz',[(1.,.43063,'X'),(1.,3.99438,'O'),(1.,4.00517,'O'),(1.,7.56937,'X')]),('Q10',root/'analysis/Q10_representative_maps.npz',[(1.00644,.45006,'X'),(1.00733,3.95508,'O'),(1.00733,4.02714,'O'),(1.00759,7.56537,'X')])]
for ax,(name,path,pts) in zip(axs,sets):
 z=np.load(path);i=int(np.argmin(abs(z['times']-37.5)));J=z['Jz'][i];A=z['Az'][i];x=z['x'];y=z['y']
 im=ax.pcolormesh(y,x,J.T,shading='auto',cmap='RdBu_r',vmin=-14,vmax=14,rasterized=True)
 # Contours bracket the measured O-to-X flux interval (about 4.4e-3), not the full domain range.
 ax.contour(y,x,A.T,levels=np.linspace(.3930,.39645,12),colors='#101820',linewidths=.62,alpha=.88)
 for xx,yy,c in pts:
  ax.plot(yy,xx,marker='x' if c=='X' else 'o',ms=6.5 if c=='X' else 5.0,mew=1.4,mfc='none',mec='white' if c=='X' else '#ffe16b',color='white' if c=='X' else '#ffe16b')
 ax.set_xlim(0,8);ax.set_ylim(0,2);ax.set_aspect('equal');ax.set(xlabel='$y$ (outflow; code length)',ylabel='$x$ (inflow; code length)',title=f'{name} at $t\\simeq37.5$: $J_z$ with selected $A_z$ contours')
 ax.tick_params(direction='in')
cb=fig.colorbar(im,ax=axs,pad=.02,shrink=.90);cb.set_label('$J_z$ (code units)')
fig.savefig(out/'Q6_Q10_topology_validation.pdf');fig.savefig(out/'Q6_Q10_topology_validation.png',dpi=260);plt.close(fig)
