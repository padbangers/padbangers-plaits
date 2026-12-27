#ifndef S7
#define S7
#include <cstring>
#include "stmlib/stmlib.h"
extern unsigned char g_flash[24]; extern bool g_flash_valid; extern int g_saves;
namespace stmlib { template<uint32_t a,uint32_t b,typename P,typename S> class ChunkStorage { public: P*p; S*s; bool Init(P*pp,S*ss){p=pp;s=ss; if(g_flash_valid){memcpy(s,g_flash,sizeof(S));return true;} return false;} void SaveState(){memcpy(g_flash,s,sizeof(S));g_flash_valid=true;++g_saves;} void SavePersistentData(){} }; }
#endif
