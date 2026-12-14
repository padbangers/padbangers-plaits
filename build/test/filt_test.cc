#include <cstdio>
#include <cmath>
#include "plaits/dsp/fx/output_filter.h"
using namespace plaits;
static float NoteToF(float n){ return 440.0f*powf(2.0f,(n-69.0f)/12.0f)/48000.0f; }
int main(){
  const char* names[]={"LPG","Ladder","Acid","HP","LPHP-lp","LPHP-hp","Comb"};
  int types[]={0,1,2,3,4,4,5};
  bool hps[]={0,0,0,1,0,1,1};
  for(int t=1;t<7;++t){
    for(float reso=0; reso<=1.001f; reso+=0.5f){
      for(float note=30; note<=136; note+=17.66){
        static OutputFilter f; f.Init();
        float phase=0, peak=0, rms=0, inrms=0; int n=0; bool bad=false;
        for(int b=0;b<4000;++b){
          float buf[12];
          for(int i=0;i<12;++i){ phase+=110.0f/48000; if(phase>1)phase-=1; buf[i]=(2*phase-1)*0.8f; inrms+=buf[i]*buf[i]; }
          f.Process(types[t], 1.0f, NoteToF(note), hps[t], reso, buf, 12);
          for(int i=0;i<12;++i){ if(!std::isfinite(buf[i])) bad=true; if(b>1000){peak=fmaxf(peak,fabsf(buf[i])); rms+=buf[i]*buf[i]; n++;} }
        }
        printf("%-8s reso %.1f note %3.0f  peak %.2f rms %.3f %s\n", names[t], reso, note, peak, sqrtf(rms/n), bad?"NAN!":"");
      }
    }
  }
  // silence after input stops (self-osc / decay)
  for(int t=1;t<6;++t){ static OutputFilter f; f.Init(); float buf[12]; float e=0;
    for(int b=0;b<8000;++b){ for(int i=0;i<12;++i) buf[i]= b<10? 0.5f:0; f.Process(t,1,NoteToF(80),t==3,1.0f,buf,12); if(b>7000) for(int i=0;i<12;++i) e=fmaxf(e,fabsf(buf[i])); }
    printf("type %d tail peak after 2s at reso 1: %.3f\n", t, e); }
}
