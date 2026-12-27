#ifndef S1
#define S1
#include <cstddef>
#include "stmlib/stmlib.h"
extern float g_cv[8]; extern bool g_patched[8]; extern bool g_probe;
namespace plaits {
enum CvAdcChannel { CV_ADC_CHANNEL_MODEL, CV_ADC_CHANNEL_V_OCT, CV_ADC_CHANNEL_FM, CV_ADC_CHANNEL_HARMONICS, CV_ADC_CHANNEL_TIMBRE, CV_ADC_CHANNEL_MORPH, CV_ADC_CHANNEL_TRIGGER, CV_ADC_CHANNEL_LEVEL, CV_ADC_CHANNEL_LAST };
class CvAdc { public: void Init(){} void Convert(){} void CopyAudioRateFm(float*,size_t){} void RealignAudioRateFmAfterKnownPause(size_t){}
 uint32_t audio_rate_fm_faults() const{return 0;} uint32_t audio_rate_fm_overruns() const{return 0;} uint32_t audio_rate_fm_resyncs() const{return 0;} uint32_t audio_rate_fm_underflows() const{return 0;} uint32_t audio_rate_fm_excess_lag() const{return 0;}
 int16_t value(CvAdcChannel c) const { if(g_patched[c]) return (int16_t)(g_cv[c]*32767); return g_probe? -20000:20000; }
 float float_value(CvAdcChannel c) const { return g_patched[c]? g_cv[c] : (c==CV_ADC_CHANNEL_V_OCT? 25.71f/60 : 0.0f); } };
}
#endif
