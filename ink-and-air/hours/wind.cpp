// New registrations of the five ranks, wind and mechanism in Vespers.
// One chest feeds up to twenty-five independent lines in five positions.
#include "../vespers/organ.cpp"
extern "C" void play_ranks(const Note *notes, const double *desk,
    int count,int frames,float **beds){
    std::vector<Note> copy(notes, notes+count);
    // Part four used to denote the untuned bell. All parts draw wind here.
    for(auto& n:copy) n.part=0;
    auto wind=pressure(copy.data(),count,frames);
    for(int k=0;k<count;++k){
        auto& e=notes[k];
        auto a=desk+6*k;
        auto out=beds[int(a[0])];
        uint32_t seed=703793u*uint32_t(k+1)+0x846ca68bu;
        for(int r=0;r<5;++r)
            if(a[r+1]>0)pipe(out,frames,e,wind,r,a[r+1],seed,1);
        action(out,frames,e.on,false,seed+793u);
        action(out,frames,e.off,true,seed+1709u);
    }
}
