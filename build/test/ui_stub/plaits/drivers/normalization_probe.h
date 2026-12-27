#ifndef S5
#define S5
extern bool g_probe;
namespace plaits { class NormalizationProbe { public: void Init(){} void Disable(){} void Write(bool v){g_probe=v;} }; }
#endif
