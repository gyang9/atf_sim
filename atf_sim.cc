// ATF pulsed neutron/gamma source - Geant4 driver
// L. Cultrera concept (BNL ATF). Simulates energy + angular spectra of
// secondary particles (gamma, n, e-, e+, p) from an e- beam on a converter.
//
// Usage:
//   atf_sim [macro.mac]           run a macro (batch)
//   atf_sim                        interactive (executes vis macro)
// Environment:
//   THREADS   number of worker threads (default 20)
//   PHYSLIST  reference physics list  (default QGSP_BIC_HP)
//   OUTFILE   output file stem        (default atf_out)  -> OUTFILE.root, OUTFILE.meta
//   TRAJFILE  if set, log trajectory step points to this file (use THREADS=1)
//   TRAJMAX   max events to log trajectories for (default 40)
//   SEED      RNG seed (default 1)

#include "G4RunManagerFactory.hh"
#include "G4UImanager.hh"
#include "G4UIExecutive.hh"
#include "G4VisExecutive.hh"
#include "G4PhysListFactory.hh"
#include "G4EmStandardPhysics_option4.hh"
#include "Randomize.hh"

#include "DetectorConstruction.hh"
#include "ActionInitialization.hh"

#include <cstdlib>

int main(int argc, char** argv)
{
  G4String macro;
  if (argc > 1) macro = argv[1];

  // RNG
  long seed = std::getenv("SEED") ? std::atol(std::getenv("SEED")) : 1;
  G4Random::setTheEngine(new CLHEP::RanecuEngine);
  G4Random::setTheSeed(seed);

  // Run manager (MT if built with MT)
  auto* runManager =
      G4RunManagerFactory::CreateRunManager(G4RunManagerType::Default);
  int nthreads = std::getenv("THREADS") ? std::atoi(std::getenv("THREADS")) : 20;
  runManager->SetNumberOfThreads(nthreads);

  // Geometry
  runManager->SetUserInitialization(new DetectorConstruction());

  // Physics: reference list + high-accuracy EM (option4).
  // Reference lists (QGSP_BIC_HP, Shielding, ...) already include G4EmExtraPhysics
  // with gamma-nuclear ON and G4ParticleHP high-precision neutron transport.
  G4PhysListFactory factory;
  G4String plName =
      std::getenv("PHYSLIST") ? G4String(std::getenv("PHYSLIST")) : G4String("QGSP_BIC_HP");
  G4VModularPhysicsList* phys = factory.GetReferencePhysList(plName);
  phys->ReplacePhysics(new G4EmStandardPhysics_option4());
  runManager->SetUserInitialization(phys);

  // Actions
  runManager->SetUserInitialization(new ActionInitialization());

  // Visualization (needed for RayTracer geometry rendering)
  auto* visManager = new G4VisExecutive;
  visManager->Initialize();

  auto* UImanager = G4UImanager::GetUIpointer();
  if (!macro.empty()) {
    UImanager->ApplyCommand("/control/execute " + macro);
  } else {
    auto* ui = new G4UIExecutive(argc, argv);
    UImanager->ApplyCommand("/control/execute macros/vis_gamma.mac");
    ui->SessionStart();
    delete ui;
  }

  delete visManager;
  delete runManager;
  return 0;
}
