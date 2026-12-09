#include <cstdio>
#include "plaits/step_sequencer.h"
using namespace plaits;
static const char* kName[25]={"C-1","C#-1","D-1","Eb-1","E-1","F-1","F#-1","G-1","Ab-1","A-1","Bb-1","B-1","C","C#","D","Eb","E","F","F#","G","Ab","A","Bb","B","C+1"};
int main(){
  StepSequencer s; s.Init(0);
  float note[16]; int acc[16]; int rank[16];
  for(int st=0;st<16;++st) rank[st]=-1;
  for(int d=1; d<=16; ++d){ s.Init(0);
    for(int b=0;b<16*500;++b) if(s.Process(0,false,d,16,4)){int st=(b/500)%16; if(rank[st]<0) rank[st]=d; note[st]=s.note(); acc[st]=s.accent();}}
  printf("Step:   "); for(int i=0;i<16;++i) printf("%5d",i+1); printf("\nTon:    ");
  for(int i=0;i<16;++i) printf("%5s",kName[(int)note[i]+12]); printf("\nAkzent: ");
  for(int i=0;i<16;++i) printf("%5s",acc[i]?"X":"."); printf("\nab Dichte:");
  for(int i=0;i<16;++i) printf("%4d ",rank[i]); printf("\n");
}
