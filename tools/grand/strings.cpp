// One stereo piano key. Source recordings include the natural beating of the
// strings. The damper makes contact continuously and a held pedal can catch
// a key after the finger has left. Each voice is heard from the same seat.
#include <cmath>
#include <algorithm>
using namespace std;
constexpr int rate=44100;
struct Stereo {float l,r;};
static inline float cubic(float a,float b,float c,float d,float x){
 return b+.5f*x*((c-a)+x*((2*a-5*b+4*c-d)+x*(3*(b-c)+d-a)));
}
extern "C" void key(Stereo* dst,int n,const Stereo* src,int frames,int start,int trim,int shift,double step,
 float left,float right,float wide,int off,int lift,float depth,float tau,float dark){
 int j=max(0,-start);
 double pos=trim+j*step;
 int last=min(n-start,j+int((frames-4-abs(shift)-pos)/step));
 float env=1.f,u=0,v=0,zl=0,zr=0;
 const float closing=expf(-1.f/(rate*.012f));
 const float a=1.f-expf(-6.283185f*dark/rate);
 float damper=0;const float c=1.f/(rate*tau);
 for(;j<last;j++,pos+=step){
  int i=int(pos),k=i+shift;float x=pos-i;
  if(i<1||k<1) continue;
  float l=cubic(src[i-1].l,src[i].l,src[i+1].l,src[i+2].l,x);
  float r=cubic(src[k-1].r,src[k].r,src[k+1].r,src[k+2].r,x);
  if(j>=off){
   float to=j<lift?1-depth:1;
   damper=to+(damper-to)*closing;
   env*=1.f-c*damper;
   if(env<.0004f)break;
  }
  // The front edge loses more treble as the dampers touch.
  float f=a*(1-.51f*damper);
  zl+=f*(l-zl);zr+=f*(r-zr);
  float g=env*min(1.f,j/128.f)*min(1.f,(last-j)/1152.f);
  float mid=(zl+zr)*.5f,side=(zl-zr)*(.5f*wide);
  dst[j+start].l+=g*left*(mid+side);dst[j+start].r+=g*right*(mid-side);
 }
}
// Sparse early reflections and diffuse decay. Use decorrelated prime delays
// for the two ears and an energy-preserving Householder feedback matrix.
extern "C" void space(Stereo* y,int n,float decay,float wet){
 constexpr int L=8192;
 Stereo past[L]={};float lines[8][4096]={};
 int d[8]={1483,1709,1993,2267,2543,2731,2909,3253},idx[8]={};float rec[8]={},lp[8]={},low[8]={},dc[2]={},v[8];
 for(int j=0;j<8;j++)rec[j]=powf(.001f,d[j]/(rate*decay));
 for(int i=0;i<n;i++){
  past[i%L]=y[i];
  float sum=0;
  for(int j=0;j<8;j++){
   float u=lines[j][idx[j]];
   lp[j]+=.54f*(u-lp[j]);low[j]+=.043f*(lp[j]-low[j]);
   v[j]=lp[j]-.031f*low[j];sum+=v[j];
  }
  for(int j=0;j<8;j++){
   auto s=past[(i+L-528-j*103)%L];
   lines[j][idx[j]]=(j%2?s.r:s.l)*((j==0||j==3||j==4||j==7)?.49f:-.49f)+rec[j]*(v[j]-.25f*sum);
   if(++idx[j]==d[j])idx[j]=0;
  }
  for(int k=0;k<2;k++){
   auto ear=[&](int j,int side){auto p=past[(i+L-j)%L];return side?p.r:p.l;};
   float early=.45f*ear(512+169*k,1-k)-.32f*ear(723-108*k,k)+.27f*ear(1011+308*k,k)-.22f*ear(1571-126*k,1-k)+.17f*ear(2161+21*k,k);
   float late=k?(v[0]-v[2]+v[4]-v[6]):(v[1]+v[3]-v[5]-v[7]);
   float& out=k?y[i].r:y[i].l;
   out+=wet*(early+.53f*late);
   dc[k]+=.0032f*(out-dc[k]);out-=dc[k];
  }
 }
}
