#ifndef S2
#define S2
#include "stmlib/stmlib.h"
extern float g_pot[7];
namespace plaits { enum PotsAdcChannel { POTS_ADC_CHANNEL_FREQUENCY_POT, POTS_ADC_CHANNEL_HARMONICS_POT, POTS_ADC_CHANNEL_TIMBRE_POT, POTS_ADC_CHANNEL_MORPH_POT, POTS_ADC_CHANNEL_TIMBRE_ATTENUVERTER, POTS_ADC_CHANNEL_FM_ATTENUVERTER, POTS_ADC_CHANNEL_MORPH_ATTENUVERTER, POTS_ADC_CHANNEL_LAST };
class PotsAdc { public: void Init(){} void Convert(){} float float_value(PotsAdcChannel c) const {return g_pot[c];} }; }
#endif
