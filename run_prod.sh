#!/bin/bash
# Full-statistics runs: both modes, two physics lists each.
# Takes about 40 min on 22 threads (the neutron runs dominate).
# Adjust the geant4.sh path and THREADS for your machine.
source /usr/local/bin/geant4.sh 2>/dev/null
cd "$(dirname "$0")"
mkdir -p out
BIN=./build/atf_sim
export THREADS=${THREADS:-22}
echo "START $(date)"
PHYSLIST=QGSP_BIC_HP OUTFILE=out/gamma        SEED=1001 $BIN macros/gamma.mac   > out/gamma.log 2>&1        ; echo "gamma QGSP done $(date)"
PHYSLIST=QGSP_BIC_HP OUTFILE=out/neutron      SEED=1002 $BIN macros/neutron.mac > out/neutron.log 2>&1      ; echo "neutron QGSP done $(date)"
PHYSLIST=Shielding   OUTFILE=out/neutron_shld SEED=1003 $BIN macros/neutron.mac > out/neutron_shld.log 2>&1 ; echo "neutron Shielding done $(date)"
PHYSLIST=Shielding   OUTFILE=out/gamma_shld   SEED=1004 $BIN macros/gamma.mac   > out/gamma_shld.log 2>&1   ; echo "gamma Shielding done $(date)"
echo "ALL DONE $(date)"
