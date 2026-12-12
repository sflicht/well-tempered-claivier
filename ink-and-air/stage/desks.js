function chooser(items,value,fn,label){
 let sel=element('select');sel.setAttribute('aria-label',label);for(let [v,s] of items)sel.add(new Option(s,v));sel.value=value;sel.onchange=()=>fn(sel.value);return sel
}
function field(label,control){let a=element('label',label);a.append(control);return a}
function range(value,min,max,fn,label){
 let a=element('input');a.type='range';a.min=min;a.max=max;a.step=.01;a.value=value;a.setAttribute('aria-label',label);a.oninput=()=>fn(+a.value);return a
}
const colours=[[-1,'As scored'],...Instrument.names.map((x,j)=>[j,x])];
// The five windows and the individual S / M switches share one set of seats.
const choirs=[['Sun','#f3c078'],['Birds','#ee9b94'],['Rain','#7ecdfa'],['Vines','#9bd7ac'],['Stars','#c7a7ff']];
function setSeatFlag(seat,cmd,on){
 seat[cmd]=on;
 if(on)seat[cmd==='solo'?'mute':'solo']=false
}
function choirControls(p){
 $('choirs')?.remove();
 if(p.ed!=='air'||p.no!==31)return;
 const strip=element('section'),title=element('div','','flex heading'),seats=p.voices.map((_,i)=>band.seat(p,i));
 strip.id='choirs';strip.setAttribute('aria-label','Solo choirs');
 function apply(group,on,id){
   live();
   for(let seat of group)setSeatFlag(seat,'solo',on);
   focus=-1;band.update();drawMixer();dismiss();refresh();
   $(id).focus({preventScroll:true})
 }
 const clear=button('Clear solos',()=>apply(seats,false,'choir0'),'link');
 clear.disabled=!seats.some(s=>s.solo);
 title.append(element('span','Solo choirs','small'),clear);strip.append(title);
 choirs.forEach(([name,colour],j)=>{
   const first=5*j,group=seats.slice(first,first+5),all=group.every(s=>s.solo),id='choir'+j;
   const b=button('',()=>apply(group,!all,id)),lights=element('span');
   b.id=id;b.style.setProperty('--glass',colour);
   b.setAttribute('aria-pressed',all?'true':group.some(s=>s.solo)?'mixed':'false');
   b.setAttribute('aria-label','Solo '+name+' choir');
   b.title=(all?'Remove ':'Add ')+name+' · voices '+(first+1)+'–'+(first+5);
   lights.setAttribute('aria-hidden','true');
   for(let seat of group)lights.append(element('i','',seat.solo?'on':''));
   b.append(lights,name);strip.append(b)
 });
 $('desk').parentElement.before(strip)
}
function drawMixer(){
 const p=part;$('desk').replaceChildren();$('voices').replaceChildren();
 choirControls(p);
 $('ensembleLabel').textContent=p.voices.length+(p.voices.length>1?' voices':' voice');
 $('desk').append(
 field('All instruments',chooser(colours,band.colour,x=>live().change({colour:+x}),'All instruments')),
 field('Temperament',chooser([['written','As scored'],['equal','Equal'],['well','Bach–Lehman'],['mean','Meantone']],band.tuning,x=>live().change({tuning:x}),'Temperament')),
 field('Room',chooser([['score','As scored'],['studio','Studio'],['chapel','Chapel'],['hall','Cathedral']],band.roomMode,x=>live().change({roomMode:x}),'Room')),
 field('Reverberation',range(band.space,0,2,v=>{live();band.space=v;band.update()},'Reverberation'))
 );
 p.voices.forEach((name,i)=>{
   let seat=band.seat(p,i),block=element('div','','voice'),row=element('div','','row'),opened=focus===i;
   block.id='desk'+i;
   if(p.no===31)block.style.setProperty('--glass',choirs[Math.floor(i/5)][1]);
   let head=button('',()=>{dismiss();focus=opened?-1:i;drawMixer();refresh()});
   head.append(element('b'),element('span',String(i+1).padStart(2,'0')+'  '+name));head.title=name+' · Instrument and position';head.setAttribute('aria-pressed',opened);
   row.append(head);
   for(let cmd of ['solo','mute']){
      let label=cmd==='solo'?'Solo':'Mute';
      let b=button(label[0],()=>{
        live();setSeatFlag(seat,cmd,!seat[cmd]);
        if(seat.solo)focus=i;
        band.update();drawMixer();dismiss();refresh()
      },cmd);
      b.setAttribute('aria-pressed',seat[cmd]);b.title=label+' '+name;b.setAttribute('aria-label',b.title);row.append(b)
   }
   block.append(row);$('voices').append(block);
   if(!opened)return;
   let extra=element('div','','editing'),tools=element('div','','flex');
   let stops=colours.map(v=>v.slice()),patches=[...new Set(p.e.filter(e=>e[4]===i).map(e=>Instrument.names[e[9]]))];
   stops[0][1]=patches.join(' / ')||'As scored';
   tools.append(chooser(stops,seat.patch,x=>{live();seat.patch=+x;band.change({})},name+' instrument'),button('Next note',()=>nextNote(i)));
   extra.append(tools,field('Level',range(seat.gain,0,1.8,v=>{live();seat.gain=v;band.update()},name+' level')),field('Left   ·   Right',range(seat.pan,-1,1,v=>{live();seat.pan=v;band.update()},name+' pan')));
   block.append(extra)
 });
 meters()
}
function meters(){
 const notes=part.e,now=local(),dots=$('voices').querySelectorAll('b');
 const lights=$('choirs')?.querySelectorAll('i');
 let power=new Float32Array(part.voices.length);
 for(let n of notes){
   if(n[0]>now)break;if(n[1]<now)continue;
   power[n[4]]=Math.max(power[n[4]],Math.min(1,n[3]/76)*(.67+.33*Math.exp(-6*(now-n[0]))))
 }
 dots.forEach((el,i)=>{
   let energy=power[i]*(studio?1:band.factor(part,i));
   el.style.opacity=.22+.78*energy;el.style.boxShadow=energy>.05?'0 0 '+Math.ceil(10*energy)+'px var(--glass,var(--teal))':'none';
   if(lights)lights[i].style.setProperty('--level',energy)
 })
}
function nextNote(i){
 const e=part.e.find(n=>n[4]===i&&n[0]>local()+.18)||part.e.find(n=>n[4]===i);
 if(e)jump(Math.max(0,e[0]-.27)+offset())
}
function resetBand(restart=true){
 endTrial();band.clear();
 let settings={space:1,tuning:'written',roomMode:'score',colour:-1};
 if(restart)band.change(settings);else Object.assign(band,settings);
 focus=-1;if(tab==='mixer')drawMixer()
}
function endTrial(){
 if(!custom)return;
 band.mix.set(custom.part,custom.saved);band.tuning=custom.tuning;custom=null;labAlt=false;band.update()
}
function trial(alt){
 let q=queue[idx];if(mode!=='lab')return;
 halt();endTrial();studio=false;$('sound').value='live';let start=cut()[0];
 band.load(track,start);pending=null;loading=false;
 if(alt){
   band.seat(part,0);
   custom={part,saved:band.mix.get(part),tuning:band.tuning};
   band.mix.set(part,custom.saved.map((s,i)=>({...s,solo:!!q[7]?.includes(i),mute:!!q[8]?.includes(i)})));
   if(q[9])band.tuning=q[9];labAlt=true
 }
 loop=null;loopUI();describe();run()
}
// A query is an ordered vector of signed semitone differences. Using one
// player's true onset order prevents false matches across simultaneous lines.
const pianoKeys=[],melodies=[
 ['Fugue I',[67,72,74,76,72,79]],['B–A–C–H',[70,69,72,71]],['Posthorn',[58,58,65,65,65,62,58]],['First five notes',[60,62,64,65,67]]
];
let query=[],found=[];
function pitch(k){return ['C','C♯','D','E♭','E','F','F♯','G','A♭','A','B♭','B'][k%12]+(Math.floor(k/12)-1)}
function keyboard(){
 let white=0;
 for(let i=60;i<=84;i++){
   const black=[1,3,6,8,10].includes(i%12);
   let b=button('',()=>{if(query.length===12)query=[];query.push(i);band.preview(i);$('preset').value='';search();b.classList.add('lit');setTimeout(()=>b.classList.remove('lit'),180)},black?'accidental':'');
   b.setAttribute('aria-label',pitch(i));b.title=pitch(i);
   if(i%12===0)b.append(element('span',pitch(i)));
   b.style.left=(white-(black?.32:0))*100/15+'%';b.style.width=(black?.64:1)*100/15+'%';
   if(!black)white++;$('keys').append(b)
 }
 $('preset').add(new Option('Examples…',''));melodies.forEach(([label],i)=>$('preset').add(new Option(label,i)));
 $('preset').onchange=()=>{if($('preset').value!==''){query=melodies[+$('preset').value][1].slice();search()}};
 $('backspace').onclick=()=>{query.pop();$('preset').value='';search()};$('clear').onclick=()=>{query=[];$('preset').value='';search()};
 $('inverse').onchange=$('reverse').onchange=search
}
function search(){
 $('query').textContent=query.length?query.map(pitch).join('  '):'Try the opening of Fugue I.';
 $('results').replaceChildren();found=[];
 if(query.length<3){$('matches').textContent='';return}
 let vectors=[];
 for(let back of [false,true])for(let inv of [false,true]){
   if(back&&!$('reverse').checked||inv&&!$('inverse').checked)continue;
   let a=back?query.slice().reverse():query;
   let steps=a.map(x=>(x-a[0])*(inv?-1:1));
   if(!vectors.some(x=>x.steps.every((v,i)=>v===steps[i])))vectors.push({steps,kind:(back?'Backwards ':'')+(inv?'Inverted':back?'':'Direct')})
 }
 for(let tr of library[ed])for(let [j,m] of tr.m.entries()){
   let lines=Array.from({length:m.voices.length},()=>[]);for(let e of m.e)lines[e[4]].push(e);
   for(let [voice,line] of lines.entries())for(let k=0;k<=line.length-query.length;k++){
     for(let {steps,kind} of vectors)if(steps.every((v,i)=>v===line[k+i][2]-line[k][2])){
       found.push({tr,m,j,voice,e:line[k],end:line[k+steps.length-1][1],kind});break
     }
   }
 }
 found.sort((a,b)=>a.tr.no-b.tr.no||a.j-b.j||a.e[0]-b.e[0]);
 $('matches').textContent=found.length+' match'+(found.length===1?'':'es')+'  /  '+ed;
 if(!found.length)$('results').append(element('p','Try fewer notes or a different transformation.','intro'));
 let limit=0;
 function more(){
   const stop=Math.min(limit+75,found.length);
   for(;limit<stop;limit++){
     const {tr,m,j,voice,e,end,kind}=found[limit];
     let b=button('',()=>{
       endTrial();programme('cycle');list();view='Roll';active(views,view);
       let z=(j?tr.cut:0),start=z+Math.max(0,e[0]-.58);load(tr.no-1,false,start);
       focus=voice;loop=[start,Math.min(tr.seconds,z+end+.79)];loopUI();run();
       $('results').querySelectorAll('button').forEach(x=>x.classList.toggle('active',x===b))
     });
     let label=element('div',tr.roman+(tr.no>24?'':m.pre?' P':' F')+'   ·   '+m.voices[voice].split(' (')[0]);
     label.append(element('div',kind+'  ·  '+pitch(e[2])+'  ·  bar '+(1+Math.floor(e[5]/m.bar)),'tag'));
     b.append(label,element('span',clock(e[0]),'stamp'));$('results').append(b)
   }
   if(limit<found.length){let next=button('Show more',()=>{next.remove();more()});$('results').append(next)}
 }
 more()
}
