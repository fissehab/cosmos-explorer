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
 ["nc-01-heavens","The heavens are telling",1,17],
 ["nc-02-earth-home","Earth, a home made to be lived in",1,26],
 ["nc-03-lights-seasons","Lights for signs and seasons",1,26],
 ["nc-04-moon-times","The moon and the appointed times",1,31],
 ["nc-05-order-law","Order and law in the heavens",2,27],
 ["nc-06-scale-voyager","Emptiness and scale",2,28],
 ["nc-07-stars-by-name","He calls the stars by name",2,24],
 ["nc-08-pleiades-orion","The Pleiades and Orion",2,20],
 ["nc-09-light-time","Light and time: seeing the past",2,20],
 ["nc-10-milky-way","The Milky Way and our smallness",3,24],
 ["nc-11-galaxies","Galaxies beyond counting",3,22],
 ["nc-12-unseen","What cannot be seen",3,23],
 ["nc-13-edge","The edge of what can be seen",3,29],
 ["nc-14-hold-together","All things hold together",4,25],
 ["nc-15-star-bethlehem","The star and the Sun of righteousness",4,23],
 ["nc-16-tabor-light","Created light and the light of Tabor",4,32]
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

/* Read aloud: the best voice on the device (same ranking as the 3D app), the text tidied for the ear, spoken a few sentences at a time
   (Chrome cuts single utterances off after about 15 s), the passage being read highlighted. Pause restarts the current passage, which is
   more reliable across browsers than speechSynthesis.pause(). */
const SS=window.speechSynthesis,mainEl=$("main");
if(SS&&mainEl&&here&&here!=="scripture"){
  const VBAD=/\b(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Good News|Jester|Organ|Superstar|Trinoids|Whisper|Wobble|Zarvox|Ralph|Fred|Junior|Kathy|Princess|Grandma|Grandpa|Eddy|Flo|Reed|Rocko|Sandy|Shelley|eSpeak)\b/i;
  const score=v=>{const n=v.name;let s=VBAD.test(n)?-100:0;
    if(/Natural|Neural/i.test(n))s+=60;if(/Premium/i.test(n))s+=55;if(/Enhanced/i.test(n))s+=45;if(/Siri/i.test(n))s+=40;if(/^Google/i.test(n))s+=35;if(/Online/i.test(n))s+=20;
    if(/^(Samantha|Daniel|Karen|Moira|Serena|Tessa|Arthur|Martha|Catherine|Aaron|Nicky|Libby|Sonia|Ryan|Aria|Jenny|Guy)\b/i.test(n))s+=15;
    if(/^en[-_]GB/i.test(v.lang))s+=4;else if(/^en[-_](US|AU|IE|CA|NZ)/i.test(v.lang))s+=3;else if(/^en[-_](IN|ZA)/i.test(v.lang))s+=2;return s+(v.default?1:0);};
  let voice=null;const pick=()=>{const vs=SS.getVoices().filter(v=>/^en([-_]|$)/i.test(v.lang));voice=vs.length?vs.sort((a,b)=>score(b)-score(a))[0]:null;};
  pick();SS.addEventListener?SS.addEventListener("voiceschanged",pick):(SS.onvoiceschanged=pick);
  const SUP={"⁰":"0","¹":"1","²":"2","³":"3","⁴":"4","⁵":"5","⁶":"6","⁷":"7","⁸":"8","⁹":"9","⁻":"minus "};
  const BOOK="(?:[1-4] )?(?:[A-Z][a-z]+)(?: of [A-Z][a-z]+)?";   // "Psalm 19:1–6 (Greek 18:2–7)" and the older "Psalm 19 (18):1–6" → "Psalm 19, verses 1 to 6"
  const refs=t=>t.replace(/ \(Greek \d+(?::\d+(?:\s*[–-]\s*\d+)?)?\)/g,"").replace(new RegExp("\\b("+BOOK+") (\\d+)(?: \\(\\d+\\))?:(\\d+)\\s*[–-]\\s*(\\d+)","g"),"$1 $2, verses $3 to $4")
    .replace(new RegExp("\\b("+BOOK+") (\\d+)(?: \\(\\d+\\))?:(\\d+)","g"),"$1 $2, verse $3").replace(/\b([1-4]) (Enoch|Kings|Samuel|Chronicles|Corinthians|Thessalonians|Timothy|Peter|John|Esdras|Maccabees)\b/g,(m,n,b)=>["","First","Second","Third","Fourth"][n]+" "+b);
  const ear=t=>(" "+refs(t)+" ")
    .replace(/([⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)/g,m=>{const n=[...m].map(c=>SUP[c]).join("");return n==="2"?" squared ":n==="3"?" cubed ":" to the power "+n+" ";})
    .replace(/[₀-₉]/g,c=>" "+(c.charCodeAt(0)-8320)).replace(/\bH\s?0\b/g,"H-nought")
    .replace(/[✓✕◇◆▶∑✦→←↑↓▾]/g," ").replace(/\s*·\s*/g,", ").replace(/≈/g," about ").replace(/~\s*/g,"about ").replace(/≤/g," at most ").replace(/≥/g," at least ").replace(/−/g,"-")
    .replace(/(\d)\s*–\s*(\d)/g,"$1 to $2").replace(/–/g,", ").replace(/±/g," plus or minus ").replace(/×/g," times ").replace(/(\d)\s*°/g,"$1 degrees").replace(/\be\.g\.\s*/g,"for example ").replace(/\bi\.e\.\s*/g,"that is ")
    .replace(/\bc\.\s*(?=\d)/g,"about ").replace(/km\/s\/Mpc\b/g,"kilometres per second per megaparsec").replace(/\bkm\/s\b/g,"kilometres per second").replace(/m\/s\s*squared/g,"metres per second squared")
    .replace(/(\d)\s*km\b/g,"$1 kilometres").replace(/(\d)\s*AU\b/g,"$1 astronomical units").replace(/(\d)\s*kg\b/g,"$1 kilograms")
    .replace(/(\d)\s*ly\b/g,"$1 light-years").replace(/(\d)\s*kly\b/g,"$1 thousand light-years").replace(/(\d)\s*Mly\b/g,"$1 million light-years").replace(/(\d)\s*Gly\b/g,"$1 billion light-years")
    .replace(/(\d)\s*Mpc\b/g,"$1 megaparsecs").replace(/(\d)\s*kpc\b/g,"$1 kiloparsecs").replace(/(\d)\s*pc\b/g,"$1 parsecs").replace(/(\d)\s*Gyr\b/g,"$1 billion years").replace(/(\d)\s*Myr\b/g,"$1 million years")
    .replace(/(\d)\s*mas\b/g,"$1 milliarcseconds").replace(/(\d)\s*″/g,"$1 arcseconds").replace(/(\d)\s*′/g,"$1 arcminutes").replace(/(\d)\s*K\b/g,"$1 kelvin").replace(/(\d)\s*M☉/g,"$1 solar masses").replace(/M☉/g,"solar masses")
    .replace(/(\d) min\b/g,"$1 minutes").replace(/(\d) s\b/g,"$1 seconds").replace(/(\d)σ/g,"$1 sigma").replace(/Ω/g," omega ").replace(/Λ/g," lambda ").replace(/λ/g," lambda ")
    .replace(/\s=\s/g," equals ").replace(/\s?\(([a-d])\)\s/g,", $1: ").replace(/\bUTC\b/g,"U T C").replace(/\s+([,.;:!?])/g,"$1").replace(/([?.!:]),/g,"$1").replace(/\s+/g," ").trim();
  const chunks=t=>{const out=[];let cur="";for(const p of ear(t).replace(/([.!?])\s+(?=[A-Z"'(“])/g,"$1\u0001").split("\u0001")){if(cur&&cur.length+p.length>200){out.push(cur);cur=p;}else cur=cur?cur+" "+p:p;}if(cur)out.push(cur);return out;};
  /* what to read, in page order */
  const SKIP=".vh,.fnote,.nc-more,.sources,.pn,.done-btn,.dg-text,svg,table,.tbl,dl.where,.worked .num-only,.listen-row,#reader,nav,.co.maths details:not([open]),.co.check details>:not(summary),.kicker";
  const clean=e=>{const c=e.cloneNode(true);c.querySelectorAll(".tag,.open3d,.vh,sup.ref,sup.v,sup.fn,.co-k,svg").forEach(x=>x.remove());c.querySelectorAll((e.closest(".know-row")?"strong,":"")+".q,.opt,.c-opt").forEach(x=>x.append(". "));return c.textContent.replace(/\[\d+(?:[,–-]\d+)*\]/g,"").replace(/([?.])\. /g,"$1 ").replace(/\s+([.,;:])/g,"$1").replace(/\s+/g," ").trim();};
  const items=()=>{const out=[];
    mainEl.querySelectorAll("h1,h2,h3,p,li,dd,.eq,figcaption,summary,blockquote>footer").forEach(e=>{
      if(e.closest(SKIP)||e.matches(".co-k"))return;
      if(e.matches("p,li")&&e.closest("figcaption"))return;
      if(e.matches("p")&&e.parentElement.closest("li,dd"))return;
      let t;
      if(e.matches(".eq"))t="Equation: "+(e.getAttribute("aria-label")||e.textContent);
      else if(e.matches("figcaption"))t="Picture: "+clean(e);
      else if(e.matches("summary")){if(!e.closest(".co.check"))return;t="Question: "+clean(e);}
      else if(e.matches("dd")&&e.closest(".co.myth")){const dt=e.previousElementSibling;t=(dt?dt.textContent+": ":"")+clean(e);}
      else t=clean(e);
      if(e.matches("blockquote>footer"))t="— "+t+".";
      else if(e.matches(".nc-prayer blockquote>p:first-of-type"))t="Prayer. "+t;
      const co=e.closest(".co");
      if(co&&co.querySelector(".co-k")&&!co.dataset.said){const k=co.querySelector(".co-k").textContent.replace(/[◇◆▶✕∑?]/g,"").trim();if(k){t=k+". "+t;co.dataset.said=1;}}
      if(t&&/[A-Za-z0-9]/.test(t))out.push({e,t});});
    mainEl.querySelectorAll("[data-said]").forEach(x=>delete x.dataset.said);return out;};
  const RATES=[.85,1,1.15,1.3],rm=matchMedia("(prefers-reduced-motion: reduce)");
  let L=[],i=0,on=false,paused=false,gen=0,rate=RATES.includes(st.rate)?st.rate:1;
  /* UI: the Listen button under the title, and a player bar while reading */
  const words=items().reduce((n,x)=>n+x.t.split(/\s+/).length,0),mins=Math.max(1,Math.round(words/150));
  const row=document.createElement("div");row.className="listen-row";
  row.innerHTML='<button class="listen" type="button" aria-describedby="listen-n"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg><span>Listen</span></button><span class="listen-n" id="listen-n">about '+mins+" min</span>";
  const h1=mainEl.querySelector("h1");(h1||mainEl.firstChild).after(row);
  const bar=document.createElement("div");bar.id="reader";bar.hidden=true;bar.setAttribute("role","region");bar.setAttribute("aria-label","Read aloud");
  bar.innerHTML='<button type="button" data-a="back" aria-label="Previous passage">⏮</button><button type="button" data-a="play" class="rp" aria-label="Pause">❚❚</button><button type="button" data-a="next" aria-label="Next passage">⏭</button>'+
    '<button type="button" data-a="rate" class="rr" aria-label="Reading speed">1×</button><span class="rw" aria-live="polite"></span><button type="button" data-a="stop" aria-label="Stop reading">✕</button>';
  document.body.appendChild(bar);
  const pb=bar.querySelector(".rp"),rb=bar.querySelector(".rr"),rw=bar.querySelector(".rw"),lb=row.querySelector(".listen");
  const fmtRate=()=>{rb.textContent=(rate===1?"1":String(rate))+"×";rb.setAttribute("aria-label","Reading speed "+rate+" times");};fmtRate();
  const mark=()=>{mainEl.querySelectorAll(".reading").forEach(x=>x.classList.remove("reading"));const it=L[i];if(!it)return;it.e.classList.add("reading");
    const r=it.e.getBoundingClientRect();if(r.top<80||r.bottom>innerHeight-90)it.e.scrollIntoView({block:"center",behavior:rm.matches?"auto":"smooth"});
    const sec=it.e.closest("section")&&it.e.closest("section").querySelector("h2");rw.textContent=sec?sec.textContent:(h1?h1.textContent:"");};
  const speakItem=()=>{const g=++gen;SS.cancel();if(i>=L.length){stop();return;}mark();const parts=chunks(L[i].t);
    if(!voice)pick();const nat=voice&&/Natural|Neural|Premium|Enhanced|Siri|Google/i.test(voice.name);
    setTimeout(()=>{if(g!==gen)return;   // Chrome can drop a speak() issued in the same tick as cancel()
      parts.forEach((p,k)=>{const u=new SpeechSynthesisUtterance(p);if(voice){u.voice=voice;u.lang=voice.lang;}else u.lang="en-GB";u.rate=(nat?1:.92)*rate;u.pitch=1;u.volume=1;
        if(k===parts.length-1)u.onend=()=>{if(g===gen&&on&&!paused){i++;speakItem();}};
        u.onerror=e=>{if(g===gen&&e.error!=="interrupted"&&e.error!=="canceled"&&k===parts.length-1){i++;speakItem();}};SS.speak(u);});},60);};
  const sync=()=>{bar.hidden=!on;document.body.classList.toggle("reading-on",on);pb.textContent=paused?"▶":"❚❚";pb.setAttribute("aria-label",paused?"Resume":"Pause");
    lb.querySelector("span").textContent=on?(paused?"Resume":"Pause"):"Listen";lb.setAttribute("aria-pressed",String(on&&!paused));};
  function start(from){L=items();i=from||0;on=true;paused=false;sync();speakItem();}
  function stop(){gen++;SS.cancel();on=false;paused=false;mainEl.querySelectorAll(".reading").forEach(x=>x.classList.remove("reading"));sync();}
  const toggle=()=>{if(!on)return start(0);paused=!paused;sync();if(paused){gen++;SS.cancel();}else speakItem();};
  lb.onclick=toggle;
  bar.onclick=e=>{const a=e.target.closest("button");if(!a)return;const k=a.dataset.a;
    if(k==="play")toggle();else if(k==="stop"){stop();lb.focus();}
    else if(k==="back"){i=Math.max(0,i-1);paused=false;sync();speakItem();}else if(k==="next"){i=Math.min(L.length-1,i+1);paused=false;sync();speakItem();}
    else if(k==="rate"){rate=RATES[(RATES.indexOf(rate)+1)%RATES.length];st.rate=rate;save();fmtRate();if(on&&!paused)speakItem();}};
  /* while reading, a click on a paragraph reads from there */
  mainEl.addEventListener("click",e=>{if(!on||e.target.closest("a,button,summary,input"))return;const k=L.findIndex(x=>x.e===e.target.closest("h1,h2,h3,p,li,dd,.eq,figcaption,summary"));if(k>=0){i=k;paused=false;sync();speakItem();}});
  document.addEventListener("keydown",e=>{if(e.key==="Escape"&&on){stop();}});
  addEventListener("pagehide",()=>SS.cancel());
  window.COURSE.reader={items:()=>items().map(x=>x.t),ear,chunks,state:()=>({on,paused,i,n:L.length,rate,voice:voice&&voice.name}),start,stop};
}
/* Links that leave these pages, into the explorer or to another site, open in a new tab, so the reader keeps their place
   (the user's rule, 2026-12-22). Moving between lessons or meditations stays in the same tab. The explorer's gold Back button
   closes its tab again. */
const away=h=>/^\.\.\/(index\.html)?(#.*)?$/.test(h)||/^https?:\/\//i.test(h);
document.querySelectorAll("a[href]").forEach(a=>{if(!away(a.getAttribute("href")))return;a.target="_blank";a.rel="noopener";
  if(!a.querySelector(".newtab"))a.insertAdjacentHTML("beforeend",'<span class="vh newtab"> (opens in a new tab)</span>');});
})();
