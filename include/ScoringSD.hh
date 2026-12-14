#ifndef ScoringSD_hh
#define ScoringSD_hh

#include "G4VSensitiveDetector.hh"

class G4Step;
class G4HCofThisEvent;

// Records every track the first time it enters the scoring shell (outward
// crossing in vacuum => emitted radiation field at radius scoreR).
// Fills per-species histograms (energy, cos theta, theta, and 2D E-cos theta)
// via G4AnalysisManager. Species index:
//   0 gamma, 1 neutron, 2 e-, 3 e+, 4 proton, 5 other.
// Histogram IDs (booked in this exact order in RunAction):
//   H1  0..5   energy (log, MeV)
//   H1  6..11  cos theta
//   H1  12..17 theta (deg)
//   H2  0..5   energy(log) vs cos theta
class ScoringSD : public G4VSensitiveDetector
{
 public:
  explicit ScoringSD(const G4String& name);
  ~ScoringSD() override = default;

  G4bool ProcessHits(G4Step* step, G4TouchableHistory*) override;

  static int SpeciesIndex(int pdg);
};

#endif
