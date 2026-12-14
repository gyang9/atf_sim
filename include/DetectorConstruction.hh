#ifndef DetectorConstruction_hh
#define DetectorConstruction_hh

#include "G4VUserDetectorConstruction.hh"
#include "globals.hh"

class G4LogicalVolume;
class G4GenericMessenger;

// Parameterized geometry for the ATF converter concept.
//   e- beam (+z) -> converter1 (W/Pb radiator) [-> converter2 (Be) for n-mode]
//   -> secondaries fly through vacuum -> scored on a thin spherical shell at scoreR.
//   Optional diamond sample at (sampleDist, sampleAngle) for dose studies.
// All parameters settable via /atf/det/... macro commands BEFORE /run/initialize.
class DetectorConstruction : public G4VUserDetectorConstruction
{
 public:
  DetectorConstruction();
  ~DetectorConstruction() override;

  G4VPhysicalVolume* Construct() override;
  void ConstructSDandField() override;

 private:
  void DefineCommands();

  G4GenericMessenger* fMessenger = nullptr;
  G4LogicalVolume* fScoreLV = nullptr;

  // geometry parameters (defaults = gamma mode)
  G4String fConv1Mat = "G4_W";
  G4double fConv1Thick = 6. * 1.0;   // mm (unit applied in ctor)
  G4double fConvRadius = 15.;        // mm
  G4String fConv2Mat = "none";
  G4double fConv2Thick = 0.;         // mm
  G4bool   fSampleOn = false;
  G4String fSampleMat = "Diamond";
  G4double fSampleDist = 100.;       // mm
  G4double fSampleAngle = 0.;        // deg (from +z beam axis)
  G4double fSampleSize = 10.;        // mm (cube side)
  G4double fScoreR = 300.;           // mm
  G4double fWorldHalf = 1000.;       // mm
};

#endif
