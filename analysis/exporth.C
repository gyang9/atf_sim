// Export G4Analysis histograms to CSV for python plotting.
// Usage: root -b -q 'analysis/exporth.C("out/gamma.root","out/gamma")'
#include <fstream>
#include <TFile.h>
#include <TH1.h>
#include <TH2.h>

static const char* SP[6] = {"gamma","neutron","eminus","eplus","proton","other"};

void dump1(TFile* f, const char* pfx, std::ofstream& out) {
  for (int s = 0; s < 6; ++s) {
    TH1* h = (TH1*)f->Get(Form("%s_%s", pfx, SP[s]));
    if (!h) continue;
    for (int i = 1; i <= h->GetNbinsX(); ++i) {
      double lo = h->GetBinLowEdge(i);
      double hi = lo + h->GetBinWidth(i);
      out << s << ',' << lo << ',' << hi << ',' << h->GetBinContent(i) << '\n';
    }
  }
}

void exporth_(const char* rootfile, const char* stem) {
  TFile* f = TFile::Open(rootfile);
  if (!f || f->IsZombie()) { printf("cannot open %s\n", rootfile); return; }

  std::ofstream fe(Form("%s_energy.csv", stem));   fe << "spec,elow,ehigh,counts\n";   dump1(f,"e",fe);   fe.close();
  std::ofstream fc(Form("%s_costheta.csv", stem)); fc << "spec,clow,chigh,counts\n";   dump1(f,"cos",fc); fc.close();
  std::ofstream ft(Form("%s_theta.csv", stem));    ft << "spec,tlow,thigh,counts\n";   dump1(f,"th",ft);  ft.close();

  // 2D double-differential (long format)
  std::ofstream fm(Form("%s_ecmap.csv", stem));
  fm << "spec,elow,ehigh,clow,chigh,counts\n";
  for (int s = 0; s < 6; ++s) {
    TH2* h = (TH2*)f->Get(Form("ec_%s", SP[s]));
    if (!h) continue;
    for (int ix = 1; ix <= h->GetNbinsX(); ++ix)
      for (int iy = 1; iy <= h->GetNbinsY(); ++iy) {
        double c = h->GetBinContent(ix, iy);
        if (c == 0) continue;
        double elo = h->GetXaxis()->GetBinLowEdge(ix), ehi = h->GetXaxis()->GetBinUpEdge(ix);
        double clo = h->GetYaxis()->GetBinLowEdge(iy), chi = h->GetYaxis()->GetBinUpEdge(iy);
        fm << s << ',' << elo << ',' << ehi << ',' << clo << ',' << chi << ',' << c << '\n';
      }
  }
  fm.close();
  f->Close();
  printf("exported %s_*.csv\n", stem);
}

// convenience wrapper so `root -b -q 'exporth.C("a.root","a")'` works
void exporth(const char* rootfile, const char* stem) { exporth_(rootfile, stem); }
