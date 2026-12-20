"""Redraws pmos_load/images/lookup_curves.png, tb_pmos_load.png and
tb_characterisation_nmos_pmos.png from the .vcsv files in pmos_load/data.
Usage: python figures.py [data_dir] [image_dir]   (needs numpy, matplotlib, schemdraw)
"""
import sys, os, re, glob
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import schemdraw
import schemdraw.elements as elm

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'data')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'images')
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- lookup data
def load(path):
    lines = open(path).read().splitlines()
    Ls = [float(x) for x in re.findall(r'\(L=([0-9.e+-]+)\)', lines[1])]
    rows = [l for l in lines if l and not l.startswith(';')]
    d = np.array([[float(v) for v in r.split(',')] for r in rows])
    return Ls, d

def col(F, L):
    i = F[0].index(L)
    return F[1][:, 2*i], F[1][:, 2*i+1]

def dev(name):
    f = lambda q: load(os.path.join(DATA, f'{name}_{q}_10u.vcsv'))
    return dict(gmid=f('gmoverid'), gm=f('gm'), gds=f('gds'), cgg=f('cgg'), cdd=f('cdd'))

D = {'NMOS': dev('NMOS'), 'PMOS': dev('PMOS')}
LS = [180e-9, 360e-9, 720e-9, 2e-6]
LABEL = {180e-9: 'L = 180 nm', 360e-9: 'L = 360 nm', 720e-9: 'L = 720 nm', 2e-6: 'L = 2 µm'}
COL = {180e-9: '#84b9f3', 360e-9: '#338ced', 720e-9: '#1b64be', 2e-6: '#0e3d7e'}
TXT, TXT2, GRID = '#191919', '#666666', '#e6e6e6'

def curves(d, L):
    x, gmid = col(d['gmid'], L)
    _, gm = col(d['gm'], L); _, gds = col(d['gds'], L)
    _, cgg = col(d['cgg'], L); _, cdd = col(d['cdd'], L)
    idw = gm / gmid / 10.0            # A per µm  (W = 10 µm)
    m = (gmid > 4) & (gmid < 26)
    return dict(gmid=gmid[m], gg=(gm/gds)[m], idw=(idw*1e6)[m], tau=(cdd/gm*1e12)[m],
                ft=(gm/(2*np.pi*cgg)/1e9)[m])

def at(x, y, t):
    o = np.argsort(x); return float(np.interp(t, x[o], y[o]))

panels = [('gg', 'gm/gds (intrinsic gain)', 'linear'),
          ('idw', 'ID/W (µA/µm)', 'log'),
          ('tau', 'Cdd/gm (ps)', 'log'),
          ('ft', 'fT (GHz)', 'log')]

plt.rcParams.update({'font.size': 11, 'axes.edgecolor': TXT2, 'axes.labelcolor': TXT,
                     'xtick.color': TXT2, 'ytick.color': TXT2, 'font.family': 'DejaVu Sans'})
fig, axes = plt.subplots(2, 4, figsize=(17, 8.2), sharex=True)
for r, name in enumerate(['NMOS', 'PMOS']):
    for c, (key, ylabel, scale) in enumerate(panels):
        ax = axes[r, c]
        for L in LS:
            cv = curves(D[name], L)
            ax.plot(cv['gmid'], cv[key], color=COL[L], lw=2, label=LABEL[L])
        cv = curves(D[name], 360e-9)
        y = at(cv['gmid'], cv[key], 10)
        ax.plot([10], [y], 'o', ms=8, mfc='white', mec=TXT, mew=2, zorder=5)
        ax.annotate(f'{y:.3g}', (10, y), xytext=(8, -14 if key in ('gg',) else 6),
                    textcoords='offset points', color=TXT, fontsize=10)
        ax.axvline(10, color=TXT2, lw=1, ls=(0, (4, 3)), zorder=0)
        ax.set_yscale(scale)
        ax.grid(True, which='major', color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
        if r == 0:
            ax.set_title(ylabel, color=TXT, fontsize=12)
        if c == 0:
            ax.set_ylabel(name, color=TXT, fontsize=13, fontweight='bold')
        if r == 1:
            ax.set_xlabel('gm/ID (1/V)')
# share y between NMOS and PMOS for each quantity
for c in range(4):
    lo = min(axes[0, c].get_ylim()[0], axes[1, c].get_ylim()[0])
    hi = max(axes[0, c].get_ylim()[1], axes[1, c].get_ylim()[1])
    if panels[c][2] == 'linear':
        lo = 0
    for r in range(2):
        axes[r, c].set_ylim(lo, hi)
h, l = axes[0, 0].get_legend_handles_labels()
from matplotlib.lines import Line2D
h.append(Line2D([], [], marker='o', ls='none', ms=8, mfc='white', mec=TXT, mew=2))
l.append('design point (360 nm, gm/ID = 10)')
fig.legend(h, l, loc='upper center', ncol=5, frameon=False, fontsize=11, bbox_to_anchor=(0.5, 1.0))
fig.text(0.5, 0.005, 'gpdk180 v3.3 (section=stat, 27 °C), W = 10 µm, |VDS| = 0.9 V, VSB = 0. '
         'Lengths 540 nm and 1 µm were also swept; they are in the tables.', ha='center', color=TXT2, fontsize=10)
fig.tight_layout(rect=(0, 0.02, 1, 0.95))
fig.savefig(os.path.join(OUT, 'lookup_curves.png'), dpi=150)
print('lookup ok')

# ---------------------------------------------------------------- schematics
GY = -3.0

def nfet(d, at, gate_left):
    Q = elm.NFet(bulk=True)
    if gate_left:
        Q = Q.reverse()
    Q = Q.theta(0).anchor('drain').at(at)
    d += Q
    s = 0.6 if gate_left else -0.6
    d += elm.Line().at(Q.bulk).right(s) if gate_left else elm.Line().at(Q.bulk).left(0.6)
    d += elm.Line().down(0.75)
    d += elm.Line().to(Q.source)
    return Q

def pfet(d, at, gate_left):
    Q = elm.PFet(bulk=True)
    if gate_left:
        Q = Q.reverse()
    Q = Q.theta(0).anchor('source').at(at)
    d += Q
    d += elm.Line().at(Q.bulk).right(0.6) if gate_left else elm.Line().at(Q.bulk).left(0.6)
    d += elm.Line().up(0.75)
    d += elm.Line().to(Q.source)
    return Q

def gnd(d, p):
    d += elm.Line().at(p).to((p[0], GY))
    d += elm.Ground()

def amp_bench(path):
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=12, unit=2.5, color='black', lw=1.4, margin=0.6)
        RAIL = 3.2
        # PM0 (load), gate on the left
        P0 = pfet(d, (0, 2.0), gate_left=True)
        d += elm.Line().at(P0.source).to((0, RAIL))
        d += elm.Label().at((0.9, 1.25)).label('PM0  W = 23 µm\nL = 360 nm', halign='left')
        # PM1 (diode), gate on the right, facing PM0
        P1 = pfet(d, (-4.2, 2.0), gate_left=False)
        d += elm.Line().at(P1.source).to((-4.2, RAIL))
        d += elm.Label().at((-5.1, 1.25)).label('PM1  W = 23.8 µm\nL = 360 nm', halign='right')
        # gate line Vbp
        d += elm.Line().at(P1.gate).to(P0.gate)
        g = ((P1.gate[0] + P0.gate[0]) / 2, P0.gate[1])
        d += elm.Dot().at(g)
        d += elm.Label().at((g[0], g[1] + 0.4)).label('Vbp', halign='center')
        # diode connection: PM1 drain to Vbp
        d += elm.Line().at(P1.drain).down(0.4)
        k = d.here
        d += elm.Dot()
        d += elm.Line().right(g[0] - k[0])
        d += elm.Line().to(g)
        # Iref from Vbp node to ground (current flows downward)
        d += elm.SourceI().at(k).down(2.2).label('I5\nIref = 65.1 µA', loc='top', ofst=0.3)
        gnd(d, d.here)
        # output node and NM0
        d += elm.Line().at(P0.drain).down(0.5)
        n = d.here
        d += elm.Dot()
        N0 = nfet(d, (0, n[1] - 0.5), gate_left=False)
        d += elm.Line().at(n).to(N0.drain)
        d += elm.Label().at((-0.9, N0.gate[1] - 1.0)).label('NM0  W = 4.55 µm\nL = 360 nm', halign='right')
        gnd(d, N0.source)
        # input source on the right of NM0
        d += elm.Line().at(N0.gate).right(1.8)
        gi = d.here
        d += elm.Dot()
        d += elm.Label().at((gi[0], gi[1] + 0.45)).label('V_gs', halign='center')
        d += elm.SourceV().at((gi[0], GY)).to(gi).label('V0\nDC = 653.443 mV\nAC = 1', loc='bottom', ofst=0.3)
        d += elm.Ground().at((gi[0], GY))
        # load capacitor
        d += elm.Line().at(n).right(7.8)
        c = d.here
        d += elm.Dot()
        d += elm.Label().at((c[0], c[1] + 0.45)).label('Vout', halign='center')
        d += elm.Capacitor().at(c).to((c[0], GY)).label('C0\n1 pF', loc='bottom', ofst=0.3)
        d += elm.Ground().at((c[0], GY))
        # supply
        d += elm.Line().at((-4.2, RAIL)).to((0, RAIL))
        d += elm.Line().at((-4.2, RAIL)).left(3.3)
        v = d.here
        d += elm.Dot().at((0, RAIL))
        d += elm.Label().at((-2.1, RAIL + 0.4)).label('V_dd', halign='center')
        d += elm.SourceV().at((v[0], GY)).to(v).label('V1\n1.8 V', loc='top', ofst=0.3)
        d += elm.Ground().at((v[0], GY))
        d.save(path, dpi=200)

def char_bench(path):
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=12, unit=2.5, color='black', lw=1.4, margin=0.6)
        # NMOS bench
        N = nfet(d, (0, 0), gate_left=True)
        gnd(d, N.source)
        d += elm.Label().at((0.9, -0.75)).label('NM0 (nmos1)\nW = 10 µm', halign='left')
        d += elm.Line().at(N.gate).left(1.8)
        g = d.here
        d += elm.SourceV().at((g[0], GY)).to(g).label('Vg: 0 → 1.8 V\n10 mV steps', loc='top', ofst=0.3)
        d += elm.Ground().at((g[0], GY))
        d += elm.Line().at(N.drain).up(0.8)
        t = d.here
        d += elm.Line().right(4.2)
        r = d.here
        d += elm.SourceV().at((r[0], GY)).to(r).label('VD = 0.9 V', loc='bottom', ofst=0.3)
        d += elm.Ground().at((r[0], GY))
        # PMOS bench, shifted right
        X = 14.0
        P = pfet(d, (X, 0.5), gate_left=True)
        d += elm.Label().at((X + 0.9, -0.25)).label('PM0 (pmos1)\nW = 10 µm', halign='left')
        d += elm.Line().at(P.source).up(0.6)
        s = d.here
        d += elm.Line().right(4.2)
        r2 = d.here
        d += elm.SourceV().at((r2[0], GY)).to(r2).label('VS = VB = 1.8 V', loc='bottom', ofst=0.3)
        d += elm.Ground().at((r2[0], GY))
        d += elm.Line().at(P.drain).to((X, -1.3))
        dn = d.here
        d += elm.SourceV().at((X, GY)).to(dn).label('VD = 0.9 V', loc='bottom', ofst=0.3)
        d += elm.Ground().at((X, GY))
        d += elm.Line().at(P.gate).left(1.8)
        g2 = d.here
        d += elm.SourceV().at((g2[0], GY)).to(g2).label('Vg: 0 → 1.8 V\n10 mV steps', loc='top', ofst=0.3)
        d += elm.Ground().at((g2[0], GY))
        d.save(path, dpi=200)

amp_bench(os.path.join(OUT, 'tb_pmos_load.png'))
char_bench(os.path.join(OUT, 'tb_characterisation_nmos_pmos.png'))
print('schematics ok')
