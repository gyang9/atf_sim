Small example to check a build without waiting for the full runs.

`gamma_lite.mac` and `neutron_lite.mac` are the production macros with the
number of primaries cut to 100k and 200k. The other files are what they
produced here (Geant4 11.2.2, QGSP_BIC_HP, 22 threads, SEED=11 and 12):

    gamma.root    neutron.root     histograms
    gamma.meta    neutron.meta     number of primaries
    *_energy.csv  *_costheta.csv  *_theta.csv  *_ecmap.csv
                                   the same histograms as text (analysis/exporth.C)
    figures/                       energy spectra made from these files

To reproduce, from the top directory:

    mkdir -p out
    OUTFILE=out/gamma   SEED=11 ./build/atf_sim examples/gamma_lite.mac
    OUTFILE=out/neutron SEED=12 ./build/atf_sim examples/neutron_lite.mac

Results will not be bit-identical to the files here because the events are
split differently between threads, but the yields should agree within
statistics (photons 1.154 per e-, neutrons 1.56e-2 per e-).
