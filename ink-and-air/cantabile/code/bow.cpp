// Bowed-gut excitation. One damped set of partials per vibrating string.
// At release, each partial leaves the driven pitch and rings at its own
// unstopped mode. consort.py adds the body response and performance space.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <vector>
using std::min;
using std::max;

namespace {
constexpr int rate=44100, N=16384, maxModes=96;
constexpr double pi=3.14159265358979323846;
float sines[N+1];
inline float wave(double cycles){
    double t=cycles*N;
    int64_t j=int64_t(t); if(t<j)--j;
    float k=float(t-j);int i=j&(N-1);
    return sines[i]+k*(sines[i+1]-sines[i]);
}
inline double clip(double x,double lo=0,double hi=1){return min(hi,max(lo,x));}
inline double smooth(double x){x=clip(x);return x*x*(3-2*x);}
struct Noise {
    uint32_t bits;
    double next(){
        bits^=bits<<13;bits^=bits>>17;bits^=bits<<5;
        return int32_t(bits)/2147483648.;
    }
};
struct Note{
    double on, off, hz, force, tension, slur, into, join, swell, reach, weight;
    double edge, span, vigour, pitch, bow, level, finish, height, lift, phrasing, veil;
    int seed;
};
struct Harmonic {
    double amp, phase, twist, rattle, lean, drift, color, dispersion;
};
void excite(const Note& k,std::vector<float>& out){
    Noise rand{uint32_t(k.seed)};
    const double d=k.off-k.on, f=k.hz;
    const int count=min(maxModes,int(12500/f));
    const double open=k.height, force=k.force, slur=k.slur, veil=k.veil;
    const double length=min((.29+.064*veil)*d,(.031+2.8/f+.066*(1-force))*(1+.55*k.phrasing+.35*veil))*(1-.51*slur);
    const double release=(.083+4.6/f+.022*open+.022*k.finish+.021*veil)*(1-.55*k.into);
    const double soft=.144*clip(k.edge,-1,1)+.85*(force-.58)-.26*veil;
    const double br=.112+.024*rand.next()+.027*(1-force)+.048*veil;
    const double roll=.843-.22*soft+.044*veil;
    const double slope=1/(7040+2210*soft);
    const double stiffness=(.000013+.000015*open)*(.85+.22*rand.next());
    std::array<Harmonic,maxModes+1> modes{};
    for(int h=1;h<=count;h++){
        double w=f*h;
        const double pos=br*h;
        auto& a=modes[h];
        a.amp=(h==1?.91-.075*veil:h==2?.96-.097*veil:1.)*pow(h,-roll)*(1+.11*rand.next())*(1-smooth((w-9800)/2600))/
               (1+pow(w*slope,3.3));
        // The hair spreads out at the string. A knot moves with the bow.
        a.phase=.024*rand.next()+.051*wave(pos);
        a.twist=.142*rand.next()*(1+min(1.,w/3500));
        a.rattle=.22*rand.next();
        a.lean=.12*wave(pos+.21*rand.next());
        a.drift=rand.next();
        a.color=min(2.2,.07*h+w/4900);
        a.dispersion=w*min(.032,.5*stiffness*(h*h-1));
    }
    const int start=int(k.on*rate+.5), stop=min(int(out.size()),start+int((d+release+.005)*rate));
    const double entry=.5*(rand.next()+1),vphase=.5*(rand.next()+1);
    const double direction=k.reach;
    const double pressure=1+.09*rand.next();
    const double startbend=rand.next()*3.4-4.2+k.join;
    const double finger=(.016+1.33/f)*(.66+.52*(1-slur));
    const double stopPitch=(rand.next()*3-1);
    const double startRough=rand.next();
    const double vpeak=.72+.28*rand.next();
    double phase=entry, v1=0,v2=0,v3=0, saw=0, shift=0;
    double tint=0,air=0;
    for(int i=max(0,start);i<stop;i++){
        double t=(i-start)/double(rate), y=clip(t/d),free=max(0.,t-d);
        double r=rand.next();
        v1+=.0075*(r-v1);v2+=.0014*(r-v2);v3+=.00045*(r-v3);
        double a=wave(1.07*(t+k.on)+.046*vphase);
        double lift=wave(.71*(t+k.on)+.16*vphase+.19*a);
        double move=wave(.65*y-.116+.118*k.bow);
        double breath=wave(.37*(t+k.on)+.1*entry);
        // One deliberate bow stroke. Longer durations have quiet changes
        // of direction that do not restart the note or reset the left hand.
        double crossing=0;
        if(d>3.5){
            double j=t/(d/ceil(d/3.47));
            crossing=exp(-pow((j-round(j))/.021,2))*smooth(t/.5)*smooth((d-t)/.45);
        }
        const double bow=clip(.50+.27*move+.12*breath+.09*lift+.55*v3+.13*k.bow);
        // A dissonance on a held note increases contact until the
        // approaching step of resolution. Listen to the tenor against
        // the other players even when rendering a single part.
        const double pull=k.tension*smooth((t-k.swell+.32)/.46)*
                          (1-smooth((t-k.swell-.16)/.58));
        const double anticip=smooth((t-d+.034)/.034);
        const double turn=k.lift*(2*y-1)+.16*pull;
        double speed=pressure*(.58-.074*veil+.49*bow+.077*lift+turn-.27*crossing+.26*v2+.2*v1+.078*breath);
        speed*=1+(.084+.187*force)*(1-slur)*exp(-t/.079)*(1-.57*veil);
        speed*=1-(.183+.21*(1-k.into)+.18*k.finish+.069*veil)*smooth((y-.53)/.47);
        double vibPhase=k.vigour*t+vphase+.105*wave(.77*t+entry)+.034*wave(1.68*t+entry);
        double vibrato=k.span*(.56+.30*bow+.19*lift+.21*pull)*smooth((t-.048-.051*veil)/(.087+.11*vpeak));
        vibrato*=1-.75*smooth((y-.74)/.29);
        double cent=k.pitch+vibrato*wave(vibPhase)+1.7*breath+1.34*a+14*v3+13*v2+10*v1;
        cent+=startbend*exp(-t/finger)+(.088+min(1.,8./f))*startRough*exp(-t/.026)*wave(46*t)*17;
        cent+=.54*speed+free*stopPitch+direction*anticip;
        // Gut does not settle immediately onto the bow's periodic movement.
        double tooth=exp(-t/(.036+2.71/f))*(1-.61*slur)+.25*crossing;
        saw+=.066*(r-saw);
        phase+=f/rate*(1+.00057762*cent+.0043*saw+.054*saw*tooth);
        const double phaseNoise=.00192*v1+.00077*saw+.0058*saw*tooth;
        const double lateral=.014*lift+.020*breath+.031*v2+.015*move;
        const double brightness=(soft*.38+.19*(speed-.9)+.092*move+.051*breath+.05*lift
                                 +.76*v2+.19*v1+.226*tooth-.76*smooth(free/release)-.042*k.weight);
        const double pitchCycle=phase+phaseNoise;
        double result=0;
        for(int h=1;h<=count;h++){
            const auto &m=modes[h];
            // Vibrating string, contact point, bridge admittance.
            double b=(br+lateral)*h;
            double contact=.98+.102*wave(.246+b)+.14*wave(.123+2*b)+m.lean;
            double color=max(.08,1+m.color*brightness+m.rattle*lift+m.drift*(.053*move+.046*a));
            double phaseh=pitchCycle*h+m.phase+m.dispersion*free+m.twist*(.36*lift+.19*breath+.99*saw*tooth);
            result+=m.amp*contact*color*wave(phaseh);
        }
        // Hair noise has a broad rosiny band plus roughness at the string.
        air+=.68*(r-air); tint+=.12*(air-tint);
        shift+=.032*(tint-shift);
        double noise=.14*(air-tint)+.39*(tint-shift)+.55*(shift-v1);
        double transient=(.76+1.48*force)*tooth+.16*crossing;
        double nval=(.53+.42*bow+transient*(2.75-.88*veil))*noise;
        double grab=smooth(t/length);
        double friction=smooth(t/.008)*(1-smooth((t-d+.011)/.039));
        double ring=(1-smooth(free/release))*(1-.78*smooth(free/release));
        double envelope=grab*ring;
        double value=k.level*(speed*envelope*result+friction*nval*(.55+.45*speed));
        out[i]+=float(value);
    }
}
}
int main(){
    std::ios::sync_with_stdio(false);
    for(int i=0;i<=N;i++)sines[i]=sin(2*pi*i/N);
    int samples;if(!(std::cin>>samples) || samples<=0)return 1;
    std::vector<float> y(samples);
    Note x;
    while(std::cin>>x.on>>x.off>>x.hz>>x.force>>x.tension>>x.slur>>x.into>>x.join>>x.swell>>x.reach
          >>x.weight>>x.edge>>x.span>>x.vigour>>x.pitch>>x.bow>>x.level>>x.finish>>x.height>>x.lift
          >>x.phrasing>>x.veil>>x.seed){
        if(x.on<0 || x.off<=x.on || x.hz<=0)return 2;
        excite(x,y);
    }
    if(!std::cin.eof())return 2;
    return fwrite(y.data(),sizeof(float),y.size(),stdout)==y.size()?0:3;
}
