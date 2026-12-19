"""Plot the gm/ID lookup curves from the Virtuoso .vcsv exports in data/.

Columns in each file are (x, y) pairs for L = 180n, 1u, 360n, 540n.
Run from anywhere: python scripts/plot_lookup_curves.py
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
up=str(ROOT/'data')+'/'
def load(p):
    rows=[l.strip() for l in open(up+p) if l.strip() and not l.startswith(';')]
    return np.array([[float(v) for v in r.split(',')] for r in rows])
order=[0,2,3,1]; names={0:'L = 180 nm',1:'L = 1 µm',2:'L = 360 nm',3:'L = 540 nm'}
cols={0:'#0b3d91',2:'#3f72c4',3:'#7ea6e0',1:'#a9c3ec'}
gds=load('gm_id_gds.vcsv'); idw=load('gm_id_idw.vcsv'); ft=load('gm_id_ft.vcsv'); vgs=load('gm_id.vcsv')
plt.rcParams.update({'font.size':11,'axes.edgecolor':'#333','axes.labelcolor':'black','xtick.color':'black','ytick.color':'black'})
fig,ax=plt.subplots(2,2,figsize=(11,8.5))
def plot(a,d,ylab,title,log=False,xv=True):
    for k in order:
        x=d[:,2*k]; y=d[:,2*k+1]
        a.plot(x,y,color=cols[k],lw=1.8,label=names[k])
    a.set_ylabel(ylab); a.set_title(title,loc='left',fontsize=12)
    if log: a.set_yscale('log')
    a.grid(True,which='major',color='#dddddd',lw=0.6)
    a.set_xlabel('gm/ID (1/V)' if xv else 'VGS (V)')
plot(ax[0,0],gds,'gm/gds (V/V)','Intrinsic gain vs gm/ID')
ax[0,0].axhline(30,color='black',ls='--',lw=1); ax[0,0].text(29,24,'target gm/gds = 30',ha='right',va='top',fontsize=10)
ax[0,0].set_xlim(0,30); ax[0,0].set_ylim(0,360)
plot(ax[0,1],idw,'ID/W (µA/µm)','Current density vs gm/ID',log=True); ax[0,1].set_xlim(0,30); ax[0,1].set_ylim(1e-2,1e3)
f2=ft.copy()
for k in range(4): f2[:,2*k+1]=f2[:,2*k+1]/1e9
plot(ax[1,0],f2,'fT (GHz)','Transit frequency vs gm/ID',log=True); ax[1,0].set_xlim(0,30); ax[1,0].set_ylim(1e-2,60)
ax[1,0].axhline(0.1,color='black',ls='--',lw=1); ax[1,0].text(1,0.12,'GBW = 100 MHz',ha='left',fontsize=10)
plot(ax[1,1],vgs,'gm/ID (1/V)','gm/ID vs VGS',xv=False); ax[1,1].set_xlim(0,1.8); ax[1,1].set_ylim(0,32)
# chosen point
def at(d,k,t):
    x=d[:,2*k]; y=d[:,2*k+1]; o=np.argsort(x); return float(np.interp(t,x[o],y[o]))
pt=dict(marker='o',ms=7,mfc='white',mec='black',mew=1.5,zorder=5)
ax[0,0].plot(10,at(gds,0,10),**pt); ax[0,0].annotate('chosen: 180 nm, gm/ID = 10\ngm/gds ≈ 40',(10,at(gds,0,10)),(16,62),fontsize=10,arrowprops=dict(arrowstyle='-',color='black',lw=0.8))
ax[0,1].plot(10,at(idw,0,10),**pt); ax[0,1].annotate('28.3 µA/µm',(10,at(idw,0,10)),(13,150),fontsize=10,arrowprops=dict(arrowstyle='-',color='black',lw=0.8))
ax[1,0].plot(10,at(f2,0,10),**pt); ax[1,0].annotate('≈ 24 GHz',(10,at(f2,0,10)),(14,35),fontsize=10,arrowprops=dict(arrowstyle='-',color='black',lw=0.8))
xv=np.column_stack([vgs[:,1],vgs[:,0]]); v10=at(xv,0,10)
ax[1,1].plot(v10,10,**pt); ax[1,1].annotate(f'VGS ≈ {v10:.3f} V',(v10,10),(0.95,16),fontsize=10,arrowprops=dict(arrowstyle='-',color='black',lw=0.8))
h,l=ax[0,0].get_legend_handles_labels()
fig.legend(h,l,loc='lower center',ncol=4,frameon=False)
fig.suptitle('gpdk180 nmos1 lookup curves (W = 10 µm, VDS = 0.9 V, 27 °C)',x=0.02,ha='left',fontsize=13)
fig.tight_layout(rect=(0,0.05,1,0.96))
fig.savefig(ROOT/'images'/'lookup_curves.png',dpi=150)
print('ok')
