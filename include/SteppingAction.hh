#ifndef SteppingAction_hh
#define SteppingAction_hh

#include "G4UserSteppingAction.hh"

// Optional trajectory logging for the geometry+tracks schematic figure.
// Active only when env TRAJFILE is set. Writes (event pdg parentID x1 z1 x2 z2 KE)
// per step for the first TRAJMAX events. Run with THREADS=1 for a clean file.
class SteppingAction : public G4UserSteppingAction
{
 public:
  SteppingAction() = default;
  ~SteppingAction() override = default;
  void UserSteppingAction(const G4Step*) override;
};

#endif
