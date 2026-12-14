#include "SteppingAction.hh"

#include "G4Step.hh"
#include "G4Track.hh"
#include "G4Event.hh"
#include "G4EventManager.hh"
#include "G4SystemOfUnits.hh"

#include <cstdlib>
#include <fstream>
#include <mutex>

void SteppingAction::UserSteppingAction(const G4Step* step)
{
  static const char* tf = std::getenv("TRAJFILE");
  if (!tf) return;
  static const int maxE = std::getenv("TRAJMAX") ? std::atoi(std::getenv("TRAJMAX")) : 40;

  const G4Event* evt = G4EventManager::GetEventManager()->GetConstCurrentEvent();
  if (!evt) return;
  const int eid = evt->GetEventID();
  if (eid >= maxE) return;

  auto* trk = step->GetTrack();
  const auto p1 = step->GetPreStepPoint()->GetPosition();
  const auto p2 = step->GetPostStepPoint()->GetPosition();

  static std::mutex mtx;
  static std::ofstream ofs(tf);
  std::lock_guard<std::mutex> lock(mtx);
  ofs << eid << ' '
      << trk->GetParticleDefinition()->GetPDGEncoding() << ' '
      << trk->GetParentID() << ' '
      << p1.x() / mm << ' ' << p1.z() / mm << ' '
      << p2.x() / mm << ' ' << p2.z() / mm << ' '
      << step->GetPreStepPoint()->GetKineticEnergy() / MeV << '\n';
}
