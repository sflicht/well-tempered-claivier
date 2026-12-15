// Wind, pallets and flue pipes of the Vespers positive. One mono signal per part.
// organ.py places the pipes in a room after the stops have been combined.
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
using std::min;
using std::max;
namespace {
constexpr double sr=44100, tau=6.283185307179586;
constexpr int period=2048, step=16;
struct Random {
    uint32_t s;
    double operator()() {
        s^=s<<13; s^=s>>17; s^=s<<5;
        return int32_t(s)*(1./2147483648.);
    }
};
inline double ramp(double x) {
    x=std::clamp(x,0.,1.);
    return x*x*(3-2*x);
}
struct Note {
    double part,on,off,midi,cents,v,bar;
    double hz() const { return 440*std::exp2((midi-69+cents/100)/12); }
};
static_assert(sizeof(Note)==7*sizeof(double));

// A shared, low-rate reservoir trace. Sudden changes of load first pull on
// the wind and then relax as the feeder catches up. No periodic vibrato.
std::vector<float> pressure(const Note *notes, int count, int frames) {
    std::vector<float> a(frames/step+3);
    for(int n=0;n<count;++n){
        auto &e=notes[n];
        if(e.part==4) continue;
        double load=std::clamp(pow(240/e.hz(),.53),.36,2.3);
        a[int(e.on*sr/step)]+=load;
        a[int(e.off*sr/step)]-=load;
    }
    Random r{750131};
    double want=0, pallet=0, feeder=0, rumble=0, hiss=0;
    for(float& val:a) {
        want+=val;
        pallet+=.030*(want-pallet);
        feeder+=.0046*(pallet-feeder);
        rumble+=.0025*(r()-rumble);
        hiss+=.024*(r()-hiss);
        val=.44*(feeder-pallet)+2.9*rumble+1.15*hiss;
    }
    return a;
}

struct Table {
    std::array<float,period+1> v{};
    void partial(int h, double amp, double phase) {
        for(int j=0; j<period; ++j) v[j]+=amp*std::sin(tau*j*h/period+phase);
        v[period]=v[0];
    }
    double get(double phase) const {
        int k=int(phase); double frac=phase-k; k&=period-1;
        return v[k]+frac*(v[k+1]-v[k]);
    }
};
// Broadband jet turbulence is coloured by the mouth and by the pipe.
struct Band {
    double a,b,g,p=0,q=0;
    Band(double hz,double width) {
        double r=std::exp(-.5*tau*width/sr), w=tau*hz/sr;
        a=2*r*std::cos(w); b=-r*r; g=std::sin(w)*std::sqrt(6*(1-r*r));
    }
    double tick(double value) {
        double y=a*p+b*q+g*value;
        q=p; p=y; return y;
    }
};

enum Rank { Gedackt, Principal, Rohrflote, Octave, Superoctave };
struct Pipe {
    int multiple;
    double attack, release, brightness, irregularity;
    std::array<double,18> weight;
};
constexpr Pipe rank[]={
    {1,.043,.094,3020,.025,
      {1,.056,.26,.038,.068,.011,.037,.006,.013,.004,.009,.002,.004,.001,.002}},
    {1,.029,.084,4310,.045,
      {1,.556,.372,.175,.162,.092,.067,.043,.028,.024,.016,.014,.008,.006,.005,.003,.003,.002}},
    {2,.033,.069,3660,.41,
      {1,.097,.219,.042,.126,.037,.039,.01,.031,.011,.008,.004,.003}},
    {2,.023,.066,4670,.72,
      {1,.416,.284,.138,.091,.083,.047,.027,.018,.009,.007,.003,.002}},
    {4,.022,.056,5240,.87,
      {1,.35,.182,.098,.077,.063,.025,.018,.009,.005}}
};
using Stops=std::array<double,5>;
// Voicing balances, not MIDI velocities. Choose a different manual at a
// phrase boundary. Notes tied over the change keep their original pipes.
Stops registration(const Note& e,int piece) {
    int v=int(e.part);
    double m=e.bar;
    if(piece==0) {
        if(m<9) return v==0 ? Stops{.99,.10,.31} : Stops{.74,.17};
        if(m<13) {
            if(v==0) return {.97,.13,.35};
            return v==1 ? Stops{.86,0,.32} : Stops{.73,.21};
        }
        if(m<17) {
            if(v==1) return {.92,.46,.19};
            return v==0 ? Stops{.79,.35,0,.19} : Stops{.69,.42,.14};
        }
        // The fourth is heard before the fugue. Give the second, higher
        // answer its full weight. The low pipes let go as it descends.
        if(m<22) return v<2 ? Stops{.86,.46,.29} : Stops{.70,.40,.16};
        if(m<23) return v==0 ? Stops{.88,.13} : Stops{.79,.14};
        return {.76};
    }
    if(piece==1) {
        if(m<11.5) return {.29,.83,.17};
        if(m<20) return v==0 ? Stops{.32,.99,0,.32} : Stops{.34,.84,.22};
        if(m<33) return {.88,0,.19};
        if(m<48) return v<2 ? Stops{.37,.80,.16} : Stops{.84,.25,.30};
        if(m<55) return v==0 ? Stops{.50,1.02,0,.47,.16} : Stops{.45,.89,0,.42,.14};
        if(v==1 && m>=57) return {.97,.25};
        return {.84,.18};
    }
    return v==0 ? Stops{.86,0,.14} : Stops{.70,.18};
}

void pipe(float* signal,int frames,const Note& e,const std::vector<float>& air,
          int id,double amp,uint32_t event,int piece) {
    auto& spec=rank[id];
    // Keep a pipe's spectrum and standing error on every visit to that key.
    Random make{uint32_t(0xa13c9df1u+812341*id+197237*int(e.midi))};
    Random jet{event+uint32_t(id*1333733)};
    const double f=e.hz()*spec.multiple*std::exp2(spec.irregularity*make()/1200);
    const double body=(1+.063*make())*std::clamp(pow(340/f,.090),.74,1.28);
    const double colour=spec.brightness*(1+.091*make());
    const double cut=.90+.12*make(), length=std::clamp(pow(320/f,.38),.61,1.71);
    Table foot, flue, chiff;
    for(int k=1;k<=int(spec.weight.size());++k) {
        double hz=k*f;
        if(hz>16000) break;
        double level=spec.weight[k-1]*std::exp(-pow(hz/colour,2.22));
        if(k>1) level*=pow(cut,.23*k)*(1+.16*make());
        double angle=1.14*k+.85*make()+.113*k*k;
        (k==1?foot:flue).partial(k,level,angle);
        // Before the fundamental has filled the pipe its higher modes speak.
        if(k>=2 && k<=8) {
            double puff=k==(id==Gedackt || id==Rohrflote?3:2) ? .238 : .091;
            chiff.partial(k,puff*std::exp(-pow(hz/4310,2))*(1+.22*make()),angle);
        }
    }
    const double weight=std::clamp((e.v-64)/36.,-1.25,1.25);
    const double gain=amp*body*(1+.114*weight);
    const double bend=(-.0052+.0028*make())*length;
    const double lag=(.006+.0031*make()+.0011*jet())*length;
    int start=int((e.on+lag)*sr+.5);
    const double d=e.off-e.on;
    const double A=min(spec.attack*length*(1+.131*make()-.109*weight),d*.63);
    const double R=spec.release*length*(1+.11*make());
    const int stop=min(frames,start+int((d+R)*sr)+1);
    const double airy=(id==Gedackt ? .0034 : .0048)*(1+.24*make());
    const double rush=(piece==2?.012:.021)*(1+.18*make());
    Band lip(min(4870.,1310+3.1*f),1330), bore(min(7160.,f*(id==Gedackt?3:2)),min(420.,f*.16));
    const double inc=period*f/sr;
    Random attack{event};
    // Unisons on a shared chest speak together. Keep the start of the two
    // eight-foot ranks related even when their lip delays differ.
    double ph=(1+attack())*period+inc*lag*sr;
    if(spec.multiple!=1) ph=(1+jet())*period;
    double rattle=0, drift=0, mist=0;
    double wind=1, decay=std::exp(-1/(sr*(.010+.24*A)));
    for(int j=start; j<stop; ++j) {
        double t=(j-start)/sr;
        double leak=max(0.,(t-d)/R);
        double noise=jet();
        rattle+=.009*(noise-rattle);
        drift+=.0003*(jet()-drift);
        mist+=.00085*(noise-mist);
        double p=air[j/step]+(j%step)*(air[j/step+1]-air[j/step])/step;
        double breath=.997+.016*p+.17*rattle+1.19*drift;
        ph+=inc*(1+bend*wind+.00049*p+.00137*rattle+.0037*mist-.0071*leak*leak);
        double startUp=ramp(t/A), fade=1-ramp(leak), open=ramp(t/(.48*A));
        double front=open*wind;
        double y=foot.get(ph)*startUp*fade;
        y+=flue.get(ph)*ramp(t/(.78*A))*fade*fade*(1+.034*p+.69*rattle+1.47*mist);
        y+=chiff.get(ph)*front*(1+.21*weight);
        double airNoise=.59*lip.tick(noise)+.41*bore.tick(noise);
        y+=airNoise*(airy*open+rush*(front+.35*leak));
        signal[j]+=gain*breath*fade*y;
        wind*=decay;
    }
}

void action(float* out,int frames,double at,bool close,uint32_t seed) {
    Random r{seed};
    Band key(460+85*r(),201), wood(981+198*r(),418);
    int start=int(at*sr), end=min(frames,start+int(.054*sr));
    double decay=1;
    for(int i=start;i<end;++i) {
        double x=r();
        double y=.57*key.tick(x)+.43*wood.tick(x);
        out[i]+=(close?.0043:.0062)*y*decay*ramp((i-start)/76.)*ramp((end-i)/250.);
        decay*=.99745;
    }
}

// A little distant bell with a low hum. The octave carries the reference.
// Its decay depends on the metal, not on the keyboard gate.
void bell(float* out,int frames,const Note& e) {
    constexpr double ratio[]={1,2,2.394,3.007,4.011,5.124,6.03,8.054,9.691};
    constexpr double level[]={.28,.68,.114,.068,.23,.054,.059,.033,.025};
    constexpr double life[]={1.06,.84,.43,.33,.54,.27,.17,.14,.085};
    int start=int(e.on*sr), end=min(frames,start+int(7*sr));
    for(int k=0;k<9;++k) {
        double a=.754*level[k], phase=k*1.51;
        double inc=tau*ratio[k]*e.hz()/sr, decay=std::exp(-1/(sr*life[k]));
        for(int i=start;i<end;++i) {
            out[i]+=a*std::sin(phase)*ramp((i-start)/(.008*sr))*ramp((end-i)/(.1*sr));
            a*=decay; phase+=inc;
        }
    }
}
} // namespace

extern "C" void sound(const Note *notes,int count,int frames,int piece,float **stems) {
    auto air=pressure(notes,count,frames);
    for(int k=0;k<count;++k) {
        auto& e=notes[k];
        auto dest=stems[int(e.part)];
        uint32_t event=703793u*uint32_t(k+1)+0x846ca68bu;
        if(e.part==4) { bell(dest,frames,e); continue; }
        auto stops=registration(e,piece);
        for(int r=0;r<5;++r)
            if(stops[r]>0) pipe(dest,frames,e,air,r,stops[r],event,piece);
        action(dest,frames,e.on,false,event+793u);
        action(dest,frames,e.off,true,event+1709u);
    }
}
