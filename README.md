# atf_sim

Geant4 simulation of the converter target for the pulsed gamma / fast-neutron
irradiation source proposed for the BNL Accelerator Test Facility (ATF)
(concept by L. Cultrera).

An electron beam hits a tungsten radiator, with a beryllium block behind it in
neutron mode. The code records everything that leaves the target (photons,
neutrons, electrons, positrons, protons) together with its kinetic energy and
emission angle. What you get out is the source term per beam electron, which
can then be scaled to rates, fluxes and fluences for whatever beam current and
sample position you like without rerunning anything.

| mode    | beam        | target                 | macro                | primaries |
|---------|-------------|------------------------|----------------------|-----------|
| gamma   | 10 MeV e-   | 6 mm W                 | `macros/gamma.mac`   | 2M        |
| neutron | 75 MeV e-   | 5 mm W + 20 mm Be      | `macros/neutron.mac` | 10M       |

In both cases the beam is mono-energetic, travels along +z, starts at
z = -20 mm and has a round Gaussian spot with sigma_r = 2.12 mm (5 mm FWHM).

![neutron mode geometry](figures/geometry_neutron.png)

A short write-up of the first results is in `report.pdf`.


## How it is set up

- The world is vacuum. The converter sits at the origin, the downstream side
  is +z.
- A thin spherical shell at r = 30 cm is the detector. Every track is counted
  once, on the step where it enters the shell. Because there is nothing but
  vacuum in between, the energy and direction at the shell are the energy and
  direction at emission.
- Polar angle theta is measured from +z, using the position where the track
  crosses the sphere. 0 deg is straight downstream, 90 deg is sideways,
  180 deg is back towards the gun.
- Physics: a Geant4 reference list (default `QGSP_BIC_HP`) with the EM part
  swapped for `G4EmStandardPhysics_option4`. Gamma-nuclear and high-precision
  neutron transport come with the reference list.
- The bunch structure is not simulated. Everything is per primary electron
  and the beam current is applied afterwards in `analysis/summary.py`.
- An optional diamond sample can be switched on (it is off for the standard
  runs so that it does not shadow the sphere).


## Requirements

- Geant4 11 with multithreading and the standard data sets installed
  (`-DGEANT4_INSTALL_DATA=ON`). G4NDL is needed for the HP neutron physics.
- CMake 3.16 or newer and a C++17 compiler
- ROOT 6, only used to dump the histograms to CSV
- Python 3 with numpy and matplotlib for the plots

Tested on Ubuntu 22.04 with Geant4 11.2.2, ROOT 6.32, g++ 11.4, Python 3.10,
numpy 1.26 and matplotlib 3.5. Nothing else has been tried.


## Build

```bash
source /usr/local/bin/geant4.sh        # wherever your Geant4 install is
git clone https://github.com/gyang9/atf_sim.git
cd atf_sim
mkdir build
cd build
cmake ..
make -j8
cd ..
```

The executable is `build/atf_sim`. Run everything from the top directory of
the repository, the macros and scripts use relative paths.


## Quick test

`examples/` has cut-down versions of the two production macros (100k and 200k
primaries) and the output they gave here, so you can check a fresh build in
under a minute.

```bash
mkdir -p out
THREADS=8 OUTFILE=out/gamma   SEED=11 ./build/atf_sim examples/gamma_lite.mac   > out/gamma.log
THREADS=8 OUTFILE=out/neutron SEED=12 ./build/atf_sim examples/neutron_lite.mac > out/neutron.log
tail -5 out/gamma.log
```

Near the end of each log there should be a line like

```
[RunAction] 100000 primaries -> out/gamma.root
```

On the machine used here (22 threads) the gamma run takes about 4 s and the
neutron run about 11 s, most of which is physics initialisation.

Then convert to CSV and print the yields:

```bash
root -b -q 'analysis/exporth.C("out/gamma.root","out/gamma")'
root -b -q 'analysis/exporth.C("out/neutron.root","out/neutron")'
python3 analysis/summary.py
```

Expected, within statistics:

```
  gamma    yield = 1.154e+00 /e-   -> 4.320e+12 /s   <E>=1.45 MeV      (gamma mode)
  neutron  yield = 1.555e-02 /e-   -> 1.165e+11 /s   <E>=1.34 MeV      (neutron mode)
```

The photon yield should agree to better than a percent. The neutron yield is
based on about 3000 neutrons, so expect a couple of percent scatter, and the
single-bin quantities such as the 90 deg flux move around by 10 to 20%.

If you don't have Geant4 at hand you can still try the analysis on the files
shipped in `examples/`:

```bash
OUTDIR=examples FIGDIR=/tmp/atf_figs python3 analysis/make_figures.py gamma
OUTDIR=examples FIGDIR=/tmp/atf_figs python3 analysis/make_figures.py neutron
OUTDIR=examples python3 analysis/summary.py
```

`examples/figures/` has two of the resulting plots for comparison.


## Running

```bash
THREADS=22 PHYSLIST=QGSP_BIC_HP OUTFILE=out/gamma SEED=1001 ./build/atf_sim macros/gamma.mac
```

Everything apart from the macro is passed through environment variables:

| variable   | default       | what it does |
|------------|---------------|--------------|
| `THREADS`  | 20            | number of worker threads |
| `PHYSLIST` | `QGSP_BIC_HP` | any Geant4 reference physics list name, e.g. `Shielding` |
| `OUTFILE`  | `atf_out`     | output name without extension, gives `OUTFILE.root` and `OUTFILE.meta` |
| `SEED`     | 1             | random seed |
| `TRAJFILE` | not set       | if set, step points are written to this text file (see below) |
| `TRAJMAX`  | 40            | number of events for which steps are logged |

Things to watch out for:

- The directory in `OUTFILE` has to exist already, Geant4 will not create it.
- The default of 20 threads is what suited the machine this was written on.
  Set `THREADS` to something sensible for yours.
- Starting `./build/atf_sim` without a macro opens an interactive session
  after executing `macros/vis_gamma.mac`.

The full set of runs (both modes, each with `QGSP_BIC_HP` and `Shielding`) is
in `run_prod.sh`:

```bash
./run_prod.sh > out/prod.log &
```

This writes `out/gamma`, `out/neutron`, `out/gamma_shld` and
`out/neutron_shld` (`.root`, `.meta`, `.log`). It took 37 minutes in total
with 22 threads: half a minute for each gamma run and about 18 minutes for
each neutron run. Edit the `geant4.sh` path at the top of the script first if
yours is somewhere else.

### Macros

| file | purpose |
|------|---------|
| `macros/gamma.mac`        | gamma mode production run, 2M primaries |
| `macros/neutron.mac`      | neutron mode production run, 10M primaries |
| `macros/nbench.mac`       | neutron mode with 100k primaries, for timing |
| `macros/test.mac`         | 20k primaries on 6 mm W, minimal smoke test |
| `macros/traj_gamma.mac`   | 40 events with the sample in place, for the track picture |
| `macros/traj_neutron.mac` | same for neutron mode, 600 events |
| `macros/vis_gamma.mac`    | RayTracer render of the gamma geometry (not working yet, see below) |
| `macros/vis_neutron.mac`  | RayTracer render of the neutron geometry (same) |
| `examples/gamma_lite.mac`, `examples/neutron_lite.mac` | reduced statistics, see Quick test |


## Changing the geometry and the beam

The geometry is controlled with `/atf/det/...` commands. They have to come
before `/run/initialize`.

| command | default | meaning |
|---------|---------|---------|
| `/atf/det/conv1Mat`    | `G4_W`    | radiator material (any NIST name, `G4_Pb`, `G4_Ta`, ...) |
| `/atf/det/conv1Thick`  | 6 mm      | radiator thickness |
| `/atf/det/convRadius`  | 15 mm     | radius of both converter discs |
| `/atf/det/conv2Mat`    | `none`    | second converter material, `G4_Be` in neutron mode |
| `/atf/det/conv2Thick`  | 0         | second converter thickness |
| `/atf/det/sampleOn`    | false     | place the sample |
| `/atf/det/sampleMat`   | `Diamond` | `Diamond` (carbon at 3.515 g/cm3) or a NIST name |
| `/atf/det/sampleDist`  | 100 mm    | distance of the sample centre from the origin |
| `/atf/det/sampleAngle` | 0 deg     | polar angle of the sample, in the x-z plane |
| `/atf/det/sampleSize`  | 10 mm     | side of the sample cube |
| `/atf/det/scoreR`      | 300 mm    | radius of the scoring sphere |

The radiator is centred on the origin and the second converter is attached
directly to its downstream face.

The beam is a plain `G4GeneralParticleSource`, so the usual `/gps/...`
commands apply. For example, to run the neutron setup at 60 MeV with a 30 mm
beryllium block, copy `macros/neutron.mac` and change

```
/atf/det/conv2Thick 30 mm
/gps/ene/mono 60 MeV
```


## Output

Each run writes two files:

- `OUTFILE.root` with the histograms
- `OUTFILE.meta`, a one-line text file with the number of primaries
  (`nevents 2000000`), which the analysis scripts use for normalisation

The ROOT file contains histograms only, there is no event tree. For each of
the six species `gamma`, `neutron`, `eminus`, `eplus`, `proton` and `other`
(everything else: ions, deuterons, alphas, ...) there are four:

| name          | content | binning |
|---------------|---------|---------|
| `e_<species>`   | kinetic energy (MeV)        | 120 log bins, 1e-9 to 200 MeV |
| `cos_<species>` | cos(theta)                  | 40 bins, -1 to 1 |
| `th_<species>`  | theta (deg)                 | 180 bins, 0 to 180 |
| `ec_<species>`  | energy vs cos(theta), 2D    | 120 log x 40 |

The contents are raw counts. With N primaries and counts c in a bin:

```
dN/dE      per electron = c / (N * dE)
dN/dOmega  per electron = c / (N * 2*pi * dcos)
```

To look at a file quickly:

```bash
rootls out/gamma.root
root -l out/gamma.root -e 'e_gamma->Draw(); gPad->SetLogx(); gPad->SetLogy();'
```


## Analysis

1. Histograms to CSV, one call per run:

   ```bash
   for r in gamma neutron gamma_shld neutron_shld; do
     root -b -q "analysis/exporth.C(\"out/$r.root\",\"out/$r\")"
   done
   ```

   This gives `out/<run>_energy.csv`, `_costheta.csv`, `_theta.csv` and
   `_ecmap.csv`. The columns are `spec,low,high,counts` where `spec` is the
   species index (0 gamma, 1 neutron, 2 e-, 3 e+, 4 proton, 5 other). The 2D
   file has `spec,elow,ehigh,clow,chigh,counts` and lists non-empty bins only.

2. Figures:

   ```bash
   python3 analysis/make_figures.py gamma
   python3 analysis/make_figures.py neutron
   python3 analysis/make_figures.py crosscheck   # needs neutron and neutron_shld
   ```

   These go to `figures/`: energy spectra, angular distributions and the 2D
   energy-angle map for each mode, plus the comparison of the two physics
   lists.

3. Numbers:

   ```bash
   python3 analysis/summary.py
   ```

   Prints yields per electron and the rates, flux and fluence for the nominal
   beam. The beam currents (0.6 uA for gamma mode, 1.2 uA for neutron mode,
   i.e. 100 or 200 bunches of 1 nC at 6 Hz) and the 10 cm sample distance are
   set near the top of the `gamma()` and `neutron()` functions.

The Python scripts read from `out/` and write to `figures/` and expect the
runs to be called `gamma`, `neutron` and `neutron_shld`. Use the `OUTDIR` and
`FIGDIR` environment variables to point them somewhere else.

matplotlib 3.5 prints a deprecation warning about `pcolormesh` and grids when
making the 2D maps. It is harmless.

### Geometry picture with tracks

The picture at the top is drawn by matplotlib from step points written out by
the simulation. To remake it:

```bash
THREADS=1 TRAJFILE=out/traj_gamma.dat   OUTFILE=out/tg ./build/atf_sim macros/traj_gamma.mac
THREADS=1 TRAJFILE=out/traj_neutron.dat TRAJMAX=600 OUTFILE=out/tn ./build/atf_sim macros/traj_neutron.mac
python3 analysis/geometry_fig.py
```

Use one thread here so that the lines in the file don't get interleaved. The
neutron run needs 600 events because only one or two electrons in a hundred
give a neutron. Its text file comes out at about 13 MB.

Each line of the file is one step:
`event pdg parentID x1 z1 x2 z2 kineticEnergy`, in mm and MeV.

Note that `geometry_fig.py` draws the converter and sample boxes from numbers
typed into `geom_patches()`, it does not read the macro. If you change the
geometry, change them there as well.

The two `vis_*.mac` macros are an attempt to render the geometry with the
Geant4 RayTracer into `out/geom_*.jpg`. In batch mode they run through but the
picture comes out blank (the log complains about "No valid current viewer"),
which is why the geometry figure is drawn with matplotlib instead. They are
kept as a starting point in case somebody wants to sort this out.


## Results so far

Full statistics, `QGSP_BIC_HP`. The "slides" column is the back-of-envelope
estimate from the proposal slides.

Gamma mode, 10 MeV on 6 mm W, 0.6 uA (3.75e12 e-/s):

| quantity | per electron | rate | slides |
|----------|--------------|------|--------|
| photons               | 1.155   | 4.3e12 /s | 1e12 to 1e13 |
| mean photon energy    | 1.45 MeV |          |              |
| electrons             | 0.128   | 4.8e11 /s |              |
| positrons             | 1.6e-3  | 5.8e9 /s  |              |
| neutrons              | 4e-6    | 1.5e7 /s  | "minimal"    |

The neutron number comes from 8 neutrons in 2M events, so take it as an order
of magnitude.

Neutron mode, 75 MeV on 5 mm W + 20 mm Be, 1.2 uA (7.5e12 e-/s):

| quantity | simulation | slides |
|----------|------------|--------|
| neutron yield            | 1.49e-2 n/e-      | 1e-3 to 1e-2 |
| neutron source strength  | 1.1e11 n/s        | 8e9 to 8e10 |
| mean neutron energy      | 1.41 MeV          |             |
| dN/dOmega at 90 deg      | 1.09e-3 n/(e- sr) |             |
| flux at 10 cm, 90 deg    | 8.2e7 n/cm2/s     | 6e6 to 6e7 |
| fluence in 1 h           | 3.0e11 n/cm2      | 2e10 to 2e11 |
| fluence in 8 h           | 2.4e12 n/cm2      | 1.6e11 to 1.6e12 |
| photons                  | 8.0 /e-           |             |

`Shielding` gives the same neutron yield (1.49e-2) and the same spectrum
shape, see `figures/crosscheck_neutron.png`.

The neutrons come out nearly isotropic, a little more backward than forward,
while the photons and electrons are strongly forward peaked. Going from
0 to 90 deg the photon flux drops by almost two orders of magnitude and the
neutron flux hardly changes, which is the argument for putting the sample at
90 deg.

![neutron mode angular distributions](figures/angular_neutron.png)

![neutron mode energy spectra](figures/energy_neutron.png)


## Limitations

- `QGSP_BIC_HP` and `Shielding` handle photonuclear reactions in exactly the
  same way (GammaNuclearXS cross sections, GammaNPreco for the final state
  below 200 MeV, see the process table in the run log). Their agreement
  therefore says something about the neutron transport but nothing about the
  neutron production. The LEND photonuclear data are not installed here, and
  a comparison against that or against another code (FLUKA, MCNP) is still
  missing.
- The 20 mm Be thickness and the 15 mm disc radius are first guesses and have
  not been optimised. The wide disc is what causes the dip around 90 deg in
  the photon angular distribution (self-absorption along the disc).
- Bare target in vacuum. No holder, no beam window, no air, no room return.
- No dose in the sample yet. The sample volume exists but nothing is scored
  in it.
- No time structure.


## Files

```
atf_sim.cc            main program
include/, src/        geometry, generator, scoring, run and stepping actions
macros/               run macros
examples/             lite macros and their reference output
analysis/             exporth.C, make_figures.py, summary.py, geometry_fig.py
figures/              plots from the full-statistics runs
run_prod.sh           the four production runs
report.tex, report.pdf  short note on the first results
```
