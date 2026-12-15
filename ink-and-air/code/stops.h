// Register and transient synthesis. Frequencies are computed from the score's cent values.
// Wavetable pairs preserve the same phase as the spectrum of a note changes.
static float sineTable[16385];
struct Startup{Startup(){for(int k=0;k<=16384;k++)sineTable[k]=sin(k*2*pi/16384);}} startup;
inline float wave(double x){int j=int(x);int k=j&16383;return sineTable[k]+(sineTable[k+1]-sineTable[k])*(x-j);}
inline float smooth(float a){a=max(0.f,min(1.f,a));return a*a*(3-2*a);}
inline float wt(float* x,double ph){int i=int(ph);int k=i&1023;return x[k]+(x[k+1]-x[k])*(ph-i);}
void tone(Note& n){
 int kind=n.inst-128; // 0 stopped pipe, 1 principal, 2 regal, 3 gut, 4 pluck, 5 flute,
 // 6 viol, 7 horn, 8 harmonic, 9 bell, 10 cross-string, 11 glass, 12 positive, 13 reed
 double freq=440*pow(2.,(n.key-69+n.cents/100.)/12);
 float d=n.end-n.t,shade=n.shade,u=n.vel/70.f;
 float l=std::sqrt(1.f-n.pan),r=std::sqrt(1.f+n.pan);
 float amp=.0253*n.amp*u*sqrt(u)*pow(325./freq,.19);
 float A=.032f,R=.095f,V=0,M=0,N=.022f,B=.023f,F=.25f,L=0,D=0;
 uint32_t seed=378217u*(n.key+1)+7331u*(1+n.part)+14711u*(1+int(n.t*100));
 auto noise=[&]()->float{seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return int32_t(seed)*4.656612873e-10f;};
 float phase0=.3*noise()+.43*n.part;
 // Partial weights, transient strength, steady and transient noise, pitch movement
 float a[24]={1,.24,.096,.03,.014},a1[24]={.12,.34,.18,.14,.12,.06,.04,.02,.018};
 auto spec=[&](initializer_list<float> w){fill(a,a+24,0);copy(w.begin(),w.end(),a);};
 switch(kind){
  case 0:spec({1,.058,.325,.046,.075,.018,.044,.008,.017});A=.039;R=.119;N=.012;F=.18;break;
  case 1:spec({1,.63,.39,.203,.168,.102,.053,.034,.024,.012,.006,.004});A=.029;R=.131;N=.011;F=.22;break;
  case 2:spec({.84,.27,.65,.146,.44,.05,.187,.12,.068,.12,.044,.034,.019});A=.024;R=.093;V=.00048;M=.043;N=.022;F=.15;break;
  case 3:spec({1,.47,.376,.18,.085,.073,.091,.016,.036,.015,.026,.014});A=.003;R=.17;D=1.78*pow(freq/290.,.39);N=.004;B=.25;F=.92;L=.009;amp*=1.39;break;
  case 4:spec({1,.72,.34,.51,.26,.17,.05,.05,.12,.093,.059,.028,.031,.028,.022,.01});A=.0019;R=.099;D=4.88*pow(freq/310.,.31);B=.32;N=.002;F=.83;L=.004;amp*=1.12;break;
  case 5:spec({1,.202,.112,.043,.034,.012,.007,.003});A=.044;R=.104;V=.0015;M=.036;N=.061;B=.21;F=.23;L=-.008;break;
  case 6:case 10:spec({.77,.57,.49,.225,.318,.157,.16,.11,.104,.077,.068,.07,.051,.046,.038,.025,.016,.028,.013,.017});A=.061;R=.135;V=.00245;M=.088;N=.061;B=.20;F=.61;L=-.007;if(kind==10){A=.021;R=.081;B=.41;D=.84;V*=.6;}break;
  case 7:spec({1,.834,.43,.31,.192,.106,.071,.045,.03,.018,.012,.006});A=.042;R=.146;V=.00054;M=.041;N=.018;B=.157;F=.49;L=-.014;break;
  case 8:spec({1});A=.104;R=.72;F=.47;N=0;B=0;break;
  case 9:case 11: A=kind==9?.0028:.014;R=kind==9?1.4:.54;D=kind==9?.45:.55;amp*=1.3;break;
  case 12:spec({.76,.59,.128,.29,.078,.074,.026,.093,.026,.025,.009,.011});A=.016;R=.08;F=.38;N=.018;break;
  case 13:spec({.99,.68,.71,.34,.194,.178,.243,.114,.064,.021,.028,.021,.018,.014,.01});A=.023;R=.084;F=.38;N=.036;V=.00138;M=.06;B=.18;L=-.004;break;
 }
 A=min(A*float(1.03-.19*shade+.093*noise()),d*.25f);
 R=min(R,.08f+.95f*d);
 if(kind==9||kind==11)R=kind==9?1.82f:.71f;
 if(kind==8){amp=.029*n.amp;A=.085;}
 float col=limit(1+.31*shade+.34*(u-1),.47,1.54);
 float T[1025]={},H[1025]={};
 for(int k=0;k<22;k++){
  float h=(k+1)*freq;
  if(h>=16200)break;
  float form=1;
  if(kind==6||kind==10)form=.76+.63*exp(-pow((h-515)/154.,2))+.53*exp(-pow((h-2020)/640.,2));
  float g=form*exp(-pow(h/(4300*col),2))*pow(col,.22*sqrt(k));
  float w=a[k]*g,ex=(a1[k]*F+(k? .29f:0.f)*a[k])*g;
  if(!w&&!ex)continue;
  float offset=16384*(.64+.07*noise()+.035*k*k+.031*n.part);
  if(kind==8)offset=0;
  for(int j=0;j<1024;j++){float y=wave(j*16*(1+k)+offset+163840);T[j]+=w*y;H[j]+=ex*y;}
 }
 T[1024]=T[0];H[1024]=H[0];
 double inc=freq*1024/SR, ph=1024*(1+.2*noise()),ph2=1191;
 double vRate=16384./SR*(5.31+.45*noise()), vibr=16384*(1+noise()),dim=.032*sin(n.part);
 float fast=1,slow=1,slowHorn=1,loss=1,slip=1,n1=0,n2=0,bite=1;
 float aa=exp(-1./(SR*(kind==8?.9:D?.108:.17))),bb=exp(-1./(SR*.034)),cc=exp(-D/SR),ee=exp(-1./(SR*.013)),dd=exp(-1./(SR*.038));
 float bell[]={1,2.003f,3.008f,4.17f,5.43f,6.79f,.501f,2.39f},bw[]={1,.51,.285,.126,.085,.052,.254,.125},bx[8]={},bd[8]={};
 if(kind==9||kind==11)for(int h=0;h<8;h++){
   if(kind==11){bell[h]=h+1.0008f*h*h/2.7f;bw[h]*=h>0?.53f:1.f;}
   if(bell[h]*freq>15000)bw[h]=0;
   bx[h]=bw[h];bd[h]=exp(-(.4f+.44f*h)/SR);
 }
 int j0=max(0,int(n.t*SR)),j1=min(int(buf.size()),j0+int((d+R)*SR));
 double det=(1+.0016+.0026*noise());
 for(int j=j0;j<j1;j++){
   float t=(j-j0)*(1.f/SR),tail=smooth((d+R-t)/R);
   float env=smooth(t/A)*tail, y=0;
   if(kind==9||kind==11){
     for(int k=0;k<8;k++){y+=bx[k]*wave((j-j0)*inc*16*bell[k]+k*159.);bx[k]*=bd[k];}
   }else{
     float wv=wave(vibr);vibr+=vRate;
     float mod=V*wv*smooth((t-.075f)*3.25f);
     float pres=1+M*(.5*wv+.71*wave(16777+t*19331+n.part*611))+.052f*(1-slow);
     ph+=inc*(1+mod+L*slip);
     y=wt(T,ph)+wt(H,ph)*fast;
     if(kind==6||kind==10||kind==3||kind==4){
       ph2+=inc*(det+.86*mod+L*slip);
       float mix=kind==6||kind==10?.19:.077;
       y=(1-mix)*y+mix*wt(T,ph2);
     }
     float nv=noise();n1+=.54f*(nv-n1);n2+=.086f*(nv-n2);
     y=pres*y*(1.f+(D?.37f:.1f)*fast)+(n1-n2)*(N+B*bite);
     if(kind==8)y*=1+.34f*fast;
     if(kind==6||kind==5||kind==7||kind==13) y*=.928f+.145f*smooth(t/.41f)-.13f*smooth((t-.66f*d)/(.34f*d));
     y*=loss;
     fast*=aa;slow*=bb;slowHorn*=.9999927f;loss*=cc;bite*=dd;slip*=ee;
   }
   if(kind==8 && n.part<22 && n.shade>1){
       // The relay. Harmonics gradually merge, recede behind the call and melt away.
       float global=float(j)/SR;
       float fall=smooth((global-221)/12);
       env*=(1+.125f*smooth((global-209)/9))*(1-fall*(.49f+.017f*(21-n.part)));
       env*=1-.97f*smooth((global-235.f)/13.1f);
       env*=1+.041f*wave(2200*global+n.part*1191);
     }
     if(kind==7 && n.shade>1 && d>4)env*=.19f+.81f*slowHorn;
   buf[j][0]+=amp*env*y*l;buf[j][1]+=amp*env*y*r;
 }
}
