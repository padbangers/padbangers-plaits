#ifndef S3
#define S3
#include "stmlib/stmlib.h"
extern uint32_t g_led[8];
namespace plaits { const int kNumLEDs = 8; enum LedColor { LED_COLOR_OFF=0, LED_COLOR_RED=0xff0000, LED_COLOR_GREEN=0x00ff00, LED_COLOR_YELLOW=0xffff00 };
class Leds { public: void Init(){} void Write(){for(int i=0;i<8;i++)g_led[i]=c[i];} void Clear(){for(int i=0;i<8;i++)c[i]=0;} void set(int i,uint32_t x){c[i]=x;} void mask(int i,uint32_t x){c[i]|=x;} uint32_t c[8]; }; }
#endif
