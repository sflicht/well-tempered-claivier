// Clarino, instrument 142. Include after stops.h in the stereo renderer.
// Two phase-locked regimes of a lip reed. The bell comes into focus as
// pressure rises. Tongue, air, pitch and brass each have their own attack.
#pragma once
inline void trumpet(Note& n){
    const double f=440*pow(2.,(n.key-69+n.cents*.01)/12.);
    const double d=n.end-n.t;
    const float u=n.vel/73.f, sh=n.shade;
    const float push=limit(.53+.26*sh+.35*(u-1),.075,.98);
    const float level=.021*n.amp*pow(u,1.36)*pow(500/f,-.095);
    const float left=level*sqrt(1.-n.pan),right=level*sqrt(1.+n.pan);
    uint32_t state=7719391u*uint32_t(1+n.key)+1103515245u*(1+uint32_t(n.t*1000));
    auto rnd=[&](){
        state^=state<<13;state^=state>>17;state^=state<<5;
        return int32_t(state)*4.656612873e-10f;
    };
    float soft[1025]={},brass[1025]={};
    for(int h=1;h<=34 && h*f<15300;h++){
        double hz=f*h;
        // Air impedance rolls off at both ends, with a broad bell formant.
        double bell=.38+1.11*exp(-pow((hz-2280)/885,2))+.146*exp(-pow((hz-1260)/520,2));
        double warm=bell*exp(-.31*(h-1)-pow(hz/3900,2))*(h==1?1.49:1.);
        double full=bell*exp(-.106*(h-1)-pow(hz/6200,2))*(h==1?.82:1.28);
        double phase=16384*(2+.04*rnd()+.13*h+.055*atan((hz-1140)/760));
        for(int j=0;j<1024;j++){
            float v=wave(j*16*h+phase);
            soft[j]+=warm*v;brass[j]+=(full-warm)*v;
        }
    }
    soft[1024]=soft[0];brass[1024]=brass[0];
    float attack=(.030-.017*push)*(1+.18*rnd());
    float tail=min(.095,.031+.043*d+(.012-.010*push));
    float dip=.012+.017*(1-push)+.003*rnd();
    float vibrato=(.0021+.0006*rnd()),rate=(4.6+.55*rnd())*16384/SR;
    float fade=1,slow=1,lost=1,wind=0,air=0,puff=0,vib=16384*(1+rnd());
    const float a=exp(-1./(SR*.012)),b=exp(-1./(SR*.125)),c=exp(-1./(SR*.035));
    double ph=1024*(1+.3*rnd()),inc=f*1024/SR;
    int start=max(0,int(n.t*SR)),end=min(int(buf.size()),start+int(SR*(d+tail)));
    for(int j=start;j<end;j++){
        float t=(j-start)/float(SR),open=smooth(t/attack),close=smooth((d+tail-t)/tail);
        float vibr=wave(vib);vib+=rate;
        float noise=rnd();wind+=.005f*(noise-wind);air+=.48f*(noise-air);puff+=.113f*(air-puff);
        float flutter=smooth((t-.08)*6)*vibr;
        float drift=-dip*fade+.0021f*lost+vibrato*flutter+.0029f*wind;
        ph+=inc*(1+drift-.004*(1-close));
        float pressure=push*smooth(t/(attack*1.4))*close*(.80+.45*lost+.21*slow+.12*flutter+.49*wind);
        float tongue=(.038f+.21f*fade)*(air-puff);
        float body=wt(soft,ph)+pressure*wt(brass,ph);
        float note=(open*body*(.82f+.19f*slow+.11f*lost+.053f*flutter+.36f*wind)
            +tongue*smooth(t/.003f))*close;
        buf[j][0]+=note*left;buf[j][1]+=note*right;
        fade*=a;slow*=b;lost*=c;
    }
}
