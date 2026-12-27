// Host test of the 2.0 Ui: menu light 1 (AUX) and 6 (which
// sequencer), step sequencer view, root quantizer and tuning. Stubs and build
// as for turing_ui_test.cc.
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
static int tb=0; static bool clk=false,pg=false; static std::vector<float> notes,vel; static bool ledR[8],ledG[8],ledY[8];
static void run(int ms){for(int i=0;i<8;i++)ledR[i]=ledG[i]=ledY[i]=false;for(int b=0;b<ms*4;b++){++tb;const ChannelCalibrationData&c=st->calibration_data(CV_ADC_CHANNEL_TRIGGER);float w=clk&&tb%500<100?1.f:0.f;g_cv[CV_ADC_CHANNEL_TRIGGER]=(w-c.offset)/c.scale;ui->Poll();bool g=mod.trigger>.3f;if(g&&!pg){notes.push_back(mod.note);vel.push_back(mod.trigger);}pg=g;for(int i=0;i<8;i++){ledR[i]|=g_led[i]==0xff0000;ledG[i]|=g_led[i]==0x00ff00;ledY[i]|=g_led[i]&&g_led[i]!=0xff0000&&g_led[i]!=0x00ff00;}}}
static void press(int i,int ms){g_sw[i]=true;run(ms);g_sw[i]=false;run(30);}
static void click(int i){press(i,80);run(400);}
static void both(){g_sw[0]=true;run(30);g_sw[1]=true;run(60);g_sw[0]=g_sw[1]=false;run(400);}
static void light(int n){for(int k=0;k<9&&ui->option_index_!=n;k++)press(0,60);CHECK(ui->option_index_==n,"light %d reachable",n+1);}
static void voct(float v){g_patched[CV_ADC_CHANNEL_V_OCT]=true;const ChannelCalibrationData&c=st->calibration_data(CV_ADC_CHANNEL_V_OCT);g_cv[CV_ADC_CHANNEL_V_OCT]=(v-c.offset)/c.scale;}
static bool near(float a,float b,float e=.02f){return fabsf(a-b)<e;}
static void range(int r){ui->octave_=(r+.5f)/PITCH_RANGE_COUNT;run(20);}
int main(){
 for(int i=0;i<7;i++)g_pot[i]=.5f;
 CHECK(sizeof(State)==24,"State size");
 boot();run(300);voct(0);
 CHECK(ui->seq_type_==SEQUENCER_STEP&&ui->step_values_[0]==8&&ui->step_values_[1]==16&&ui->step_values_[2]==4,"defaults %d %d %d %d",ui->seq_type_,ui->step_values_[0],ui->step_values_[1],ui->step_values_[2]);
 // light 1: normal + four suboscillators
 both();CHECK(ui->mode_==UI_MODE_CHANGE_OPTIONS,"menu");light(0);
 int want[5][2]={{0,-1},{2,1},{2,2},{2,4},{2,5}};
 for(int k=0;k<6;k++){const int*w=want[k%5];CHECK(patch.aux_output_option==w[0]&&(w[1]<0||patch.aux_subosc_option==w[1]),"aux %d: %d %d",k,patch.aux_output_option,patch.aux_subosc_option);
  run(300);if(k%5==0)CHECK(ledR[0]&&!ledG[0]&&!ledY[0],"aux red");else if(k%2)CHECK(ledG[0]&&!ledR[0]&&!ledY[0],"aux green %d",k);else CHECK(ledY[0]&&!ledG[0]&&!ledR[0],"aux orange %d",k);
  press(1,60);run(50);}
 // light 6 is always there
 light(5);run(300);CHECK(ledG[5]&&!ledR[5],"default step");press(1,60);run(300);CHECK(!ledR[5]&&ledY[5]&&!ledG[5],"light 6 yellow = Turing");
 press(1,60);CHECK(ui->seq_type_==SEQUENCER_STEP,"step chosen");run(300);CHECK(ledG[5]&&!ledR[5]&&!ledY[5],"light 6 green = step");
 both();CHECK(ui->mode_==UI_MODE_NORMAL&&!ui->seq_enabled_,"menu left, still off");
 // step sequencer
 press(0,1100);CHECK(ui->seq_enabled_&&ui->seq_pots_locked_,"on");
 g_patched[CV_ADC_CHANNEL_TRIGGER]=true;clk=true;run(3000);notes.clear();run(16000);
 CHECK(notes.size()==64,"density 8 of 16: %d in 8 bars",(int)notes.size());
 for(size_t i=8;i<notes.size();i++)CHECK(notes[i]==notes[i-8],"pattern repeats");
 run(4000);{bool all=true,other=false;for(int i=0;i<8;i++){all&=ledG[i];other|=ledR[i]||ledY[i];}CHECK(all&&!other,"running light green");}
 g_pot[4]=1;run(300);CHECK(ui->step_values_[0]==16,"density %d",ui->step_values_[0]);g_pot[5]=.2f;run(300);CHECK(ui->step_values_[1]==4,"length %d",ui->step_values_[1]);
 run(2000);notes.clear();run(2000);CHECK(notes.size()==16,"density 16 %d",(int)notes.size());for(size_t i=4;i<notes.size();i++)CHECK(notes[i]==notes[i-4],"length 4");
 CHECK(ui->seq_length_==8&&near(ui->seq_lock_,16/31.f),"Turing settings untouched");
 uint16_t seed=ui->step_seed_;click(1);CHECK(ui->step_seed_!=seed&&ui->step_seed_<16384,"RIGHT click: new pattern");
 press(1,1100);CHECK(ui->quantizer_scale_==SCALE_PHRYGIAN&&!ui->seq_clear_,"RIGHT 1 s: quantizer in step view");
 // V/OCT moves the pattern in parallel, in semitones
 run(1000);notes.clear();run(500);std::vector<float> a=notes;voct(1.2f);run(500);notes.clear();run(500);CHECK(a.size()==4&&notes.size()==4,"n");for(int i=0;i<4;i++)CHECK(notes[i]==a[i]+1,"transpose %g %g",a[i],notes[i]);
 // quantizer off: V/OCT makes the steps random instead, the pitch stays
 ui->quantizer_scale_=SCALE_OFF;voct(0);g_pot[5]=1;run(600);CHECK(ui->step_values_[1]==16,"length 16");run(2000);notes.clear();run(2000);a=notes;CHECK(a.size()==16,"16 steps");
 {int d=0;voct(60);for(int k=0;k<4;k++){notes.clear();run(2000);CHECK(notes.size()==16,"random plays on");for(size_t i=0;i<notes.size();i++){d+=notes[i]!=a[i];bool in=false;for(float x:a)in|=x==notes[i];CHECK(in,"random note %g not from the pattern",notes[i]);}}CHECK(d>30,"5 V random: %d of 64 differ",d);
  d=0;voct(30);for(int k=0;k<8;k++){notes.clear();run(2000);for(size_t i=0;i<notes.size()&&i<16;i++)d+=notes[i]!=a[i];}CHECK(d>25&&d<90,"2.5 V half random: %d of 128 differ",d);
  for(int v=0;v>-60;v-=24){voct(v);run(2000);notes.clear();run(2000);CHECK(notes==a,"back in time at %d",v);}voct(2);run(125);notes.clear();run(1875);CHECK(notes.size()==15&&notes[0]==a[1],"2 semitones are not random");run(0);}
 g_pot[5]=.2f;run(600);ui->quantizer_scale_=SCALE_PHRYGIAN;voct(0);
 // switch to Turing in the menu while running with the view open; pots must not jump
 std::vector<uint8_t> sv(ui->step_values_,ui->step_values_+3);
 both();light(5);press(1,60);both();CHECK(ui->seq_enabled_&&ui->seq_type_==SEQUENCER_TURING&&ui->seq_pots_locked_,"handed over, view kept");
 run(500);CHECK(ui->seq_length_==8&&near(ui->seq_lock_,16/31.f)&&near(ui->seq_range_,10/15.f),"no jump %d %g %g",ui->seq_length_,ui->seq_lock_,ui->seq_range_);
 CHECK(!(patch.trig_response_option&2),"no velocity in Turing");
 run(4000);{bool y=false,g=false;for(int i=0;i<8;i++){y|=ledY[i];g|=ledG[i]||ledR[i];}CHECK(y&&!g,"bits yellow");}
 g_pot[5]=1;run(2000);CHECK(ui->seq_lock_==1,"lock");CHECK(ui->step_values_[0]==sv[0]&&ui->step_values_[1]==sv[1]&&ui->step_values_[2]==sv[2],"step settings kept");
 // Turing with the quantizer: V/OCT moves the root, not the lock
 run(2000);notes.clear();run(1000);a=notes;CHECK(a.size()==8,"loop");for(int v=-30;v<=30;v+=5){voct(v+.2f);run(1000);notes.clear();run(1000);CHECK(notes.size()==8,"n");for(size_t i=0;i<notes.size();i++)CHECK(notes[i]==a[i]+v,"root %d: %g %g",v,a[i],notes[i]);}voct(0);
 // without it, V/OCT moves the lock and not the pitch
 ui->quantizer_scale_=SCALE_OFF;run(2000);notes.clear();run(1000);a=notes;voct(24);run(1000);notes.clear();run(1000);CHECK(notes==a,"off: pitch untouched");voct(-30);run(1000);notes.clear();run(1000);CHECK(notes!=a,"off: -2.5 V opens the loop");voct(0);ui->quantizer_scale_=SCALE_PHRYGIAN;
 // leave the view, tweak, come straight back to the same one
 click(0);CHECK(ui->seq_enabled_&&!ui->seq_pots_locked_,"left");press(0,1100);CHECK(ui->seq_type_==SEQUENCER_TURING&&ui->seq_pots_locked_,"back");
 press(0,1100);CHECK(!ui->seq_enabled_,"off");
 // root: FREQUENCY in semitones
 voct(0);range(4);bool seen[128]={0};g_pot[0]=0;run(500);
 for(int k=0;k<=400;k++){g_pot[0]=k/400.f;run(k==400?500:5);float n=patch.note;CHECK(near(n,roundf(n),.001f),"root %g",n);seen[(int)roundf(n)]=true;}
 run(300);for(int n=PITCH_RANGE_LOW,c=(int)roundf(WideRangeNote(4,0));n<1;n++)for(int d=-7;d<=7;d++)CHECK(seen[c+d],"root %d reachable",d);
 // steady against pot noise at a boundary
 g_pot[0]=.5f+.5f/14;run(300);{float first=patch.note;int ch=0;for(int k=0;k<400;k++){g_pot[0]=.5f+.5f/14+((k*7)%11-5)*.0008f;run(2);ch+=patch.note!=first;first=patch.note;}CHECK(ch<=1,"flutter %d",ch);}
 g_pot[0]=.5f;run(300);
 // passing through the ranges leaves the tuning alone, also with the quantizer off
 ui->quantizer_scale_=SCALE_OFF;g_pot[0]=.53f;run(300);for(int r=4;r<PITCH_RANGE_COUNT;r++)range(r);for(int r=PITCH_RANGE_COUNT-1;r>=4;r--)range(r);
 CHECK(ui->root_tuning_==0,"tuning untouched %g",ui->root_tuning_);ui->quantizer_scale_=SCALE_PHRYGIAN;g_pot[0]=.5f;run(300);float root=patch.note;CHECK(near(root,roundf(root),.001f),"root");
 // tune
 range(PITCH_RANGE_PRECISION);CHECK(near(patch.note,root,.01f),"no jump into fine tuning %g %g",patch.note,root);
 g_pot[0]=.62f;run(400);float tuned=patch.note;CHECK(tuned-root>.1f&&tuned-root<.4f,"fine %g",tuned-root);CHECK(near(ui->root_tuning_,tuned-root),"tuning %g",ui->root_tuning_);
 range(4);g_pot[0]=.5f;run(300);CHECK(near(patch.note,root+tuned-root),"tuning kept: %g",patch.note);g_pot[0]=1;run(300);CHECK(near(patch.note,root+7+tuned-root),"for every root: %g",patch.note);
 g_pot[0]=.5f;run(300);range(PITCH_RANGE_OCTAVES);run(100);{float x=patch.note-(tuned-root);CHECK(near(x,roundf(x),.02f),"octaves keep root and tuning %g",patch.note);float b=patch.note;g_pot[0]=.75f;run(400);CHECK(patch.note>b&&near(fmodf(patch.note-b,12),0),"octave steps %g",patch.note-b);}
 g_pot[0]=.5f;range(4);
 // LFO range stays stepless
 range(PITCH_RANGE_LOW);g_pot[0]=.533f;run(300);CHECK(!near(patch.note-ui->root_tuning_,roundf(patch.note-ui->root_tuning_),.02f),"lfo");range(4);
 // power cycle: everything back
 for(int t=0;t<200;t++){srand(t);int d=1+rand()%16,l=1+rand()%16,s=rand()%8,ty=rand()%2,sd=rand()%16384,m=(int[]){0,1,3}[rand()%3],lv=rand()%2,ax=rand()%2*2,so=(int[]){1,2,4,5}[rand()%4],tr=rand()%2;float tn=(rand()%256-128)/256.f;
  ui->step_values_[0]=d;ui->step_values_[1]=l;ui->step_values_[2]=s;ui->seq_type_=ty;ui->step_seed_=sd;patch.model_cv_option=m;patch.level_cv_option=lv;patch.aux_output_option=ax;patch.aux_subosc_option=so;patch.trig_response_option=tr;ui->root_tuning_=tn;uint16_t reg=ui->turing_.contents();int e=patch.engine;uint8_t br=ui->bank_last_row_[1];ui->SaveState();boot();
  CHECK(ui->step_values_[0]==d&&ui->step_values_[1]==l&&ui->step_values_[2]==s&&ui->seq_type_==ty&&ui->step_seed_==sd&&patch.model_cv_option==m&&patch.level_cv_option==lv&&patch.aux_output_option==ax&&patch.aux_subosc_option==so&&patch.trig_response_option==tr&&ui->root_tuning_==tn&&ui->turing_.contents()==reg&&patch.engine==e&&ui->bank_last_row_[1]==br&&!ui->seq_enabled_&&ui->seq_lock_==1,"restore %d",t);}
 {int sv=g_saves;ui->seq_type_=SEQUENCER_STEP;run(100);press(0,1100);run(100);sv=g_saves;run(10000);CHECK(g_saves==sv,"no flash writes while playing");}
 printf(fails?"%d FAILURES\n":"all 2.0 tests passed\n",fails);return fails!=0;}
