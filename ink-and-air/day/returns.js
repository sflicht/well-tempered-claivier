'use strict';
// A sequence is a set of places in the complete performances. Each link is
// deliberately open at the far end. The listener chooses when to move on.
window.Recital=(()=>{
  const el=id=>document.getElementById(id);
  const works=window.Tracks;
  const volumes=['The first call','At the meridian','The last watch'];
  const birds=['morning.svg','noon.svg','watch.svg'];
  const tabs=[...el('books').children];
  const groups=volumes.map((name,n)=>{
    const group=document.createElement('optgroup');
    group.label=name;
    el('menu').append(group);
    const tab=tabs[n];
    tab.title=name;
    tab.onclick=()=>{
      if(tab.getAttribute('aria-pressed')!=='true')select(n*16,!el('piano').paused);
    };
    return group;
  });
  const seconds=Math.round(works.reduce((s,m)=>s+m.seconds,0));
  el('length').textContent=Math.floor(seconds/60)+'′'+String(seconds%60).padStart(2,'0')+'″';
  const themes=[
    ['The first eight notes',[
      ['01p',1,'The right hand alone'],
      ['01p',22,'Two octaves lower'],
      ['01f',32,'A whole bar remembered'],
      ['08f',1,'The third falls a semitone'],
      ['08f',34,'Four bars in the treble'],
      ['15p',1,'A flight of sixteenths']
    ]],
    ['A question in falling thirds',[
      ['04p',1,'After an eighth rest'],
      ['04f',37,'Above the alto’s last entry'],
      ['05p',19,'An answer in D major']
    ]],
    ['Six steps',[
      ['12p',1,'A bar for each step'],
      ['12f',21,'A beat for each'],
      ['16p',1,'Down from G to D'],
      ['16p',9,'Back up in the middle voice'],
      ['16f',37,'Beneath a dance'],
      ['24p',1,'Down from B to F sharp'],
      ['24f',30,'After the silence']
    ]],
    ['A dance at the latch',[
      ['19p',1,'The upward fourth'],
      ['19f',1,'The dance in three'],
      ['19f',49,'The same invitation again'],
      ['20p',23,'A change of one note'],
      ['20f',1,'In the minor']
    ]]
  ];
  function locate([code,bar]){
    const j=works.findIndex(m=>m.code===code);
    if(j<0||bar<1||bar>works[j].end/works[j].meter)throw new Error(code+' '+bar);
    return [j,works[j].label+' · bar '+bar];
  }
  const paths=el('routes');
  const leave=()=>{el('errand').hidden=true;el('follow').onclick=null};
  function visit(stops,n){
    const spot=stops[n];
    const [j]=locate(spot);
    paths.close();
    select(j,true,spot[1]);
    if(n+1<stops.length){
      const [,where]=locate(stops[n+1]);
      el('follow').textContent='Next return  ·  '+where+'  →';
      el('follow').onclick=()=>visit(stops,n+1);
      el('errand').hidden=false;
    }
  }
  el('leave').onclick=leave;
  el('paths').onclick=()=>paths.showModal();
  for(const [title,stops] of themes){
    const section=document.createElement('details');
    const head=document.createElement('summary');
    head.textContent=title;
    section.append(head);
    section.open=title===themes[0][0];
    el('themes').append(section);
    for(const [n,spot] of stops.entries()){
      const [,where]=locate(spot);
      const button=document.createElement('button');
      const clue=document.createElement('em');
      button.textContent=where;
      clue.textContent=spot[2];
      button.append(clue);
      button.onclick=()=>visit(stops,n);
      section.append(button);
    }
  }
  return {
    title:'The Long Day',
    key:'clAIvier.longday.notes.v1',
    menu:j=>groups[Math.floor(j/16)],
    select(j){
      leave();
      const volume=Math.floor(j/16);
      for(const [n,row] of [...el('list').children].entries())row.hidden=Math.floor(n/8)!==volume;
      tabs.forEach((tab,n)=>tab.setAttribute('aria-pressed',String(n===volume)));
      el('volume').textContent=volumes[volume];
      el('bird').src=birds[volume];
    }
  };
})();
