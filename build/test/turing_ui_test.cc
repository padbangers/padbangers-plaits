#include <cstdio>
#include <cmath>
#include <vector>
#define private public
#include "plaits/ui.h"
#undef private
#include "plaits/build_config.h"
float g_cv[8],g_pot[7]; bool g_patched[8],g_probe,g_sw[2]; uint32_t g_led[8]; unsigned char g_flash[24]; bool g_flash_valid; int g_saves;
using namespace plaits; static int fails=0;
#define CHECK(c,...) do{if(!(c)){++fails;printf("FAIL %d: ",__LINE__);printf(__VA_ARGS__);printf("\n");}}while(0)
static Ui* ui; static Settings* st; static Patch patch; static Modulations mod;
static void boot(){static char m1[sizeof(Ui)],m2[sizeof(Settings)];memset(m1,0,sizeof m1);memset(m2,0,sizeof m2);st=new(m2)Settings;ui=new(m1)Ui;st->Init();memset(&patch,0,sizeof patch);memset(&mod,0,sizeof mod);ui->Init(&patch,&mod,st);}
static int tb=0; static bool clk=false; static std::vector<float> notes; static bool pg=false;
static void run(int ms){for(int b=0;b<ms*4;b++){++tb;const ChannelCalibrationData&c=st->calibration_data(CV_ADC_CHANNEL_TRIGGER);float want=clk&&tb%500<100?1.0f:0.0f;g_cv[CV_ADC_CHANNEL_TRIGGER]=(want-c.offset)/c.scale;ui->Poll();bool g=mod.trigger>0.3f;if(g&&!pg)notes.push_back(mod.note);pg=g;}}
static void press(int i,int ms){g_sw[i]=true;run(ms);g_sw[i]=false;run(30);}
static void click(int i){press(i,80);run(400);}
static void voct(float v){g_patched[CV_ADC_CHANNEL_V_OCT]=true;const ChannelCalibrationData&c=st->calibration_data(CV_ADC_CHANNEL_V_OCT);g_cv[CV_ADC_CHANNEL_V_OCT]=(12*v-c.offset)/c.scale;}
static bool loops(int L){run(125*24);notes.clear();run(125*40);for(size_t i=L;i<notes.size();i++)if(notes[i]!=notes[i-L])return false;return notes.size()>=39&&notes.size()<=41;}
static void show(const char*n){printf("%-26s",n);for(int i=0;i<8;i++)printf("%c",g_led[i]==0?'.':g_led[i]==0xff0000?'R':g_led[i]==0x00ff00?'G':'Y');printf("\n");}
int main(){
 for(int i=0;i<7;i++)g_pot[i]=.5f; 
 boot();ui->seq_type_=SEQUENCER_TURING;run(500); CHECK(!ui->seq_enabled_,"off at power-up"); CHECK(ui->seq_length_==8&&fabsf(ui->seq_lock_-16/31.f)<.01f&&fabsf(ui->seq_range_-10/15.f)<.01f,"defaults %d %g %g",ui->seq_length_,ui->seq_lock_,ui->seq_range_);
 voct(1);run(100);CHECK(fabsf(mod.note-12)<.05f,"V/OCT plays pitch when off: %g",mod.note);CHECK(!mod.trigger_patched,"trig");
 voct(0);
 press(0,1100);CHECK(ui->seq_enabled_&&ui->seq_pots_locked_,"LEFT 1 s = on"); 
 notes.clear();run(2000);CHECK(notes.size()>=15&&notes.size()<=17,"internal clock %d",(int)notes.size());
 g_patched[CV_ADC_CHANNEL_TRIGGER]=true;run(300);notes.clear();run(1000);CHECK(notes.empty(),"cable without clock must wait: %d",(int)notes.size());
 clk=true;notes.clear();run(5000);CHECK(notes.size()>=39&&notes.size()<=41,"clocked %d",(int)notes.size());
 {std::vector<float>a=notes;int same=0;for(size_t i=8;i<a.size();i++)same+=a[i]==a[i-8];CHECK(same<8,"noon random, %d same",same);}
 // length
 g_pot[4]=0.0f;run(200);show("length 1");CHECK(ui->seq_length_==1,"len %d",ui->seq_length_);
 g_pot[4]=0.29f;run(300);show("length 3");CHECK(ui->seq_length_==3,"len %d",ui->seq_length_);
 g_pot[4]=1.0f;run(300);show("length 8");CHECK(ui->seq_length_==8,"len");
 run(1700);show("register");
 g_pot[5]=0.75f;run(300);show("lock 3 o'clock");
 g_pot[5]=1.0f;run(300);show("locked");CHECK(ui->seq_lock_==1,"lock %g",ui->seq_lock_);CHECK(loops(8),"locked loop 8");
 g_pot[4]=0.57f;run(300);CHECK(ui->seq_length_==5,"len5 %d",ui->seq_length_);CHECK(loops(5),"locked loop 5");
 g_pot[5]=0.0f;run(300);show("double");CHECK(loops(10)&&!loops(5),"double length");
 // V/OCT as CV: from noon to locked, pitch unaffected
 g_pot[5]=0.5f;run(300);CHECK(!loops(5),"noon random again");
 voct(2.6f);CHECK(loops(5),"+2.6 V locks");voct(-2.6f);CHECK(loops(10),"-2.6 V double-locks");voct(0);
 // range
 g_pot[6]=1.0f;run(300);show("range max");g_pot[5]=.5f;notes.clear();run(20000);float hi=-99,lo=99;for(float n:notes){hi=fmaxf(hi,n);lo=fminf(lo,n);}printf("range %.1f..%.1f\n",lo,hi);CHECK(hi>30&&hi<=36&&lo>=0,"range");
 bool frac=false;for(float n:notes)frac|=fabsf(n-roundf(n))>.01f;CHECK(frac,"unquantized is stepless");
 g_pot[6]=0.0f;run(300);notes.clear();run(3000);for(float n:notes)CHECK(n==0,"range 0: %g",n);
 g_pot[6]=0.9f;run(300);
 // write
 g_pot[5]=1.0f;run(2000);uint16_t before=ui->turing_.contents();(void)before;
 g_sw[1]=true;run(450+125*9);CHECK((ui->turing_.contents()&0xff)==0,"RIGHT held clears: %x",ui->turing_.contents());g_sw[1]=false;run(30);CHECK(!ui->seq_clear_,"clear released");CHECK(!ui->quantizer_scale_,"no quantizer toggle in view");
 run(400);click(1);run(300);CHECK(__builtin_popcount(ui->turing_.contents()&0x1f)==1,"RIGHT click writes one 1: %x",ui->turing_.contents());
 click(1);run(300);int pc=__builtin_popcount(ui->turing_.contents()&0x1f);CHECK(pc==1||pc==2,"second");
 int eng=patch.engine;press(1,60);run(60);press(1,60);run(400);CHECK(patch.engine!=eng,"double click = next model");
 // leave the view, quantizer by holding RIGHT
 click(0);CHECK(ui->seq_enabled_&&!ui->seq_pots_locked_,"LEFT click leaves view, runs on");notes.clear();run(1000);CHECK(notes.size()==8,"keeps running");
 press(1,1100);CHECK(ui->quantizer_scale_==SCALE_PHRYGIAN,"hold RIGHT: quantizer %d",ui->quantizer_scale_);
 // all scales
 static const int S[8][12]={{0},{0,1,3,5,7,8,10,-1},{0,2,3,5,7,9,10,-1},{0,2,3,5,7,8,10,-1},{0,3,5,7,10,-1},{0,2,3,5,7,8,11,-1},{0,3,7,10,-1},{0,1,2,3,4,5,6,7,8,9,10,11}};
 ui->seq_lock_=.5f;
 for(int s=1;s<8;s++){ui->quantizer_scale_=s;run(300);notes.clear();run(6000);for(float n:notes){bool ok=false;for(int k=0;k<12&&S[s][k]>=0;k++)ok|=S[s][k]==((int)n)%12&&n==floorf(n);CHECK(ok,"scale %d note %g",s,n);}}
 // menu light 8, all eight colours
 g_sw[0]=true;run(30);g_sw[1]=true;run(60);g_sw[0]=g_sw[1]=false;run(60);CHECK(ui->mode_==UI_MODE_CHANGE_OPTIONS,"menu");
 ui->option_index_=7;std::vector<int> seen;for(int k=0;k<8;k++){seen.push_back(ui->quantizer_scale_);press(1,60);run(60);}printf("menu scales:");for(int x:seen)printf(" %d",x);printf("\n");for(int k=1;k<8;k++)CHECK(seen[k]==(seen[0]+k)%8,"menu order");
 ui->quantizer_scale_=6;g_sw[0]=true;run(30);g_sw[1]=true;run(60);g_sw[0]=g_sw[1]=false;run(400);CHECK(ui->mode_==UI_MODE_NORMAL,"menu left");
 // save / power cycle
 ui->seq_lock_=1;ui->seq_length_=5;ui->seq_range_=1;patch.filter_type=3;patch.filter_resonance=.5f;run(2000);ui->SaveState();uint16_t c=ui->turing_.contents();int sv=g_saves;run(20000);CHECK(g_saves==sv,"no flash writes while playing: %d",g_saves-sv);
 boot();CHECK(ui->turing_.contents()==c&&ui->seq_length_==5&&ui->seq_lock_==1&&ui->seq_range_==1&&ui->quantizer_scale_==6&&patch.filter_type==3&&!ui->seq_enabled_,"restore %x %x len %d lock %g range %g scale %d filt %d",ui->turing_.contents(),c,ui->seq_length_,ui->seq_lock_,ui->seq_range_,ui->quantizer_scale_,patch.filter_type);
 clk=false;run(300);press(0,1100);CHECK(ui->turing_.contents()==c,"loop survives power cycle and switching on");
 press(0,1100);CHECK(!ui->seq_enabled_,"LEFT 1 s in view = off");
 printf(fails?"%d FAILURES\n":"all UI tests passed\n",fails);return fails!=0;}
