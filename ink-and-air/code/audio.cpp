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
#include "piano.h"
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
#include "comedy.h"
int main(){
 double duration,wet,decay,tint;
 cin>>duration>>wet>>decay>>tint;
 buf.resize(ceil(duration*SR));vector<Note> notes;Note n;
 while(cin>>n.t>>n.end>>n.key>>n.vel>>n.cents>>n.inst>>n.amp>>n.pan>>n.shade>>n.part)notes.push_back(n);
 if(notes.empty())return 1;
 keys(notes);for(auto &nn:notes)if(nn.inst==142)trumpet(nn);else if(nn.inst>=128)tone(nn);
 room(wet,decay,tint);
 fwrite(buf.data(),sizeof(Stereo),buf.size(),stdout);
}
