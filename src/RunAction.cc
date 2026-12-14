#include "RunAction.hh"

#include "G4Run.hh"
#include "G4AnalysisManager.hh"
#include <cstdlib>
#include <fstream>

RunAction::RunAction()
{
  auto* man = G4AnalysisManager::Instance();
  man->SetDefaultFileType("root");
  man->SetNtupleMerging(true);
  man->SetVerboseLevel(1);

  const char* sp[6] = {"gamma", "neutron", "eminus", "eplus", "proton", "other"};

  // energy spectra (log bins, MeV): 1e-9 MeV (=1 meV, thermal n) .. 200 MeV
  const int nE = 120; const double eMin = 1e-9, eMax = 2e2;
  for (int s = 0; s < 6; ++s)
    man->CreateH1(G4String("e_") + sp[s], G4String("energy ") + sp[s],
                  nE, eMin, eMax, "none", "none", "log");

  // cos theta (equal solid-angle friendly)
  for (int s = 0; s < 6; ++s)
    man->CreateH1(G4String("cos_") + sp[s], G4String("cosTheta ") + sp[s], 40, -1., 1.);

  // theta in degrees
  for (int s = 0; s < 6; ++s)
    man->CreateH1(G4String("th_") + sp[s], G4String("theta ") + sp[s], 180, 0., 180.);

  // 2D energy(log) vs cos theta (double-differential)
  for (int s = 0; s < 6; ++s)
    man->CreateH2(G4String("ec_") + sp[s], G4String("E-cosT ") + sp[s],
                  nE, eMin, eMax, 40, -1., 1.,
                  "none", "none", "none", "none", "log", "linear");
}

void RunAction::BeginOfRunAction(const G4Run*)
{
  fOut = std::getenv("OUTFILE") ? G4String(std::getenv("OUTFILE")) : G4String("atf_out");
  auto* man = G4AnalysisManager::Instance();
  man->OpenFile(fOut);
}

void RunAction::EndOfRunAction(const G4Run* run)
{
  auto* man = G4AnalysisManager::Instance();
  man->Write();
  man->CloseFile();

  if (IsMaster()) {
    std::ofstream meta((fOut + ".meta").c_str());
    meta << "nevents " << run->GetNumberOfEvent() << "\n";
    meta.close();
    G4cout << "[RunAction] " << run->GetNumberOfEvent()
           << " primaries -> " << fOut << ".root" << G4endl;
  }
}
