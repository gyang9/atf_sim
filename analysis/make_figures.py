#!/usr/bin/env python3
"""Figures for the ATF converter Geant4 study.

Reads the CSVs exported by exporth.C plus the .meta file (primary count) and
produces, per condition (mode):
  - energy spectra  dN/dE  [1/(e- MeV)]   (all species overlaid)
  - angular distr.  dN/dOmega [1/(e- sr)] (all species overlaid)
  - 2D double-differential  d2N/dE dcos(theta)  for the key species
plus a physics-list cross-check (mode "crosscheck"). The geometry+trajectory
schematic is in geometry_fig.py.

Usage: make_figures.py gamma | neutron | crosscheck
Input/output directories default to ../out and ../figures; override with the
OUTDIR and FIGDIR environment variables.

All spectra are the emitted radiation field on a 30 cm vacuum sphere around the
target, so they equal the intrinsic source term per primary electron.
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.environ.get("OUTDIR", os.path.join(HERE, "..", "out"))
FIG  = os.environ.get("FIGDIR", os.path.join(HERE, "..", "figures"))
os.makedirs(FIG, exist_ok=True)

SP_NAME = ["gamma", "neutron", "e-", "e+", "proton", "other"]
SP_LAB  = [r"$\gamma$", "neutron", r"$e^-$", r"$e^+$", "proton", "other"]
SP_COL  = ["#e8a33d", "#2c6fbb", "#3a9d4e", "#d64d4d", "#8a5cc7", "#888888"]

plt.rcParams.update({
    "figure.dpi": 140, "font.size": 15, "font.weight": "bold",
    "axes.titlesize": 15.5, "axes.titleweight": "bold", "figure.autolayout": False,
    "axes.labelsize": 17, "axes.labelweight": "bold",
    "xtick.labelsize": 14, "ytick.labelsize": 14,
    "legend.fontsize": 14, "legend.title_fontsize": 14,
    "axes.grid": True, "grid.alpha": 0.28, "axes.axisbelow": True,
    "axes.linewidth": 1.4, "legend.framealpha": 0.92, "lines.linewidth": 2.3,
})
BLEG = {"weight": "bold", "size": 14}       # bold legend entries
BLEGT = {"weight": "bold", "size": 14}      # bold legend title

def load_meta(stem):
    n = None
    with open(f"{stem}.meta") as f:
        for line in f:
            if line.startswith("nevents"):
                n = int(line.split()[1])
    return n

def load_csv(path):
    return np.genfromtxt(path, delimiter=",", names=True)

def by_species(d):
    """return dict spec-> (lo, hi, counts) arrays."""
    out = {}
    cols = d.dtype.names
    lo, hi, cnt = cols[1], cols[2], cols[3]
    for s in range(6):
        m = d["spec"] == s
        out[s] = (d[lo][m], d[hi][m], d[cnt][m])
    return out

# ---------------------------------------------------------------- energy
def fig_energy(stem, title, tag, ymin=None):
    N = load_meta(stem)
    d = by_species(load_csv(f"{stem}_energy.csv"))
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    ntot = {}
    for s in range(6):
        lo, hi, c = d[s]
        tot = c.sum()
        ntot[s] = tot
        if tot < 5:            # skip essentially-empty species
            continue
        dE = hi - lo
        ctr = np.sqrt(lo * hi)               # geometric center (log bins)
        y = c / (N * dE)                      # 1/(e- MeV)
        m = c > 0
        ax.plot(ctr[m], y[m], drawstyle="steps-mid", lw=1.8,
                color=SP_COL[s], label=f"{SP_LAB[s]}  ({tot/N:.2e}/e$^-$)")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("kinetic energy  [MeV]")
    ax.set_ylabel(r"$dN/dE$  per primary $e^-$   [1/(e$^-\!\cdot$MeV)]")
    ax.set_title(title)
    if ymin: ax.set_ylim(bottom=ymin)
    ax.legend(title="species (yield/e$^-$)", loc="lower left", prop=BLEG,
              title_fontproperties=BLEGT)
    ax.text(0.99, 0.02, f"{N:,} primaries · vacuum · 30 cm sphere",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color="gray")
    fig.tight_layout(); fig.savefig(f"{FIG}/energy_{tag}.png"); plt.close(fig)
    return ntot

# ---------------------------------------------------------------- angular
def fig_angular(stem, title, tag):
    N = load_meta(stem)
    d = by_species(load_csv(f"{stem}_costheta.csv"))
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    for s in range(6):
        clo, chi, c = d[s]
        tot = c.sum()
        if tot < 20:
            continue
        cc = 0.5 * (clo + chi)
        th = np.degrees(np.arccos(cc))
        dOmega = 2 * np.pi * (chi - clo)      # integrate over phi
        y = c / (N * dOmega)                   # 1/(e- sr)
        order = np.argsort(th)
        ax.plot(th[order], y[order], "-o", ms=3, lw=1.6,
                color=SP_COL[s], label=f"{SP_LAB[s]}")
    ax.set_yscale("log")
    ax.set_xlim(0, 180); ax.set_xticks(range(0, 181, 30))
    ax.set_xlabel(r"polar angle $\theta$ from beam axis  [deg]")
    ax.set_ylabel(r"$dN/d\Omega$  per primary $e^-$   [1/(e$^-\!\cdot$sr)]")
    ax.set_title(title)
    ax.axvline(90, color="k", ls=":", lw=0.8, alpha=0.5)
    ax.legend(loc="upper right", prop=BLEG)
    ax.text(0.5, 0.02, "0$^\\circ$ = forward (downstream)   90$^\\circ$ = transverse",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=11,
            fontweight="bold", color="gray")
    fig.tight_layout(); fig.savefig(f"{FIG}/angular_{tag}.png"); plt.close(fig)

# ---------------------------------------------------------------- 2D map
def fig_ecmap(stem, spec, title, tag):
    N = load_meta(stem)
    d = load_csv(f"{stem}_ecmap.csv")
    m = d["spec"] == spec
    if m.sum() == 0:
        return
    elo, ehi = d["elow"][m], d["ehigh"][m]
    clo, chi = d["clow"][m], d["chigh"][m]
    cnt = d["counts"][m]
    eedges = np.unique(np.concatenate([elo, ehi]))
    cedges = np.unique(np.concatenate([clo, chi]))
    H = np.zeros((len(eedges) - 1, len(cedges) - 1))
    ei = np.searchsorted(eedges, elo, side="right") - 1
    ci = np.searchsorted(cedges, clo, side="right") - 1
    for e, c, v in zip(ei, ci, cnt):
        H[e, c] += v
    # normalize: d2N/(dcos dlnE) per e-  -> just show counts/e- density
    dcos = np.diff(cedges)[None, :]
    dE   = np.diff(eedges)[:, None]
    dens = H / (N * dE * dcos)
    dens = np.ma.masked_where(dens <= 0, dens)
    theta_edges = np.degrees(np.arccos(cedges))
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    pcm = ax.pcolormesh(eedges, theta_edges, dens.T, norm=LogNorm(), cmap="viridis")
    ax.set_xscale("log")
    ax.set_xlabel("kinetic energy  [MeV]")
    ax.set_ylabel(r"polar angle $\theta$  [deg]")
    ax.set_ylim(0, 180); ax.set_yticks(range(0, 181, 30))
    ax.set_title(title)
    cb = fig.colorbar(pcm, ax=ax)
    cb.set_label(r"$d^2N/(dE\,d\Omega)\cdot 2\pi$  [1/(e$^-$ MeV sr)] (log)")
    fig.tight_layout(); fig.savefig(f"{FIG}/ecmap_{tag}.png"); plt.close(fig)

# ---------------------------------------------------------------- cross-check
def fig_crosscheck(stemA, labA, stemB, labB, spec, title, tag):
    """overlay one species' energy spectrum from two physics lists."""
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    for stem, lab, col, ls in [(stemA, labA, "#2c6fbb", "-"), (stemB, labB, "#d64d4d", "--")]:
        N = load_meta(stem)
        d = by_species(load_csv(f"{stem}_energy.csv"))
        lo, hi, c = d[spec]
        dE = hi - lo; ctr = np.sqrt(lo * hi)
        y = c / (N * dE); m = c > 0
        ax.plot(ctr[m], y[m], drawstyle="steps-mid", lw=1.8, color=col, ls=ls,
                label=f"{lab}  ({c.sum()/N:.2e}/e$^-$)")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("kinetic energy  [MeV]")
    ax.set_ylabel(r"$dN/dE$  per primary $e^-$   [1/(e$^-\!\cdot$MeV)]")
    ax.set_title(title)
    ax.legend(title="physics list (yield/e$^-$)", loc="lower center", prop=BLEG,
              title_fontproperties=BLEGT)
    fig.tight_layout(); fig.savefig(f"{FIG}/crosscheck_{tag}.png"); plt.close(fig)

# ---------------------------------------------------------------- yields table
def yields(stem):
    N = load_meta(stem)
    d = by_species(load_csv(f"{stem}_energy.csv"))
    return N, {s: d[s][2].sum() for s in range(6)}

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "gamma"
    if mode == "gamma":
        fig_energy(f"{OUT}/gamma", "Gamma mode: emitted energy spectra", "gamma")
        fig_angular(f"{OUT}/gamma", "Gamma mode: angular distributions", "gamma")
        fig_ecmap(f"{OUT}/gamma", 0, "Gamma mode: photon yield vs energy and angle", "gamma_photon")
    elif mode == "neutron":
        fig_energy(f"{OUT}/neutron", "Neutron mode: emitted energy spectra", "neutron")
        fig_angular(f"{OUT}/neutron", "Neutron mode: angular distributions", "neutron")
        fig_ecmap(f"{OUT}/neutron", 1, "Neutron mode: neutron yield vs energy and angle", "neutron_n")
    elif mode == "crosscheck":
        # needs both out/neutron.* and out/neutron_shld.*
        fig_crosscheck(f"{OUT}/neutron", "QGSP_BIC_HP", f"{OUT}/neutron_shld", "Shielding", 1,
                       "Photoneutron spectrum: physics-list cross-check", "neutron")
    print("done", mode)
