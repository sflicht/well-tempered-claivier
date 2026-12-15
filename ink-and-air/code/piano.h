// Ink • hybrid piano
// Measure the strike and ringing modes of the installed GM piano at startup.
// The recording supplies the felt and first reflection. Two slightly split
// modes per partial then give a singing, decaying note with no sample loop.
#pragma once
extern "C" int fluid_synth_all_sounds_off(void*,int);
namespace ink {
constexpr int strikeFrames=12288;
double sqr(double x){return x*x;}
struct Random{
    uint32_t state;
    float operator()(){
        state ^= state<<13; state ^= state>>17; state ^= state<<5;
        return int32_t(state)*4.656612873e-10f;
    }
};
struct Mode {
    double freq,phase,amplitude,split,lifetime,side,colour;
};
struct Key {
    vector<float> strike;
    vector<Mode> modes;
    double pitch;
    void measure(void *synth,int key){
        // A single strike at a fixed velocity, followed by complete silence
        // before the next one. Each query fills a whole number of synth blocks.
        strike.resize(strikeFrames);
        vector<float> other(strikeFrames);
        fluid_synth_noteon(synth,0,key,102);
        fluid_synth_write_float(synth,strikeFrames,strike.data(),0,1,other.data(),0,1);
        fluid_synth_all_sounds_off(synth,0);
        pitch=440.*exp2((key-69.)/12.);
        double ss=0;
        for(int i=0;i<strikeFrames;i++){
            strike[i]=.5f*(strike[i]+other[i]);
            if(i<.089*SR)ss+=sqr(strike[i]);
        }
        double gain=sqrt(.089*SR/max(ss,1e-12));
        for(float& x:strike)x*=gain;
        // Narrow Fourier probes at stiff-string frequencies. For low strings
        // the analysis window must span at least three fundamental periods.
        double B=.000072+.000181*exp2((key-60.)/7.9)+.000041*exp2((34.-key)/7.);
        int mid=SR*(.06+.043*limit((52.-key)/24)-.035*limit((key-76.)/24));
        Random wood{uint32_t(59311*key+157)};
        for(int h=1;h<=36;h++){
            double frequency=pitch*h*sqrt((1+B*h*h)/(1+B));
            if(frequency>10900)break;
            double step=2*pi*frequency/SR;
            double re=0,im=0;
            const double C=cos(step),S=sin(step);
            double c=C,s=S;
            for(int i=0;i<mid;i++){
                double w=(1+cos(pi*i/mid))*.5;
                if(!i){
                    re=strike[mid];
                }else{
                    re+=w*c*(strike[mid+i]+strike[mid-i]);
                    im+=w*s*(strike[mid+i]-strike[mid-i]);
                    double u=c*C-s*S;
                    s=s*C+c*S;c=u;
                }
            }
            double phase=atan2(-im,re)-mid*step;
            double energy=2*hypot(re,im)/mid;
            // Blend measured harmonic amplitudes with a broad envelope.
            // The strike approaches the bridge in the upper register.
            double strikePoint=.124-.039*limit((key-65)/29.);
            double comb=.1+.9*abs(sin(pi*h*strikePoint));
            double envelope=comb*pow(h,-.88)*2.44;
            envelope*=1/sqrt(1+sqr(frequency/1540.));
            envelope*=min(1.,frequency/91.);
            envelope*=1+.14*wood();
            double shape=(.64*energy+.36*envelope)*exp(-sqr(frequency/8300.));
            // Give adjacent strings a slightly different spectrum.
            shape*=1+.13*wood();
            if(shape<.001)continue;
            double damp=.60+.41*pow(pitch/240.,.75)+.29*pow(frequency/530.,1.39)+.071*(h-1);
            damp*=1+.21*wood();
            double split=(.16+.12*wood())*pow(frequency/200.,.75);
            if(key<34)split*=.19;
            modes.push_back({frequency,phase,shape,split,damp,wood(),wood()});
        }
    }
};

// Sum decaying partials in blocks. The complex recurrence updates at block
// boundaries. The work inside each block is a vectorisable linear combination.
void ring(float *l,float *r,int frames,double f,double phase,double amp,
          double pan,double decay){
    constexpr int Q=16;
    double a=2*pi*f/SR,b=-decay/SR;
    alignas(64) float c[Q],s[Q];
    for(int i=0;i<Q;i++){
        c[i]=cos(i*a)*exp(i*b);s[i]=sin(i*a)*exp(i*b);
    }
    double X=amp*cos(phase),Y=amp*sin(phase);
    double C=exp(b*Q)*cos(a*Q),S=exp(b*Q)*sin(a*Q);
    float L=sqrt(1-pan),R=sqrt(1+pan);
    int end=min(frames,int((9.8+log(max(amp,.0001)))*SR/decay));
    for(int k=0;k<end;k+=Q){
        float x=X,y=Y;
        for(int j=0;j<Q;j++){
            float t=x*c[j]-y*s[j];l[k+j]+=t*L;r[k+j]+=t*R;
        }
        double u=X*C-Y*S;Y=Y*C+X*S;X=u;
    }
}

// A struck string can set other open strings in motion. Search the
// already-held keys for close partials in *performed* tuning. The response
// takes time to build and ends when the receiving key is released.
void couple(const Key& key,const Note& n,const Key& other,const Note& held,double energy){
    double u=exp2(n.cents/1200.),v=exp2(held.cents/1200.);
    double frequency=0,strength=0,phase=0;
    for(const auto &a:key.modes){
        double fa=u*a.freq;
        if(fa>2200 || fa>7.5*u*key.pitch)break;
        for(const auto &b:other.modes){
            double fb=v*b.freq;
            if(fb>fa*1.03)break;
            double error=(fb-fa)/(.48+.004*fb);
            if(abs(error)>3)continue;
            double g=sqrt(a.amplitude*b.amplitude)/(1+error*error);
            if(g>strength){
                strength=g;
                frequency=fb;
                phase=a.phase+atan(error);
            }
        }
    }
    if(strength<.081)return;
    int first=int(n.t*SR);
    double len=held.end-n.t;
    int count=min(int(buf.size())-first,int(SR*min(3.5,len+.18)));
    if(count<1)return;
    double gain=energy*strength*min(1.,(n.end-n.t)*4.);
    double phaseStep=2*pi*frequency/SR;
    double C=cos(phaseStep),S=sin(phaseStep);
    double x=cos(phase),y=sin(phase);
    float L=sqrt(1.-held.pan),R=sqrt(1.+held.pan);
    float dec=exp(-(1.76+.0014*frequency)/SR),rise=exp(-18./SR);
    float slow=1,fast=1;
    for(int j=0;j<count;j++){
        if(j>len*SR)slow*=.99919f;
        float sample=gain*x*(1-fast)*slow;
        buf[first+j][0]+=L*sample;
        buf[first+j][1]+=R*sample;
        double xx=x*C-y*S;
        y=x*S+y*C;
        x=xx;
        slow*=dec;fast*=rise;
    }
}

void play(Key& key,const Note& n,int number,double resonance){
    Random rand{2939u*n.key+943163u*(number+1)+521u*n.part};
    double v=n.vel/72.;
    double ratio=exp2(n.cents/1200.);
    int start=max(0,int(n.t*SR)),d=max(1,int((n.end-n.t)*SR));
    double bass=limit((55.-n.key)/31.);
    double treble=limit((n.key-75.)/22.);
    // The highest strings have little damping. Lower strings return to
    // silence at distinct rates, with a little lift on related harmonies.
    double release=(.034+.019*bass+.022*treble+.016*resonance)*(1+.073*rand());
    if(n.key>=88)release=.28;
    int count=min(int(buf.size())-start,min(int(SR*16),d+int(release*SR*8)));
    if(count<1)return;
    vector<float> l(count+16),r(count+16);
    double gain=.0159*n.amp*pow(v,1.90)*(.88-.18*bass+.16*limit((n.key-53.)/18.)+.048*treble);
    double brightness=limit((n.vel-68.)/39.+.070*rand(),-1.36,1.2);
    double norm=0;
    vector<double> amp;
    for(auto &m:key.modes){
        double order=m.freq/key.pitch;
        double weight=m.amplitude*exp(brightness*(.23*log(order)+.39*limit((m.freq-key.pitch)/2600.)));
        amp.push_back(weight);
        norm+=weight*weight;
    }
    double scale=sqrt(2/max(1e-12,norm));
    int i=0;
    double pan=limit(.93*n.pan+.025*rand(),-.64,.64);
    double advance=(.5+.4*rand())*SR*.00035;
    for(auto &m:key.modes){
        double f=m.freq*ratio;
        double a=amp[i++]*scale;
        double phase=m.phase+2*pi*m.freq*advance/SR+.055*m.colour+.018*rand();
        // Fast, strongly radiating component vs. more weakly coupled
        // aftersound. The split is measured in Hz.
        double early=.72+.092*m.colour+.058*brightness;
        double spread=m.split*(1+.076*rand());
        double decay=m.lifetime;
        double centering=2*pi*spread*.071;
        double p=pan+.17*m.side;
        ring(l.data(),r.data(),count,f-spread*.33,phase+centering*.33,
             a*early,p,decay*1.82);
        ring(l.data(),r.data(),count,f+spread*.67,phase-centering*.67,
             a*(1-early),pan-.28*m.side,decay*.64);
    }
    // A soft blow has a longer felt contact. Filter the recorded strike
    // in parallel with the velocity-dependent modal spectrum.
    float low=0,body=0,tail=1,damper=exp(-1./(release*SR));
    float k=1-exp(-2*pi*(920*exp2(.84*brightness)+.56*key.pitch)/SR);
    float L=sqrt(1-pan),R=sqrt(1+pan);
    double join=(.136+.061*bass-.026*treble)*SR;
    // Short, band-limited impact on the keybed. Low felt and a shorter
    // high-frequency component excite the body before the note blooms.
    float force=0,wood=0,thud=0;
    float knock=.69*(1+.12*rand())*exp(.24*brightness);
    float tap=.084*(1+.22*rand())*exp(1.03*brightness);
    float knockLoss=exp(-1./(SR*(.021+.005*bass)));
    float tapLoss=exp(-1./(SR*(.009+.003*bass)));
    float brightnessCut=.298+.102*brightness;
    int impact=SR*(.0014+.0026*bass+.001*rand());
    for(int j=0;j<count;j++){
        float x=0,w=1;
        if(j<join){
            double z=ratio*j+advance;
            int a=int(z);
            if(a<strikeFrames-1){
                x=key.strike[a]+(z-a)*(key.strike[a+1]-key.strike[a]);
                low+=k*(x-low);
                body+=k*(low-body);
                float blend=.15-.36*brightness;
                x+=blend*(body-x);
            }
            float t=j/join;
            w=t*t*(3-2*t);
            // Bring up the high partials behind the attack.
            x*=1-w;
        }
        if(j>=impact && j<impact+SR*.11){
            float push=rand();
            force+=brightnessCut*(push-force);
            wood+=.093f*(force-wood);
            thud+=.031f*(wood-thud);
            float rise=min(1.f,(j-impact)/59.f);
            x+=rise*(tap*(force-wood)+knock*(thud-.25f*wood));
            knock*=knockLoss;
            tap*=tapLoss;
        }
        if(j>=d)tail*=damper;
        float g=gain*tail;
        buf[start+j][0]+=g*(x*L+l[j]*w);
        buf[start+j][1]+=g*(x*R+r[j]*w);
    }
}

// Lid reflection. A cascade of lossless scattering sections creates a
// diffuse side signal. The sum stays unchanged on a small mono speaker.
void lid(){
    int length[6]={47,73,103,157,263,311};
    int index[6]={};
    float line[6][311]={};
    float high=0,low=0;
    for(auto& frame:buf){
        float mono=(frame[0]+frame[1])*.5f;
        low+=.023f*(mono-low);
        high+=.41f*(mono-high);
        float u=high-low;
        for(int k=0;k<6;k++){
            float z=line[k][index[k]];
            float a=(k%2?.54f:-.48f);
            float v=u-a*z;
            line[k][index[k]]=v;
            u=z+a*v;
            if(++index[k]==length[k])index[k]=0;
        }
        frame[0]+=.160f*u;
        frame[1]-=.160f*u;
    }
}
} // namespace ink

void keys(vector<Note>& notes){
    if(none_of(notes.begin(),notes.end(),[](auto& n){return n.inst<128;}))return;
    void *settings=new_fluid_settings();
    fluid_settings_setnum(settings,"synth.sample-rate",SR);
    fluid_settings_setnum(settings,"synth.gain",.62);
    fluid_settings_setint(settings,"synth.reverb.active",0);
    fluid_settings_setint(settings,"synth.chorus.active",0);
    void *synth=new_fluid_synth(settings);
    const char* font=getenv("CLAVIER_SF2");
    int bank=fluid_synth_sfload(synth,font?font:"/usr/share/sounds/sf2/TimGM6mb.sf2",0);
    if(bank<0)exit(2);
    fluid_synth_set_interp_method(synth,-1,7);
    fluid_synth_program_select(synth,0,bank,0,0);
    array<ink::Key,128> keys;
    array<const Note*,128> down{};
    int i=0;
    for(auto &n:notes){
        if(n.inst>=128)continue;
        if(n.key<0 || n.key>127 || n.end<n.t || n.t<0 || abs(n.pan)>1){
            cerr<<"Invalid piano event at "<<n.t<<" s\n";
            exit(2);
        }
        if(keys[n.key].strike.empty())keys[n.key].measure(synth,n.key);
        double resonance=0;
        // A note already ringing when a new hammer arrives can answer it.
        double drive=.00108*n.amp*pow(n.vel/72.,1.8);
        for(int k=max(0,n.key-32);k<=min(127,n.key+32);k++){
            auto p=down[k];
            if(!p || k==n.key || p->end<n.t+.12 || p->t>=n.t-.01)continue;
            int d=abs(k-n.key);
            if((d==7||d==12||d==19||d==24) && p->end>n.end)resonance+=.32;
            ink::couple(keys[n.key],n,keys[k],*p,drive);
        }
        down[n.key]=&n;
        ink::play(keys[n.key],n,i++,limit(resonance));
    }
    ink::lid();
    delete_fluid_synth(synth);
    delete_fluid_settings(settings);
}
