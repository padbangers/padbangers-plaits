#include <cstdio>
#include <cmath>
#include "plaits/dsp/fx/output_filter.h"
using namespace plaits;
static float NoteToF(float n){ return 440.0f*powf(2.0f,(n-69.0f)/12.0f)/48000.0f; }
int main(){
  for(int t=1;t<3;++t) for(float reso=0.8f; reso<=1.001f; reso+=0.1f){ printf("type %d reso %.1f:", t, reso);
   for(float note=30; note<=136; note+=8){ static OutputFilter f; f.Init(); float buf[12]; float e=0;
    for(int b=0;b<8000;++b){ for(int i=0;i<12;++i) buf[i]= b<10? 0.5f:0; f.Process(t,1,NoteToF(note),false,reso,buf,12); if(b>7000) for(int i=0;i<12;++i) e=fmaxf(e,fabsf(buf[i])); }
    printf(" %.2f", e); } printf("\n"); }
}
