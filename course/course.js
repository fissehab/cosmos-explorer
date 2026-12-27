/* How We Know the Cosmos: contents, progress ("Mark as read") and the contents button. Progress stays on this device (localStorage "cosmos.course.v1"). */
(function(){"use strict";
const MODULES={1:"Home: Earth, Moon and Sun",2:"The solar system",3:"Stars and the sky",4:"Gravity and orbits",5:"Starlight decoded",6:"Galaxies and dark matter",7:"The expanding universe",8:"Capstone",9:"Stars, omens and fate"};
const TRACKS={B:"Beginner",S:"Side module",I:"Intermediate",A:"Advanced",C:"Capstone"};
const LESSONS=[
 ["m1-l1-six-zooms","Six zooms, and what's real","B",1,15],
 ["m1-l2-true-scale","Earth, Moon and empty space","B",1,15],
 ["m1-l3-light-takes-time","Light takes time","B",1,15],
 ["m1-l4-seasons","Seasons","B",1,15],
 ["m1-l5-moon-phases","Moon phases","B",1,15],
 ["m2-l1-rocky-worlds","Rocky worlds","B",2,20],
 ["m2-l2-giants-ocean-moons","Giants and ocean moons","B",2,20],
 ["m2-l3-small-worlds-robots","Small worlds and our robots","B",2,20],
 ["m3-l1-light-year","The light-year","B",3,20],
 ["m3-l2-constellations","Constellations are a viewpoint","B",3,20],
 ["m3-l3-zodiac","The Sun's path and the zodiac","B",3,20],
 ["sf-l1-same-stars","Pictures on the same stars","S",9,20],
 ["sf-l2-planets-gods","Wanderers become gods","S",9,20],
 ["sf-worshipped-sky","Why people have worshipped the sky","S",9,20],
 ["sf-l3-omens-kings","Omens for kings","S",9,20],
 ["sf-l4-omens-to-fate","From omens to fate","S",9,20],
 ["sf-l5-birth-chart","How a birthday chart is made","S",9,20],
 ["sf-l6-reasoning-sky","Do the stars rule us? The sky itself","S",9,35],
 ["sf-l7-tests-freedom","Why it feels true, and what the tests show","S",9,35],
 ["sf-l8-scripture","What Scripture says","S",9,30],
 ["sf-l9-church","What the Church teaches","S",9,40],
 ["sf-l10-gospel-stars","A gospel in the stars?","S",9,15],
 ["sf-l11-friend","Talking with a friend who reads horoscopes","S",9,15],
 ["m4-l1-kepler","Kepler's laws, live","I",4,30],
 ["m4-l2-weighing-worlds","Newton: weighing worlds","I",4,30],
 ["m4-l3-exoplanets","Other suns' planets","I",4,30],
 ["m5-l1-parallax-brightness","Parallax and brightness","I",5,30],
 ["m5-l2-colour-hr","Colour, temperature and the HR diagram","I",5,30],
 ["m5-l3-star-lives","Lives of stars","I",5,30],
 ["m6-l1-milky-way","Our galaxy from inside","A",6,40],
 ["m6-l2-dark-matter","Rotation curves and dark matter","A",6,40],
 ["m6-l3-cosmic-web","Groups, clusters, voids, walls","A",6,40],
 ["m7-l1-hubble-law","Redshift, Hubble's law and the ladder","A",7,40],
 ["m7-l2-three-distances","Lookback time and three distances","A",7,40],
 ["m7-l3-cmb-horizons","The oldest light and the horizons","A",7,40],
 ["capstone-journey-out","The Journey out, explained","C",8,30]
].map(([slug,title,track,module,min])=>({slug,title,track,module,min}));
/* Natural Contemplation (glory/): the same pages, contents and progress, with their own list and store */
const NC_PARTS={1:"Earth and its lights",2:"Order, distance and the stars",3:"Galaxies, the unseen and the edge",4:"Christ, the Word and the Light"};
const NC=[
 ["nc-01-heavens","The heavens declare",1,17],
 ["nc-02-earth-home","Earth, a home made to be lived in",1,25],
 ["nc-03-lights-seasons","Lights for signs and seasons",1,26],
 ["nc-04-moon-times","The moon and the appointed times",1,31],
 ["nc-05-order-law","Order and law in the heavens",2,26],
 ["nc-06-scale-voyager","Emptiness and scale",2,28],
 ["nc-07-stars-by-name","He calls the stars by name",2,24],
 ["nc-08-pleiades-orion","The Pleiades and Orion",2,20],
 ["nc-09-light-time","Light and time: seeing the past",2,19],
 ["nc-10-milky-way","The Milky Way and our smallness",3,24],
 ["nc-11-galaxies","Galaxies beyond counting",3,21],
 ["nc-12-unseen","What cannot be seen",3,23],
 ["nc-13-edge","The edge of what can be seen",3,28],
 ["nc-14-hold-together","All things hold together",4,24],
 ["nc-15-star-bethlehem","The star and the Sun of righteousness",4,23],
 ["nc-16-tabor-light","Created light and the light of Tabor",4,31]
].map(([slug,title,module,min])=>({slug,title,track:"N",module,min}));
const isNC=document.body.dataset.series==="nc";
const LIST=isNC?NC:LESSONS,MODS=isNC?NC_PARTS:MODULES,TRK=isNC?{N:"Meditations"}:TRACKS;
window.COURSE={LESSONS,MODULES,TRACKS,NC,NC_PARTS};
const KEY=isNC?"cosmos.nc.v1":"cosmos.course.v1";
/* saved progress counts only as a plain object ({done:{slug:time}, last, rate, quiet}); anything else in the store is treated as empty */
const plain=o=>o!==null&&typeof o==="object"&&!Array.isArray(o);
const load=()=>{try{const o=JSON.parse(localStorage.getItem(KEY));return plain(o)?o:{};}catch(e){return{};}};
const st=load();if(!plain(st.done))st.done={};
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st));}catch(e){}};
const $=s=>document.querySelector(s);
const here=document.body.dataset.lesson||"";
/* Natural Contemplation on a narrow phone: the bar has room for "Contemplation" only; the link keeps its full name for screen readers */
if(isNC){const hm=$(".c-home");if(hm){const n=hm.textContent.trim();hm.setAttribute("aria-label",n);hm.innerHTML='<span class="full">Natural Contemplation</span><span class="short">Contemplation</span>';}}
const esc=t=>String(t).replace(/&/g,"&amp;").replace(/</g,"&lt;");
if(here&&LIST.some(l=>l.slug===here)){st.last=here;save();}

/* contents column / drawer */
const toc=$("#toc");
if(toc){
  let h="",tr="",mod=0;
  for(const l of LIST){
    if(l.track!==tr){if(tr)h+="</ol>";tr=l.track;h+="<h2>"+TRK[tr]+"</h2><ol>";mod=0;}
    if(l.module!==mod){mod=l.module;h+='<li class="mod">'+(isNC?"Part "+l.module+": ":l.module<8?"Module "+l.module+": ":"")+esc(MODS[l.module])+"</li>";}
    h+='<li><a href="'+l.slug+'.html"'+(l.slug===here?' aria-current="page"':"")+'><span class="tick" aria-hidden="true">'+(st.done[l.slug]?"✓":"")+"</span><span>"+esc(l.title)+(st.done[l.slug]?'<span class="vh"> (read)</span>':"")+"</span></a></li>";}
  h+=isNC?'</ol><h2>Reference</h2><ol><li><a href="scripture.html"'+(here==="scripture"?' aria-current="page"':"")+'><span class="tick"></span><span>Scripture index</span></a></li><li><a href="./"><span class="tick"></span><span>Natural Contemplation home</span></a></li><li><a href="../course/"><span class="tick"></span><span>The course</span></a></li></ol>'
    :'</ol><h2>Reference</h2><ol><li><a href="glossary.html"'+(here==="glossary"?' aria-current="page"':"")+'><span class="tick"></span><span>Glossary</span></a></li><li><a href="./"><span class="tick"></span><span>Course home</span></a></li></ol>';
  toc.innerHTML=h;document.body.classList.add("has-toc");
  const b=$(".c-toc-btn");
  if(b)b.onclick=()=>{const o=toc.classList.toggle("open");b.setAttribute("aria-expanded",String(o));if(o){const c=toc.querySelector('[aria-current="page"]')||toc.querySelector("a");c&&c.focus();}};
  document.addEventListener("keydown",e=>{if(e.key==="Escape"&&toc.classList.contains("open")){toc.classList.remove("open");b&&(b.setAttribute("aria-expanded","false"),b.focus());}});
}

/* Natural Contemplation: quiet reading (larger text, more space) is the default; the Aa button toggles it, remembered on the device */
if(isNC){const qb=$(".c-quiet");const setQ=q=>{document.body.classList.toggle("quiet",q);if(qb){qb.setAttribute("aria-pressed",String(q));qb.title=q?"Quiet reading on: tap for standard text":"Quiet reading off: tap for larger, calmer text";}};
  setQ(st.quiet!==false);if(qb)qb.onclick=()=>{st.quiet=!document.body.classList.contains("quiet");save();setQ(st.quiet);};}

/* Mark as read */
const db=$(".done-btn");
if(db&&here){const sync=()=>{const d=!!st.done[here];db.setAttribute("aria-pressed",String(d));db.textContent=d?" Read":"Mark as read";};
  sync();db.onclick=()=>{if(st.done[here])delete st.done[here];else st.done[here]=Date.now();save();sync();
    const a=toc&&toc.querySelector('[aria-current="page"] .tick');if(a)a.textContent=st.done[here]?"✓":"";};}

/* course home: ticks, progress, Continue */
document.querySelectorAll("[data-slug]").forEach(a=>{const t=a.querySelector(".tick");if(t&&st.done[a.dataset.slug]){t.textContent="✓";a.insertAdjacentHTML("beforeend",'<span class="vh"> (read)</span>');}});
const pg=$("#progress");if(pg){const n=LIST.filter(l=>st.done[l.slug]).length;pg.textContent=n?n+" of "+LIST.length+(isNC?" meditations":" lessons")+" read on this device":"";}
const cn=$("#continue");if(cn){const i=LIST.findIndex(l=>l.slug===st.last);const nx=i<0?LIST[0]:(st.done[LIST[i].slug]&&LIST[i+1])?LIST[i+1]:LIST[i];
  cn.href=nx.slug+".html";cn.textContent=(i<0?"Start: ":"Continue: ")+nx.title;}

/* Read aloud: recordings in a natural voice where made (voice.js), else the best voice on the device (same ranking as the 3D app), the text tidied for the ear, spoken a few sentences at a time
   (Chrome cuts single utterances off after about 15 s), the passage being read highlighted. Pause restarts the current passage, which is
   more reliable across browsers than speechSynthesis.pause(). */
const SS=window.speechSynthesis,mainEl=$("main");
if(mainEl&&here&&here!=="scripture"){   // also where the browser has no voice of its own (Facebook's browser on Android): the recordings play there too
  /* voice.js (one folder up) chooses the voice and tidies the text; the explorer uses the same file */
  const voiceP=new Promise((ok,no)=>{const s=document.createElement("script");s.src="../voice.js";s.onload=()=>ok(window.CosmosVoice);s.onerror=no;document.head.append(s);});let CV=null;voiceP.then(v=>{CV=v;},()=>{});
  /* what to read, in page order */
  const SKIP="#progress,.vh,.fnote,.nc-more,.sources,.pn,.done-btn,.dg-text,svg,table,.tbl,dl.where,.worked .num-only,.listen-row,#reader,nav,.co.maths details:not([open]),.co.check details>:not(summary),.co.try details>:not(summary),.kicker";
  const clean=e=>{const c=e.cloneNode(true);c.querySelectorAll(".tag,.open3d,.vh,sup.ref,sup.v,sup.fn,.co-k,svg").forEach(x=>x.remove());c.querySelectorAll((e.closest(".know-row")?"strong,":"")+".q,.opt,.c-opt").forEach(x=>x.append(". "));c.querySelectorAll("p").forEach(x=>x.append(" "));
    /* powers as words ("r squared", "10 to the power minus 11"), and an integral's limits, so the maths is said as written, not "1025" */
    c.querySelectorAll("sub+sup").forEach(x=>{const b=x.previousElementSibling,t=b.previousSibling;if(t&&t.nodeType===3&&/∫\s*$/.test(t.data)){t.data=t.data.replace(/∫\s*$/,"");b.textContent=" the integral from "+b.textContent+" to "+x.textContent.replace("∞","infinity")+" of ";x.remove();}});
    c.querySelectorAll("sup").forEach(x=>{const v=x.textContent.trim();x.textContent=v==="2"?" squared ":v==="3"?" cubed ":" to the power "+v.replace(/^[−-]/,"minus ")+" ";});c.querySelectorAll("a[data-slug] .t").forEach(x=>x.append(", "));c.querySelectorAll("p.small").forEach(x=>{if(/^Checked against:/.test(x.textContent.trim()))x.remove();});return c.textContent.replace(/\[\d+(?:[,–-]\d+)*\]/g,"").replace(/([?.])\. /g,"$1 ").replace(/\s+([.,;:])/g,"$1").replace(/:\.(?=\s|$)/g,".").replace(/\s+/g," ").trim();};
  const items=()=>{const out=[];
    mainEl.querySelectorAll("h1,h2,h3,p,li,dd,.eq,figcaption,summary,blockquote>footer").forEach(e=>{
      if(e.closest(SKIP)||e.matches(".co-k")||(here==="glossary"&&e.matches("h2")&&e.textContent.trim().length===1))return;   // the glossary's letter headings are for the eye
      if(e.matches("p,li")&&e.closest("figcaption"))return;
      if(e.matches("p")&&e.parentElement.closest("li,dd"))return;
      let t;
      if(e.matches(".eq"))t="Equation: "+(e.getAttribute("aria-label")||e.textContent);
      else if(e.matches("figcaption"))t="Picture: "+clean(e);
      else if(e.matches("summary")){if(!e.closest(".co.check"))return;t="Question: "+clean(e);}
      else if(e.matches("dd")&&(e.closest(".co.myth")||here==="glossary")){const dt=e.previousElementSibling;t=(dt?dt.textContent+": ":"")+clean(e);}
      else t=clean(e);
      if(e.matches("blockquote>footer"))t="— "+t+".";
      else if(e.matches(".nc-prayer blockquote>p:first-of-type"))t="Prayer. "+t;
      const co=e.closest(".co");
      if(co&&co.querySelector(".co-k")&&!co.dataset.said){const k=co.querySelector(".co-k").textContent.replace(/[◇◆▶✕∑?]/g,"").trim();if(k){t=k+". "+t;co.dataset.said=1;}}
      if(t&&/[A-Za-z0-9]/.test(t))out.push({e,t});});
    mainEl.querySelectorAll("[data-said]").forEach(x=>delete x.dataset.said);return out;};
  const RATES=[.85,1,1.15,1.3],rm=matchMedia("(prefers-reduced-motion: reduce)");
  let L=[],i=0,on=false,paused=false,gen=0,rate=RATES.includes(st.rate)?st.rate:1;
  /* the place reached on each page, on this device only: the passage's number and its first words, so an edited page still finds it */
  const PK="cosmos.listen.v1",places=()=>{try{const o=JSON.parse(localStorage.getItem(PK));return plain(o)?o:{};}catch(e){return{};}},pid=(isNC?"nc:":"")+here;
  const keep=()=>{try{const o=places();if(i>0&&i<L.length)o[pid]={i,t:L[i].t.slice(0,60)};else delete o[pid];localStorage.setItem(PK,JSON.stringify(o));}catch(e){}};
  const place=X=>{const p=places()[pid];if(!plain(p)||!Number.isInteger(p.i)||typeof p.t!=="string")return 0;const hit=X.map((x,k)=>x.t.slice(0,60)===p.t?k:-1).filter(k=>k>=0);
    return hit.length?hit.sort((a,b)=>Math.abs(a-p.i)-Math.abs(b-p.i))[0]:0;};
  /* UI: the Listen button under the title, and a player bar while reading */
  const words=items().reduce((n,x)=>n+x.t.split(/\s+/).length,0),mins=Math.max(1,Math.round(words/150));
  const row=document.createElement("div");row.className="listen-row";
  row.innerHTML='<button class="listen" type="button" aria-describedby="listen-n"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg><span>Listen</span></button><span class="listen-n" id="listen-n">about '+mins+' min</span><button class="listen-again" type="button" hidden>Start again</button>';
  const h1=mainEl.querySelector("h1");(h1||mainEl.firstChild).after(row);
  const bar=document.createElement("div");bar.id="reader";bar.hidden=true;bar.setAttribute("role","region");bar.setAttribute("aria-label","Read aloud");
  bar.innerHTML='<div class="rs"><input type="range" min="0" max="0" value="0" step="1" aria-label="Place in the page"><span class="rt" aria-hidden="true"></span></div><button type="button" data-a="back" aria-label="Previous passage">⏮</button><button type="button" data-a="play" class="rp" aria-label="Pause">❚❚</button><button type="button" data-a="next" aria-label="Next passage">⏭</button>'+
    '<button type="button" data-a="rate" class="rr" aria-label="Reading speed">1×</button><span class="rw" aria-live="polite"></span><button type="button" data-a="stop" aria-label="Stop reading">✕</button>';
  document.body.appendChild(bar);
  const pb=bar.querySelector(".rp"),rb=bar.querySelector(".rr"),rw=bar.querySelector(".rw"),lb=row.querySelector(".listen"),ab=row.querySelector(".listen-again"),ln=row.querySelector(".listen-n"),sl=bar.querySelector("input"),rt=bar.querySelector(".rt");
  let sliding=false;const wc=x=>x.t.split(/\s+/).length,minsTo=k=>L.slice(0,k).reduce((n,x)=>n+wc(x),0)/150/rate,mmss=m=>{const s=Math.round(m*60);return Math.floor(s/60)+":"+String(s%60).padStart(2,"0");};
  const slide=k=>{sl.max=Math.max(0,L.length-1);if(!sliding)sl.value=k;sl.style.setProperty("--p",(L.length>1?k/(L.length-1)*100:0)+"%");const now=mmss(minsTo(k)),all=mmss(minsTo(L.length));rt.textContent=now+" / "+all;sl.setAttribute("aria-valuetext","about "+now+" of "+all);};
  const fmtRate=()=>{rb.textContent=(rate===1?"1":String(rate))+"×";rb.setAttribute("aria-label","Reading speed "+rate+" times");};fmtRate();
  const mark=()=>{mainEl.querySelectorAll(".reading").forEach(x=>x.classList.remove("reading"));const it=L[i];if(!it)return;it.e.classList.add("reading");slide(i);keep();
    const r=it.e.getBoundingClientRect();if(r.top<80||r.bottom>innerHeight-140)it.e.scrollIntoView({block:"center",behavior:rm.matches?"auto":"smooth"});
    const sec=it.e.closest("section")&&it.e.closest("section").querySelector("h2");rw.textContent=sec?sec.textContent:(h1?h1.textContent:"");};
  /* a passage plays from its recording (voice.js: clip) when there is one; else, or if it fails to load, the device's voice reads it */
  const au=new Audio();au.preload="auto";let auI=-1,RS=null;const warm=new Map();
  voiceP.then(v=>v.recorded()).then(s=>{if(!s.failed)RS=s;},()=>{});   // the list of recordings is in before the first press
  const hush=()=>{if(SS)SS.cancel();au.pause();},has=t=>RS.failed||RS.has(CV.key(t));   // no list: try each recording anyway
  /* iPhones let a page make sound only from the press itself: when the list is still on its way, a moment of silence starts the player inside the press, and the same player then carries on */
  const QUIET="data:audio/wav;base64,UklGRrQBAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YZABAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICA",unlock=()=>{if(CV&&RS)return;au.onended=au.onerror=null;au.src=QUIET;const p=au.play();if(p)p.catch(()=>{});};
  const stuck=()=>{paused=true;auI=-1;L[i].rec=true;sync();rw.textContent="The sound could not be loaded. Check your connection, then press play.";};
  const prefetch=k=>{const x=L[k];if(!x||!RS||!has(x.t)||warm.has(k))return;const a=new Audio();a.preload="auto";a.src=CV.clip(x.t);warm.set(k,a);if(warm.size>3)warm.delete(warm.keys().next().value);};
  const speakItem=()=>{const g=++gen;hush();if(i>=L.length){i=0;keep();stop();return;}if(!CV){voiceP.then(()=>{if(g===gen)speakItem();},()=>{if(g===gen)stop();});return;}
    if(!RS){CV.recorded().then(s=>{RS=s;if(g===gen)speakItem();});return;}mark();
    const it=L[i];
    if(it.rec!==false&&has(it.t)){const k=i;auI=k;au.src=CV.clip(it.t);au.playbackRate=rate;au.preservesPitch=au.webkitPreservesPitch=true;
      au.onended=()=>{if(g===gen&&on&&!paused){i++;speakItem();}};
      au.onerror=()=>{if(g!==gen||auI!==k)return;it.rec=false;auI=-1;if(SS)speakItem();else stuck();};
      au.play().then(()=>prefetch(k+1),e=>{if(g!==gen)return;if(e&&e.name==="NotAllowedError"){paused=true;sync();}});   // a refresh needs a press first
      return;}
    auI=-1;if(!SS){i++;speakItem();return;}   // no recording and no voice: on to the next passage
    const parts=CV.chunks(it.t);
    setTimeout(()=>{if(g!==gen)return;   // Chrome can drop a speak() issued in the same tick as cancel()
      parts.forEach((p,k)=>{const u=CV.say(p,rate);
        if(k===parts.length-1)u.onend=()=>{if(g===gen&&on&&!paused){i++;speakItem();}};
        u.onerror=e=>{if(g===gen&&e.error!=="interrupted"&&e.error!=="canceled"&&k===parts.length-1){i++;speakItem();}};SS.speak(u);});},60);};
  const sync=()=>{bar.hidden=!on;document.body.classList.toggle("reading-on",on);pb.textContent=paused?"▶":"❚❚";pb.setAttribute("aria-label",paused?"Resume":"Pause");
    const at=on?0:place(items());lb.querySelector("span").textContent=on?(paused?"Resume":"Pause"):at?"Continue listening":"Listen";ab.hidden=!at;lb.setAttribute("aria-pressed",String(on&&!paused));};
  function start(from){L=items();i=from||0;on=true;paused=false;sync();speakItem();unlock();}
  function stop(){gen++;hush();auI=-1;on=false;paused=false;mainEl.querySelectorAll(".reading").forEach(x=>x.classList.remove("reading"));sync();}
  const toggle=()=>{if(!on)return start(place(items()));paused=!paused;sync();
    if(paused){if(auI===i&&!au.ended)au.pause();else{gen++;hush();}}   // a recording pauses where it is; the device voice restarts its passage
    else if(auI===i&&au.src&&!au.ended){au.playbackRate=rate;au.play().catch(()=>speakItem());}else{speakItem();unlock();}};
  lb.onclick=toggle;ab.onclick=()=>{start(0);lb.focus();};
  /* the slider: dragging shows where it will land, letting go moves there (and stays paused if it was paused) */
  const seek=k=>{i=Math.max(0,Math.min(L.length-1,k));gen++;hush();auI=-1;if(paused)mark();else speakItem();};
  sl.addEventListener("input",()=>{sliding=true;slide(+sl.value);const s=L[+sl.value]&&L[+sl.value].e.closest("section"),h=s&&s.querySelector("h2");rw.textContent=h?h.textContent:h1?h1.textContent:"";});
  sl.addEventListener("change",()=>{sliding=false;seek(+sl.value);});
  bar.onclick=e=>{const a=e.target.closest("button");if(!a)return;const k=a.dataset.a;
    if(k==="play")toggle();else if(k==="stop"){stop();lb.focus();}
    else if(k==="back"){i=Math.max(0,i-1);paused=false;sync();speakItem();}else if(k==="next"){i=Math.min(L.length-1,i+1);paused=false;sync();speakItem();}
    else if(k==="rate"){rate=RATES[(RATES.indexOf(rate)+1)%RATES.length];st.rate=rate;save();fmtRate();slide(i);if(auI===i)au.playbackRate=rate;else if(on&&!paused)speakItem();}};
  /* while reading, a click on a paragraph reads from there */
  mainEl.addEventListener("click",e=>{if(!on||e.target.closest("a,button,summary,input"))return;const k=L.findIndex(x=>x.e===e.target.closest("h1,h2,h3,p,li,dd,.eq,figcaption,summary"));if(k>=0){i=k;paused=false;sync();speakItem();}});
  document.addEventListener("keydown",e=>{if(e.key==="Escape"&&on){stop();}});
  /* a refresh with the player open brings it back, paused at the same passage (browsers let a page speak only after a press) */
  const OPEN="cosmos.listen.open";addEventListener("pagehide",()=>{hush();try{if(on)sessionStorage.setItem(OPEN,pid);else sessionStorage.removeItem(OPEN);}catch(e){}});
  let was="";try{was=sessionStorage.getItem(OPEN);sessionStorage.removeItem(OPEN);}catch(e){}
  if(was===pid){L=items();i=place(L);on=paused=true;sync();requestAnimationFrame(()=>{if(on&&paused)mark();});}else sync();
  window.COURSE.reader={items:()=>items().map(x=>x.t),seek,ready:voiceP,ear:t=>CV?CV.ear(t):t,chunks:t=>CV?CV.chunks(t):[t],state:()=>({on,paused,i,n:L.length,rate,voice:auI===i&&auI>=0?"recorded":CV&&CV.voice&&CV.voice.name}),clips:()=>CV?items().map(x=>({key:CV.key(x.t),text:CV.ear(x.t)})):[],start,stop};
}
/* Links that leave these pages, into the explorer or to another site, open in a new tab, so the reader keeps their place
   (the user's rule, 2026-12-22). Moving between lessons or meditations stays in the same tab. The explorer's gold Back button
   closes its tab again. */
const away=h=>/^\.\.\/(index\.html)?(#.*)?$/.test(h)||/^https?:\/\//i.test(h);
document.querySelectorAll("a[href]").forEach(a=>{if(!away(a.getAttribute("href")))return;a.target="_blank";a.rel="noopener";
  if(!a.querySelector(".newtab"))a.insertAdjacentHTML("beforeend",'<span class="vh newtab"> (opens in a new tab)</span>');});
})();
