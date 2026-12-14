#include "ScoringSD.hh"

#include "G4Step.hh"
#include "G4Track.hh"
#include "G4StepPoint.hh"
#include "G4AnalysisManager.hh"
#include "G4SystemOfUnits.hh"
#include <algorithm>
#include <cmath>

ScoringSD::ScoringSD(const G4String& name) : G4VSensitiveDetector(name) {}

int ScoringSD::SpeciesIndex(int pdg)
{
  switch (pdg) {
    case 22:    return 0; // gamma
    case 2112:  return 1; // neutron
    case 11:    return 2; // e-
    case -11:   return 3; // e+
    case 2212:  return 4; // proton
    default:    return 5; // other (ions, mu, pi, deuteron, ...)
  }
}

G4bool ScoringSD::ProcessHits(G4Step* step, G4TouchableHistory*)
{
  auto* pre = step->GetPreStepPoint();
  // Count a track only on the step where it enters the shell.
  if (pre->GetStepStatus() != fGeomBoundary) return false;

  auto* trk = step->GetTrack();
  const int pdg = trk->GetParticleDefinition()->GetPDGEncoding();
  const int s = SpeciesIndex(pdg);

  const G4ThreeVector pos = pre->GetPosition();
  const double r = pos.mag();
  if (r <= 0.) return false;
  double cosT = pos.z() / r;
  cosT = std::max(-1.0, std::min(1.0, cosT));
  const double theta = std::acos(cosT) / deg;
  const double EMeV = pre->GetKineticEnergy() / MeV;
  const double w = pre->GetWeight();

  auto* man = G4AnalysisManager::Instance();
  man->FillH1(s, EMeV, w);
  man->FillH1(6 + s, cosT, w);
  man->FillH1(12 + s, theta, w);
  man->FillH2(s, EMeV, cosT, w);
  return true;
}
