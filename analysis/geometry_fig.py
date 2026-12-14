#!/usr/bin/env python3
"""Geometry + real Geant4 trajectory figure (z-x cross section).

Draws the exact simulated geometry (converter stack, diamond sample, 30 cm
scoring sphere) to scale and overlays trajectory step points logged by
SteppingAction. Two panels: full scale (source -> sphere) and a zoom on the
converter shower.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.lines import Line2D

plt.rcParams.update({
    "figure.dpi": 140, "font.size": 15, "font.weight": "bold",
    "axes.titlesize": 17, "axes.titleweight": "bold",
    "axes.labelsize": 16, "axes.labelweight": "bold",
    "xtick.labelsize": 13, "ytick.labelsize": 13,
    "legend.fontsize": 13, "legend.title_fontsize": 14, "axes.linewidth": 1.4,
})

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.environ.get("OUTDIR", os.path.join(HERE, "..", "out"))
FIG  = os.environ.get("FIGDIR", os.path.join(HERE, "..", "figures"))

# pdg -> (color, linewidth, zorder, label)
STYLE = {
    22:   ("#e8a33d", 0.5, 2, r"$\gamma$"),
    11:   ("#3a9d4e", 0.5, 3, r"$e^-$"),
    -11:  ("#d64d4d", 0.6, 4, r"$e^+$"),
    2112: ("#2c6fbb", 1.1, 6, "neutron"),
    2212: ("#8a5cc7", 1.0, 5, "proton"),
}

def load_traj(path):
    d = np.genfromtxt(path)
    if d.ndim == 1:
        d = d[None, :]
    return d  # cols: eid pdg parentID x1 z1 x2 z2 KE

def draw_tracks(ax, d, zlim, xlim, lw_scale=1.0, only=None, alpha=0.55):
    for row in d:
        pdg = int(row[1])
        if pdg not in STYLE:
            continue
        if only is not None and pdg not in only:
            continue
        x1, z1, x2, z2 = row[3], row[4], row[5], row[6]
        if max(z1, z2) < zlim[0] or min(z1, z2) > zlim[1]:
            continue
        if max(x1, x2) < xlim[0] or min(x1, x2) > xlim[1]:
            continue
        col, lw, zo, _ = STYLE[pdg]
        ax.plot([z1, z2], [x1, x2], color=col, lw=lw * lw_scale, alpha=alpha,
                zorder=zo, solid_capstyle="round")

def geom_patches(ax, mode):
    """draw converter stack + sample (mm) as seen in z-x plane."""
    if mode == "gamma":
        # W 6mm centered at 0, radius 15mm ; sample diamond 12mm cube at z=100 (traj), fwd
        ax.add_patch(Rectangle((-3, -15), 6, 30, fc="#b98a3a", ec="k", lw=0.8, label="W radiator 6 mm"))
        ax.add_patch(Rectangle((100-6, -6), 12, 12, fc="#6fc7e8", ec="k", lw=0.8, alpha=0.85))
        ax.text(0, 19, "W 6 mm", ha="center", fontsize=12, clip_on=True)
        ax.text(100, 12, "diamond\nsample", ha="center", fontsize=12, clip_on=True)
    else:
        # W 5mm at 0..? centered origin; Be 20mm downstream; sample at 90 deg (x=100)
        ax.add_patch(Rectangle((-2.5, -15), 5, 30, fc="#b98a3a", ec="k", lw=0.8, label="W radiator 5 mm"))
        ax.add_patch(Rectangle((2.5, -15), 20, 30, fc="#3a9d4e", ec="k", lw=0.8, alpha=0.55, label="Be converter 20 mm"))
        ax.add_patch(Rectangle((-6, 100-6), 12, 12, fc="#6fc7e8", ec="k", lw=0.8, alpha=0.85))
        ax.text(0, 19, "W", ha="center", fontsize=12, clip_on=True)
        ax.text(13, 19, "Be", ha="center", fontsize=12, clip_on=True)
        ax.text(20, 100, "diamond sample\n(90$^\\circ$, 10 cm)", ha="left", va="center", fontsize=12, clip_on=True)

def make(mode, traj, energy_label):
    d = load_traj(traj)
    ctx = d[d[:, 0] < 8]                       # first 8 events for EM context
    neu = d[np.isin(d[:, 1], [2112, 2212])]    # all neutron/proton tracks
    fig, (axF, axZ) = plt.subplots(1, 2, figsize=(13, 6.2),
                                   gridspec_kw={"width_ratios": [1.15, 1]})

    # ---- full-scale panel ----
    R = 300.0
    axF.add_patch(Circle((0, 0), R, fill=False, ec="#555", ls="--", lw=1.2))
    axF.text(R*np.cos(np.radians(38)), R*np.sin(np.radians(38)), " 30 cm scoring sphere\n (source term)",
             fontsize=12, color="#555", va="bottom")
    # beam arrow
    axF.annotate("", xy=(-40, 0), xytext=(-140, 0),
                 arrowprops=dict(arrowstyle="-|>", color="k", lw=2))
    axF.text(-140, 12, f"{energy_label} e$^-$ beam", fontsize=13)
    draw_tracks(axF, ctx, (-330, 330), (-330, 330), alpha=0.35)
    draw_tracks(axF, neu, (-330, 330), (-330, 330), only={2112, 2212}, alpha=0.95)
    geom_patches(axF, mode)
    axF.set_xlim(-340, 340); axF.set_ylim(-340, 340); axF.set_aspect("equal")
    axF.set_xlabel("z (beam axis)  [mm]"); axF.set_ylabel("x  [mm]")
    axF.set_title(f"{mode.capitalize()} mode: geometry + Geant4 tracks")

    # ---- zoom panel ----
    zl, xl = (-15, 130), (-70, 70)
    draw_tracks(axZ, ctx, zl, xl, lw_scale=1.6)
    draw_tracks(axZ, neu, zl, xl, lw_scale=1.6, only={2112, 2212}, alpha=0.95)
    geom_patches(axZ, mode)
    axZ.annotate("", xy=(-6, 0), xytext=(-14, 0),
                 arrowprops=dict(arrowstyle="-|>", color="k", lw=2))
    axZ.set_xlim(*zl); axZ.set_ylim(*xl); axZ.set_aspect("equal")
    axZ.set_xlabel("z  [mm]"); axZ.set_ylabel("x  [mm]")
    axZ.set_title("zoom on converter")

    handles = [Line2D([0], [0], color=STYLE[p][0], lw=2, label=STYLE[p][3])
               for p in (22, 11, -11, 2112, 2212)]
    axZ.legend(handles=handles, loc="upper right", title="particle",
               prop={"weight": "bold", "size": 13},
               title_fontproperties={"weight": "bold", "size": 14})
    fig.tight_layout()
    fig.savefig(f"{FIG}/geometry_{mode}.png", dpi=130)
    plt.close(fig)
    print("wrote", f"{FIG}/geometry_{mode}.png")

if __name__ == "__main__":
    make("gamma", f"{OUT}/traj_gamma.dat", "10 MeV")
    make("neutron", f"{OUT}/traj_neutron.dat", "75 MeV")
