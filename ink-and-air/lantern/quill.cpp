// Quill. Two 8-foot choirs, close and distant from the nut. Each has
// its own pluck point, plectrum, losses, time of escape and tuning.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace {
constexpr double rate=44100., pi=3.141592653589793;
struct Stereo { float l,r; };
struct Noise {
    uint32_t state;
    double operator()(){
        state^=state<<13;
        state^=state>>17;
        state^=state<<5;
        return 2.*state/4294967296.-1.;
    }
};

inline double cents(double v) {return std::exp2(v/1200.);}
inline int samples(double t){return int(std::round(t*rate));}
inline double unit(double x){return std::max(0.,std::min(x,1.));}

// Recursive modal solution of a plucked stiff string. In the initial
// displacement the apex of the triangle is at the quill. Its derivative
// at the far end is the force driving the bridge.
//
// The extra stress of lifting the string relaxes after the pluck.
// Slide the phases of the modes together as that stress lets go.
void mode(float* out,int n,double mag,double hz,double phase,double decay,double lift) {
    constexpr int k=64;
    const double da=2*pi*hz/rate;
    const double radius=std::exp(-decay/rate);
    double x=mag*std::cos(phase),y=mag*std::sin(phase);
    int i=0;
    while(i<n){
        const double a=da*(1.+lift);
        const double c=radius*std::cos(a),s=radius*std::sin(a);
        const int stop=std::min(i+(i<22050?k:n),n);
        for(;i<stop;i++){
            out[i]+=float(x);
            double z=x;
            x=z*c-y*s;
            y=z*s+y*c;
        }
        lift*=.98672;
    }
}

// A few short pulses of coloured noise. A scrape before escape, a soft
// strike on the rail and a double tap as the tongue resets and jack falls.
void action(Stereo* out,int n,int start,Noise& rnd,double gain,double freq,double duration,double place) {
    int len=std::min(n-start,samples(7*duration));
    const float a=float(1.-std::exp(-2*pi*freq/rate));
    float low=0,body=0,v=0;
    double level=gain*(1+.15*rnd()),fall=std::exp(-1./(duration*rate));
    for(int i=0;i<len;i++){
        low+=a*(float(rnd())-low);
        body+=a*(low-body);
        v+=.013f*(body-v);
        double p=(body-v)*level*std::min(1.,i/11.);
        level*=fall;
        if(i+start<0)continue;
        out[i+start].l+=float((1.-place)*p);
        out[i+start].r+=float((1.+place)*p);
    }
}

void pluck(Stereo* left,int n,int key,int index,double hz,double velocity,int duration,bool front,double trim) {
    // Fixed small variations in bridge position and quill shape belong
    // to each jack. Only the motion of the player varies between strokes.
    Noise wood{uint32_t(190003*(key+2)+5149*front)};
    Noise hand{uint32_t(12403*(index+1)+93377*(key+5)+4157*front)};
    const double reg=unit((key-32.)/54.);
    const double place=.31*(reg-.49)+(front?.036:-.036);
    const double tuning=.40*wood()+(front?-.85:2.15+.92*wood());
    const double pitch=hz*cents(tuning+.11*hand());
    const double point=(front?.062:.027)*std::exp2(1.2*reg)
                       *(1.+.026*wood()+.004*hand());
    const double gain=trim*(front?1.:.59)*std::exp2((velocity-58)/48.)
                      *(1.+.06*wood()+.018*hand())*(1.28-.56*reg);
    const double lift=(.00105-.00084*reg)*(1.+.18*wood()+.17*hand());
    const double wire=(.000009+.000049*std::pow(reg,4))*(1.+.22*wood());
    const double contact=unit(.5+(velocity-58)*.012+.12*wood()+.075*hand());
    const double edge=4800+2000*contact+900*wood();
    const double stop=.046-.024*reg+.004*wood();
    const int len=std::min({n,duration+samples(8*stop),samples(8.)});
    std::vector<float> force(len,0.f);
    for(int h=1;h<=148;h++){
        const double f=h*pitch*std::sqrt(1+wire*(h*h-1));
        if(f>15800)break;
        double mag=std::sin(pi*h*point)/(h*std::sin(pi*point));
        // A finite edge rounds the triangular displacement.
        mag*=std::exp(-.58*std::pow(f/edge,1.8));
        mag*=(1.+.29*wood())*(.93+.035*std::sqrt(f/300.));
        if(std::abs(mag)<.001)continue;
        const double phase=pi*h+.21*wood()+.08*hand();
        const double loss=(1.3+.0018*pitch+.00225*f+.000000138*f*f)*(1.+.34*wood());
        mode(force.data(),std::min(len,samples(9./loss)),mag,f,phase,loss,lift);
        // Slowly decaying horizontal component. There is a slight
        // difference in effective length at the sides of the bridge pin.
        if(h<14){
            const double slow=loss*(.33+.08*wood());
            mode(force.data(),std::min(len,samples(8./slow)),
                 mag*(.35+.08*wood()),f*cents(.69*wood()),phase+1.4*wood(),slow,lift);
        }
    }
    // The brief, high after-ring at the nut has no exact harmonic
    // relation to the speaking length. Keep its energy below the pluck.
    for(int h=1;h<=4;h++){
        double f=(1790+1120*reg+100*wood())*h;
        mode(force.data(),std::min(len,samples(.135)),
             (.057+.015*hand())/h,f,wood()*pi,47.+18*h,0.);
    }
    const float down=float(std::exp(-1./(stop*rate)));
    float damper=1.f,lower=0.f;
    for(int i=0;i<len;i++){
        float x=force[i]*float(gain*.031*std::min(1.,i/21.));
        if(i>=duration){
            damper*=down;
            lower+=.21f*(x-lower);
            x=damper*(x*damper+lower*(1-damper));
        }
        left[i].l+=x*float(1.-place);
        left[i].r+=x*float(1.+place);
    }
}
}

extern "C" void excite(Stereo* out,int n,int start,int stop,int key,double pitch,double velocity,int index,double trim) {
    Noise j{uint32_t(103*key+5953*(index+1)+271)};
    const double v=std::exp2((velocity-58.)/60.);
    const double place=.18*(unit((key-32.)/54.)-.5);
    action(out,n,start-samples(.0017),j,.088*v,8900,.0025,place);
    action(out,n,start+samples(.004+.001*j()),j,.049*v,4800,.0051,place);
    action(out,n,start+samples(.012+.002*j()),j,.12*v,1380,.0061,place);
    action(out,n,stop+samples(.003+.001*j()),j,.047*v,5200,.005,place);
    action(out,n,stop+samples(.019+.003*j()),j,.16*v,1030,.008,place);
    pluck(out+start,n-start,key,index,pitch,velocity,stop-start,true,trim);
    int t=start+samples(.00166+.00043*j()+.00048*std::sin(key*3.7));
    if(t<n)pluck(out+t,n-t,key,index,pitch,velocity,stop-start,false,trim);
}
