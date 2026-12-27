/* Read aloud, shared by the explorer (index.html), the course and Natural Contemplation (course/course.js):
   a soft American woman's voice if this device has one, else its best English voice (neural "Natural", "Online", "Premium", "Enhanced", Siri and Google voices first, novelty voices never),
   the text tidied for the ear, and cut into a few sentences at a time, so nothing stops halfway (Chrome ends a single utterance after about 15 s). */
(function(){
"use strict";
  const SS=window.speechSynthesis;
  const VBAD=/\b(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Good News|Jester|Organ|Superstar|Trinoids|Whisper|Wobble|Zarvox|Ralph|Fred|Junior|Kathy|Princess|Grandma|Grandpa|Eddy|Flo|Reed|Rocko|Sandy|Shelley|eSpeak)\b/i;
  const SOFT=["Ava","Jenny","Aria","Allison","Zoe","Noelle","Joelle","Emma","Michelle","Samantha","Nicky","Susan","Ana","Zira"];
  const score=v=>{const n=v.name;let s=VBAD.test(n)?-100:0;
    if(/Natural|Neural/i.test(n))s+=60;if(/Premium/i.test(n))s+=55;if(/Enhanced/i.test(n))s+=45;if(/Siri/i.test(n))s+=40;if(/^Google/i.test(n))s+=35;if(/Online/i.test(n))s+=20;
    // the user's choice (2026-12-23): a soft, young American woman's voice, whatever else the device has; after those, other women's voices
    const us=/^en[-_]US/i.test(v.lang),k=SOFT.findIndex(w=>new RegExp("\\b"+w+"\\b","i").test(n));if(us&&k>=0)s+=140-k;else if(us&&/\bfemale\b|^Google US English/i.test(n))s+=45;
    else if(/\bfemale\b|\b(Karen|Moira|Serena|Tessa|Martha|Catherine|Libby|Sonia|Kate|Stephanie|Matilda|Fiona|Natasha|Clara|Emily|Hazel|Susan)\b/i.test(n))s+=20;
    if(us)s+=6;else if(/^en[-_](CA|GB|AU|IE|NZ)/i.test(v.lang))s+=3;else if(/^en[-_](IN|ZA)/i.test(v.lang))s+=2;return s+(v.default?1:0);};
  let voice=null;const english=()=>SS?SS.getVoices().filter(v=>/^en([-_]|$)/i.test(v.lang)):[];
  const pick=()=>{const vs=english();return voice=vs.length?vs.sort((a,b)=>score(b)-score(a))[0]:null;};
  if(SS){pick();SS.addEventListener?SS.addEventListener("voiceschanged",pick):(SS.onvoiceschanged=pick);}   // Chrome lists its voices a moment after load
  const SUP={"⁰":"0","¹":"1","²":"2","³":"3","⁴":"4","⁵":"5","⁶":"6","⁷":"7","⁸":"8","⁹":"9","⁻":"minus "};
  const BOOK="(?:[1-4] )?(?:[A-Z][a-z]+)(?: of [A-Z][a-z]+)?";   // "Psalm 19:1–6 (Greek 18:2–7)" and the older "Psalm 19 (18):1–6" → "Psalm 19, verses 1 to 6"
  const refs=t=>t.replace(/ \(Greek \d+(?::\d+(?:\s*[–-]\s*\d+)?)?\)/g,"").replace(new RegExp("\\b("+BOOK+") (\\d+)(?: \\(\\d+\\))?:(\\d+)\\s*[–-]\\s*(\\d+)","g"),"$1 $2, verses $3 to $4")
    .replace(new RegExp("\\b(?!(?:At|From|To|By|Until|Before|After|About|Around)\\b)("+BOOK+") (\\d+)(?: \\(\\d+\\))?:(\\d+)(?!\\d| ?UTC)","g"),"$1 $2, verse $3").replace(/\b([1-4]) (Enoch|Kings|Samuel|Chronicles|Corinthians|Thessalonians|Timothy|Peter|John|Esdras|Maccabees)\b/g,(m,n,b)=>["","First","Second","Third","Fourth"][n]+" "+b);
  const ear=t=>(" "+refs(String(t).replace(/<[^>]+>/g," "))+" ").replace(/\bLORD\b/g,"Lord").replace(/\bGOD\b/g,"God")
    .replace(/([⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)/g,m=>{const n=[...m].map(c=>SUP[c]).join("");return n==="2"?" squared ":n==="3"?" cubed ":" to the power "+n+" ";})
    .replace(/[₀-₉]/g,c=>" "+(c.charCodeAt(0)-8320)).replace(/\bH\s?0\b/g,"H-nought")
    .replace(/[✓✕◇◆▶∑✦→←↑↓▾⚠⌖●○]/g," ").replace(/\s*·\s*/g,", ").replace(/\s\/\s*(?=[A-Z])/g,", ").replace(/≈/g," about ").replace(/~\s*/g,"about ").replace(/≤/g," at most ").replace(/≥/g," at least ").replace(/−/g,"-")
    .replace(/(\d)\s*–\s*(\d)/g,"$1 to $2").replace(/–/g,", ").replace(/±/g," plus or minus ").replace(/×/g," times ").replace(/(\d)\s*°/g,"$1 degrees").replace(/\be\.g\.\s*/g,"for example ").replace(/\bi\.e\.\s*/g,"that is ")
    .replace(/\bc\.\s*(?=\d)/g,"about ").replace(/km\/s\/Mpc\b/g,"kilometres per second per megaparsec").replace(/\bkm\/s\b/g,"kilometres per second").replace(/m\/s\s*squared/g,"metres per second squared")
    .replace(/(\d)\s*km\b/g,"$1 kilometres").replace(/\b(thousand|million|billion|trillion) km\b/g,"$1 kilometres").replace(/(\d)\s*AU\b/g,"$1 astronomical units").replace(/(\d)\s*kg\b/g,"$1 kilograms")
    .replace(/(\d)\s*ly\b/g,"$1 light-years").replace(/(\d)\s*kly\b/g,"$1 thousand light-years").replace(/(\d)\s*Mly\b/g,"$1 million light-years").replace(/(\d)\s*Gly\b/g,"$1 billion light-years")
    .replace(/(\d)\s*Mpc\b/g,"$1 megaparsecs").replace(/(\d)\s*kpc\b/g,"$1 kiloparsecs").replace(/(\d)\s*pc\b/g,"$1 parsecs").replace(/(\d)\s*Gyr\b/g,"$1 billion years").replace(/(\d)\s*Myr\b/g,"$1 million years")
    .replace(/(\d)\s*mas\b/g,"$1 milliarcseconds").replace(/(\d)\s*″/g,"$1 arcseconds").replace(/(\d)\s*′/g,"$1 arcminutes").replace(/(\d)\s*K\b/g,"$1 kelvin").replace(/(\d)\s*M☉/g,"$1 solar masses").replace(/M☉/g,"solar masses")
    .replace(/\b1 h\b/g,"1 hour").replace(/(\d) h\b/g,"$1 hours").replace(/\b1 min\b/g,"1 minute").replace(/(\d) min\b/g,"$1 minutes").replace(/(\d) s\b/g,"$1 seconds").replace(/(\d)σ/g,"$1 sigma").replace(/Ω/g," omega ").replace(/Λ/g," lambda ").replace(/λ/g," lambda ")
    .replace(/\s=\s/g," equals ").replace(/\s?\(([a-d])\)\s/g,", $1: ").replace(/\bUTC\b/g,"U T C").replace(/\s+([,.;:!?])/g,"$1").replace(/([?.!:]),/g,"$1").replace(/\s+/g," ").trim();
  const chunks=t=>{const out=[];let cur="";for(const p of ear(t).replace(/([.!?])\s+(?=[A-Z"'(“])/g,"$1\u0001").split("\u0001")){if(cur&&cur.length+p.length>200){out.push(cur);cur=p;}else cur=cur?cur+" "+p:p;}if(cur)out.push(cur);return out;};
  /* one passage as an utterance in the chosen voice; plain voices are slowed a little */
  const say=(p,rate)=>{const v=voice||pick(),u=new SpeechSynthesisUtterance(p);if(v){u.voice=v;u.lang=v.lang;}else u.lang="en-US";
    const nat=v&&/Natural|Neural|Premium|Enhanced|Siri|Google/i.test(v.name);u.rate=(nat?.94:.88)*(rate||1);u.pitch=nat?1:1.06;   // unhurried and gentle; recorded-quality voices keep their own pitch
    u.volume=1;return u;};
  /* recorded voice (the user's choice, 2026-12-23): fixed passages are read from recordings made in advance with Kokoro-82M (voice
     af_heart, a warm young American woman), one MP3 per passage in audio/, named by a hash of the passage as heard; tools/voice_record.py
     makes them. A passage with no recording (changed text, live numbers) falls back to the device's voice above. Bump REC when the voice
     or its settings change, so every passage is recorded again. */
  const REC="heart-0.92",AU=new URL("audio/",(document.currentScript&&document.currentScript.src)||location.href).href;
  const hk=x=>{const s=REC+"|"+x;let h1=0xdeadbeef,h2=0x41c6ce57;for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);h1=Math.imul(h1^c,2654435761);h2=Math.imul(h2^c,1597334677);}   // cyrb53
    h1=Math.imul(h1^(h1>>>16),2246822507)^Math.imul(h2^(h2>>>13),3266489909);h2=Math.imul(h2^(h2>>>16),2246822507)^Math.imul(h1^(h1>>>13),3266489909);
    return(4294967296*(2097151&h2)+(h1>>>0)).toString(36);};
  const key=t=>hk(ear(t)),clip=t=>AU+key(t)+".mp3",clipKey=k=>AU+k+".mp3";
  /* the explorer's Play is recorded a sentence at a time, so captions put together from parts ("Yes. " + the answer, the light-year note,
     the shuffled options, live numbers over a range of dates and ages) are all in the same voice */
  const parts=t=>ear(t).replace(/([.!?])\s+(?=[A-Z"'(“])/g,"$1\u0001").split("\u0001").map(x=>x.trim()).filter(x=>/[A-Za-z0-9]/.test(x)).map(x=>({text:x,key:hk(x)}));
  let recP=null;const recorded=()=>recP||(recP=fetch(AU+"keys.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw 0;return r.json();}).then(a=>new Set(Array.isArray(a)?a:[])).catch(()=>{recP=null;const s=new Set();s.failed=true;return s;}));   // the keys recorded, fetched once; after a failure, again at the next call
  const QUIET="data:audio/wav;base64,UklGRrQBAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YZABAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICA";   // a moment of silence, to start a player inside a press (iPhones)
  window.CosmosVoice={QUIET,ear,chunks,say,score,english,key,clip,clipKey,parts,recorded,REC,get voice(){return voice||pick();}};
})();
