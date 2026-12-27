#ifndef S4
#define S4
#include "stmlib/stmlib.h"
extern bool g_sw[2];
namespace plaits { enum Switch { SWITCH_ROW_1, SWITCH_ROW_2, SWITCH_LAST };
class Switches { public: void Init(){s[0]=s[1]=0xff;} void Debounce(){for(int i=0;i<2;i++)s[i]=(s[i]<<1)|(g_sw[i]?0:1);} bool released(Switch i)const{return s[i]==0x7f;} bool just_pressed(Switch i)const{return s[i]==0x80;} bool pressed(Switch i)const{return s[i]==0;} bool pressed_immediate(Switch i)const{return g_sw[i];} uint8_t s[2]; }; }
#endif
