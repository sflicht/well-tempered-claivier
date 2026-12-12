// Stereo performance renderer. Build with build.sh. No sound server required.
#include <array>
#include <vector>
#include <iostream>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <cstdint>
using namespace std;
extern "C" {
void* new_fluid_settings();
int fluid_settings_setnum(void*,const char*,double);
int fluid_settings_setint(void*,const char*,int);
void* new_fluid_synth(void*);
int fluid_synth_sfload(void*,const char*,int);
int fluid_synth_set_interp_method(void*,int,int);
int fluid_synth_program_select(void*,int,int,int,int);
int fluid_synth_pitch_bend(void*,int,int);
int fluid_synth_cc(void*,int,int,int);
int fluid_synth_noteon(void*,int,int,int);
int fluid_synth_noteoff(void*,int,int);
int fluid_synth_write_float(void*,int,void*,int,int,void*,int,int);
void delete_fluid_synth(void*);
void delete_fluid_settings(void*);
}
constexpr int SR=44100;
constexpr double pi=3.14159265358979323846;
using Stereo=array<float,2>;
struct Note {double t,end,amp,pan,cents,shade;int key,vel,inst,part;};
vector<Stereo> buf;
struct Ev{int frame,flag,num;};
inline double limit(double v,double a=0,double b=1){return min(b,max(a,v));}
void keys(vector<Note>& notes){
 vector<Ev> actions;
 for(int i=0;i<(int)notes.size();i++){
  auto& n=notes[i];if(n.inst>=128)continue;
  actions.push_back({int(n.t*SR),1,i});actions.push_back({int(n.end*SR),0,i});
 }
 if(!actions.size())return;
 sort(actions.begin(),actions.end(),[](auto a,auto b){return a.frame==b.frame?a.flag<b.flag:a.frame<b.frame;});
 void* s=new_fluid_settings();
 fluid_settings_setnum(s,"synth.sample-rate",SR);
 fluid_settings_setnum(s,"synth.gain",.62);
 fluid_settings_setint(s,"synth.midi-channels",128);
 fluid_settings_setint(s,"synth.polyphony",384);
 fluid_settings_setint(s,"synth.reverb.active",0);
 fluid_settings_setint(s,"synth.chorus.active",0);
 void* f=new_fluid_synth(s);
 const char* font=getenv("CLAVIER_SF2");
 int bank=fluid_synth_sfload(f,font?font:"/usr/share/sounds/sf2/TimGM6mb.sf2",0);
 if(bank<0)exit(2);
 fluid_synth_set_interp_method(f,-1,7);
 int prev=0;
 array<int,128> freeAt={}; vector<int> ch(notes.size());
 for(auto& ev:actions){
  auto& n=notes[ev.num];int at=min((int)buf.size(),max(0,ev.frame));
  if(at>prev)fluid_synth_write_float(f,at-prev,buf[prev].data(),0,2,buf[prev].data(),1,2);
  prev=at;
  if(ev.flag){
   int channel=min_element(freeAt.begin(),freeAt.end())-freeAt.begin();
   if(freeAt[channel]>at){cerr<<"Channel pool exhausted";exit(1);}
   freeAt[channel]=int(n.end*SR);ch[ev.num]=channel;
   fluid_synth_program_select(f,channel,bank,0,n.inst);
   fluid_synth_pitch_bend(f,channel,round(8192+n.cents*40.96));
   fluid_synth_cc(f,channel,10,round(64+55*n.pan));
   fluid_synth_cc(f,channel,7,int(limit(98*sqrt(n.amp),3,127)));
   fluid_synth_noteon(f,channel,n.key,n.vel);
  }else fluid_synth_noteoff(f,ch[ev.num],n.key);
 }
 if(prev<buf.size())fluid_synth_write_float(f,buf.size()-prev,buf[prev].data(),0,2,buf[prev].data(),1,2);
 delete_fluid_synth(f);delete_fluid_settings(s);
}
// Eight unequal delays, orthogonal Householder feedback and low-pass loss.
// Moving the early reflections changes the sense of space independently of decay.
void room(float wet,float decay,float tint){
 int dl[8]={1471,1597,1783,1999,2161,2411,2617,2903};float loss[8],lp[8]={};
 vector<float> lines[8];int p[8]={};
 for(int i=0;i<8;i++){lines[i].resize(dl[i]);loss[i]=pow(.001,dl[i]/(decay*SR));}
 float damp=limit(.58-tint*.15,.32,.80);
 vector<Stereo> delay(8192);
 float low[2]={},sub[2]={},dc[2]={};
 for(int j=0;j<buf.size();j++){
  auto orig=buf[j];delay[j%8192]=orig;
  float f[8],sum=0;
  for(int k=0;k<8;k++){
   float x=lines[k][p[k]];lp[k]+= (1-damp)*(x-lp[k]);sum+=(f[k]=lp[k]);
  }
  for(int k=0;k<8;k++){
   float in=delay[(j-547+8192)%8192][k%2]*(k==1||k==2||k==4||k==7?-.52f:.52f);
   lines[k][p[k]]=in+loss[k]*(f[k]-.25f*sum);
   if(++p[k]>=dl[k])p[k]=0;
  }
  for(int k=0;k<2;k++){
   float early=delay[(j-737-189*k+8192)%8192][1-k]*.48f+delay[(j-1319+324*k+8192)%8192][k]*.29f-delay[(j-1735-331*k+8192)%8192][1-k]*.37f+delay[(j-2309+225*k+8192)%8192][k]*.22f;
   float diffuse=k?(f[0]+f[2]-f[4]-f[6]):(f[1]-f[3]+f[5]-f[7]);
   float v=orig[k]+wet*(early+diffuse*.53f);
   low[k]+=.28f*(v-low[k]);sub[k]+=.036f*(v-sub[k]);
   v+=tint*(v-low[k])+.045f*sub[k];dc[k]+=.003f*(v-dc[k]);
   buf[j][k]=(v-dc[k])*limit((buf.size()-j)/double(SR*.68));
  }
 }
}
#include "stops.h"
int main(){
 double duration,wet,decay,tint;
 cin>>duration>>wet>>decay>>tint;
 buf.resize(ceil(duration*SR));vector<Note> notes;Note n;
 while(cin>>n.t>>n.end>>n.key>>n.vel>>n.cents>>n.inst>>n.amp>>n.pan>>n.shade>>n.part)notes.push_back(n);
 if(notes.empty())return 1;
 keys(notes);for(auto &nn:notes)if(nn.inst>=128)tone(nn);
 room(wet,decay,tint);
 fwrite(buf.data(),sizeof(Stereo),buf.size(),stdout);
}
