#!/usr/bin/env python3
"""Normalize per-electron Geant4 yields to physical rates using the ATF beam
parameters, and compare to the deck's back-of-envelope estimates."""
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.environ.get("OUTDIR", os.path.join(HERE, "..", "out"))
QE   = 1.602176634e-19

SP = ["gamma", "neutron", "e-", "e+", "proton", "other"]

def meta(stem):
    for line in open(f"{stem}.meta"):
        if line.startswith("nevents"):
            return int(line.split()[1])

def yields(stem):
    d = np.genfromtxt(f"{stem}_energy.csv", delimiter=",", names=True)
    return {s: d["counts"][d["spec"] == s].sum() for s in range(6)}

def dNdOmega_at(stem, spec, cos_target):
    """dN/dOmega per e- [1/sr] at a given cos(theta)."""
    N = meta(stem)
    d = np.genfromtxt(f"{stem}_costheta.csv", delimiter=",", names=True)
    m = d["spec"] == spec
    clo, chi, c = d["clow"][m], d["chigh"][m], d["counts"][m]
    cc = 0.5 * (clo + chi)
    i = int(np.argmin(np.abs(cc - cos_target)))
    dOmega = 2 * np.pi * (chi[i] - clo[i])
    return c[i] / (N * dOmega)

def mean_energy(stem, spec):
    d = np.genfromtxt(f"{stem}_energy.csv", delimiter=",", names=True)
    m = d["spec"] == spec
    lo, hi, c = d["elow"][m], d["ehigh"][m], d["counts"][m]
    ctr = np.sqrt(lo * hi)
    return (ctr * c).sum() / max(c.sum(), 1)

def section(title):
    print("\n" + "=" * 74 + f"\n {title}\n" + "=" * 74)

# ---------------- gamma mode ----------------
def gamma():
    stem = f"{OUT}/gamma"
    if not os.path.exists(f"{stem}.meta"): return
    N = meta(stem); y = yields(stem)
    I = 0.6e-6                      # A  (100 bunch x 1nC x 6Hz)
    eps = I / QE                    # e-/s
    section("GAMMA MODE  10 MeV e- on 6 mm W   (I=0.6 uA -> %.3e e-/s)" % eps)
    print(f"  primaries simulated : {N:,}")
    for s in (0, 2, 3, 1):
        print(f"  {SP[s]:8s} yield = {y[s]/N:.3e} /e-   -> {y[s]/N*eps:.3e} /s"
              f"   <E>={mean_energy(stem,s):.2f} MeV")
    print(f"\n  photon rate  {y[0]/N*eps:.2e} gamma/s   (deck estimate 1e12-1e13)")
    nres = y[1]/N
    print(f"  residual photoneutrons {nres:.1e} n/e-  -> {nres*eps:.1e} n/s"
          f"   ({y[0]/max(y[1],1):.0f}x fewer than gamma; ~{nres/1.5e-2:.0e} of n-mode yield)")

# ---------------- neutron mode ----------------
def neutron():
    stem = f"{OUT}/neutron"
    if not os.path.exists(f"{stem}.meta"): return
    N = meta(stem); y = yields(stem)
    I = 1.2e-6                      # A  (200 bunch x 1nC x 6Hz)
    eps = I / QE
    rep = 6.0                       # Hz
    r = 10.0                        # cm (sample distance)
    section("NEUTRON MODE  75 MeV e- on W(5mm)+Be(20mm)  (I=1.2 uA -> %.3e e-/s)" % eps)
    print(f"  primaries simulated : {N:,}")
    for s in (1, 0, 2, 3, 4):
        if y[s] < 1: continue
        print(f"  {SP[s]:8s} yield = {y[s]/N:.3e} /e-   -> {y[s]/N*eps:.3e} /s"
              f"   <E>={mean_energy(stem,s):.2f} MeV")
    Yn = y[1]/N
    ns = Yn * eps
    print(f"\n  neutron yield {Yn:.2e} n/e-   (deck 1e-3..1e-2)")
    print(f"  total neutron source {ns:.2e} n/s   (deck 8e9..8e10)")
    # flux at 10 cm, 90 deg from actual angular distribution
    dO90 = dNdOmega_at(stem, 1, 0.0)          # 1/sr per e-
    flux90 = dO90 * eps / r**2                 # n/cm2/s
    dO0 = dNdOmega_at(stem, 1, 0.95)
    print(f"\n  dN/dOmega(90deg) = {dO90:.3e} n/(e- sr) ; forward/transverse = {dO0/dO90:.2f}")
    print(f"  neutron flux @10cm,90deg = {flux90:.2e} n/cm2/s   (deck 6e6..6e7)")
    print(f"    fluence/train (/{rep:.0f}Hz) = {flux90/rep:.2e} n/cm2   (deck 1e6..1e7)")
    print(f"    1 h fluence  = {flux90*3600:.2e} n/cm2   (deck 2e10..2e11)")
    print(f"    8 h fluence  = {flux90*3600*8:.2e} n/cm2   (deck 1.6e11..1.6e12)")
    # cross-check physics list
    sstem = f"{OUT}/neutron_shld"
    if os.path.exists(f"{sstem}.meta"):
        ys = yields(sstem); Ns = meta(sstem)
        print(f"\n  physics-list bracket (neutron yield /e-):")
        print(f"    QGSP_BIC_HP = {Yn:.2e}    Shielding = {ys[1]/Ns:.2e}"
              f"    ratio = {(ys[1]/Ns)/Yn:.2f}")

if __name__ == "__main__":
    gamma(); neutron()
    print()
