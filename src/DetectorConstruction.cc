#include "DetectorConstruction.hh"
#include "ScoringSD.hh"

#include "G4NistManager.hh"
#include "G4Material.hh"
#include "G4Box.hh"
#include "G4Tubs.hh"
#include "G4Sphere.hh"
#include "G4LogicalVolume.hh"
#include "G4PVPlacement.hh"
#include "G4RotationMatrix.hh"
#include "G4SDManager.hh"
#include "G4VisAttributes.hh"
#include "G4Colour.hh"
#include "G4GenericMessenger.hh"
#include "G4SystemOfUnits.hh"
#include "G4PhysicalConstants.hh"

DetectorConstruction::DetectorConstruction()
{
  // apply default units (members are stored in mm/deg)
  fConv1Thick *= mm; fConvRadius *= mm; fConv2Thick *= mm;
  fSampleDist *= mm; fSampleAngle *= deg; fSampleSize *= mm;
  fScoreR *= mm; fWorldHalf *= mm;
  DefineCommands();
}

DetectorConstruction::~DetectorConstruction() { delete fMessenger; }

void DetectorConstruction::DefineCommands()
{
  fMessenger = new G4GenericMessenger(this, "/atf/det/", "ATF detector geometry");
  fMessenger->DeclareProperty("conv1Mat", fConv1Mat, "converter 1 (radiator) NIST material");
  fMessenger->DeclarePropertyWithUnit("conv1Thick", "mm", fConv1Thick, "converter 1 thickness");
  fMessenger->DeclarePropertyWithUnit("convRadius", "mm", fConvRadius, "converter transverse radius");
  fMessenger->DeclareProperty("conv2Mat", fConv2Mat, "converter 2 (Be) material or 'none'");
  fMessenger->DeclarePropertyWithUnit("conv2Thick", "mm", fConv2Thick, "converter 2 thickness");
  fMessenger->DeclareProperty("sampleOn", fSampleOn, "build the sample");
  fMessenger->DeclareProperty("sampleMat", fSampleMat, "sample material (Diamond or NIST name)");
  fMessenger->DeclarePropertyWithUnit("sampleDist", "mm", fSampleDist, "sample distance from source");
  fMessenger->DeclarePropertyWithUnit("sampleAngle", "deg", fSampleAngle, "sample polar angle from +z");
  fMessenger->DeclarePropertyWithUnit("sampleSize", "mm", fSampleSize, "sample cube side");
  fMessenger->DeclarePropertyWithUnit("scoreR", "mm", fScoreR, "scoring sphere radius");
}

G4VPhysicalVolume* DetectorConstruction::Construct()
{
  auto* nist = G4NistManager::Instance();
  auto* vac  = nist->FindOrBuildMaterial("G4_Galactic");

  // ---- World (vacuum: clean, geometry-independent source term) ----
  auto* worldBox = new G4Box("World", fWorldHalf, fWorldHalf, fWorldHalf);
  auto* worldLV  = new G4LogicalVolume(worldBox, vac, "World");
  worldLV->SetVisAttributes(G4VisAttributes::GetInvisible());
  auto* worldPV  = new G4PVPlacement(nullptr, {}, worldLV, "World", nullptr, false, 0);

  // ---- Converter 1 (radiator), centered at origin, e- enters from -z ----
  auto* conv1Mat = nist->FindOrBuildMaterial(fConv1Mat);
  auto* conv1S = new G4Tubs("Conv1", 0., fConvRadius, 0.5 * fConv1Thick, 0., twopi);
  auto* conv1LV = new G4LogicalVolume(conv1S, conv1Mat, "Conv1");
  auto* conv1Vis = new G4VisAttributes(G4Colour(0.7, 0.5, 0.2)); // brass/W
  conv1Vis->SetForceSolid(true); conv1LV->SetVisAttributes(conv1Vis);
  new G4PVPlacement(nullptr, {}, conv1LV, "Conv1", worldLV, false, 0);

  // downstream face of converter 1
  G4double zDown = 0.5 * fConv1Thick;

  // ---- Converter 2 (Be photoneutron converter), optional ----
  if (fConv2Mat != "none" && fConv2Thick > 0.) {
    auto* conv2Mat = nist->FindOrBuildMaterial(fConv2Mat);
    auto* conv2S = new G4Tubs("Conv2", 0., fConvRadius, 0.5 * fConv2Thick, 0., twopi);
    auto* conv2LV = new G4LogicalVolume(conv2S, conv2Mat, "Conv2");
    auto* conv2Vis = new G4VisAttributes(G4Colour(0.3, 0.8, 0.3)); // Be green
    conv2Vis->SetForceSolid(true); conv2LV->SetVisAttributes(conv2Vis);
    new G4PVPlacement(nullptr, {0, 0, zDown + 0.5 * fConv2Thick}, conv2LV, "Conv2",
                      worldLV, false, 0);
  }

  // ---- Sample (diamond), optional ----
  if (fSampleOn) {
    G4Material* sampMat = nullptr;
    if (fSampleMat == "Diamond")
      sampMat = nist->BuildMaterialWithNewDensity("Diamond", "G4_C", 3.515 * g / cm3);
    else
      sampMat = nist->FindOrBuildMaterial(fSampleMat);
    auto* sampS = new G4Box("Sample", 0.5 * fSampleSize, 0.5 * fSampleSize, 0.5 * fSampleSize);
    auto* sampLV = new G4LogicalVolume(sampS, sampMat, "Sample");
    auto* sampVis = new G4VisAttributes(G4Colour(0.4, 0.8, 1.0)); // diamond cyan
    sampVis->SetForceSolid(true); sampLV->SetVisAttributes(sampVis);
    G4ThreeVector pos(fSampleDist * std::sin(fSampleAngle), 0.,
                      fSampleDist * std::cos(fSampleAngle));
    new G4PVPlacement(nullptr, pos, sampLV, "Sample", worldLV, false, 0);
  }

  // ---- Scoring sphere: thin vacuum shell, records outward-crossing tracks ----
  auto* scoreS = new G4Sphere("Score", fScoreR, fScoreR + 1.0 * mm, 0., twopi, 0., pi);
  fScoreLV = new G4LogicalVolume(scoreS, vac, "Score");
  fScoreLV->SetVisAttributes(G4VisAttributes::GetInvisible()); // not drawn in RayTracer
  new G4PVPlacement(nullptr, {}, fScoreLV, "Score", worldLV, false, 0);

  return worldPV;
}

void DetectorConstruction::ConstructSDandField()
{
  auto* sd = new ScoringSD("ScoringSD");
  G4SDManager::GetSDMpointer()->AddNewDetector(sd);
  SetSensitiveDetector(fScoreLV, sd);
}
