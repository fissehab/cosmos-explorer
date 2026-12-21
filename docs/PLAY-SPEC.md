# Cosmos explorer: the "Play" build spec (adjudicated)

Author: the adjudicator (sixth senior), after two rounds from five panellists. Written against `index.html` at 837 lines; the line numbers below refer to that version.

**As built (2026-12-21), differences from this spec:**
- The jump row is labelled "A 30 cm Earth jump here".
- Next and Back are inert (`aria-disabled`) while the engine is still moving to a step, so a click can't skip a step mid-climb.
- The correct guess choice keeps full colour (`.ok`).
- `#play=bday` is ignored in links, because the age never travels in a URL.
Target: ONE engineer, ONE file (`index.html`), about **480 new lines** in total including copy, plus about 30 lines of fixes in section 5.

## 0. Hook audit: what exists and what does not

Line numbers are for the current `index.html` (837 lines). Re-grep before editing.

| Hook | Where | Notes |
|---|---|---|
| `say(t)` | 209 | Writes `#sr` (role=status). |
| State `simMs, rate, compressed, sel, cmp, cardOpen, moreOpen` / `level, focus, dist, az, el, fly, beam` | 302-303 | |
| `compute(ms)` | 319-333 | Moon uses `moonPos` (line 312), so it already has real latitude. |
| Moon ring geometry | 369-370 | Built once from `b.orbPlane` = ecliptic basis (`eclPlane:1`, line 250), so it is **flat**. |
| Per-frame ring placement | 589 | `b.orbLine.position/scale/visible` |
| `fmtDist`, `fmtLight` | 416-418 | `fmtYears`, `fmtLy` at 605-607 (function declarations, hoisted) |
| `rowsFor(b)` | 423-432 | |
| `liveKey(b)`, `liveRows(b)` | 433-439 | |
| `renderCard()` | 443-460 | Beam card 444-447; key rows 452-453; "More" 455-456 |
| `wireToggle()` | 461-462 | Called by BOTH card renderers, so use it as the single card hook. |
| `updateLive()` | 470-473 | Every 500 ms from `step()` (line 595) |
| `buildNav()` | 476-484 | `add()` click handler at 476 |
| `select(id,over)` | 486-489 | Fly `dur:2.2`; calls `goLevel(1,"jump")` itself when needed |
| `startBeam()` / `stopBeam(quiet)` | 490-495 | `stopBeam(true)` does NOT reset `sel` (it stays the beam object). |
| Pointer, `pick`, wheel, `zoom(k)` | 500-515 | |
| keydown (Esc, `/`, `+`/`-`, arrows) | 516-518 | |
| `railSync()` | 524-525 | |
| `openPop`, `closePops`, `togglePop` | 528-532 | Hard-code `pSearch`/`pView`. Must be generalised. |
| `runSearch()` result click | 540 | |
| `#scale` click (True scale toggle) | 543-544 | Inline handler. Will be refactored into `setCompressed(v)`. |
| `RATES`, `rateIdx`, `paused`, `setRate()` | 547-550 | |
| `toast(t)`, `hideToast()` | 564-565 | Toast hides on any pointerdown/wheel/keydown (558), so it can't carry captions. |
| `HEAD` | 559-560 | Shown by `goLevel` via `toast` (813) |
| `step(now)`, fly animation | 577-598; fly 580-582 | Swoop term `sep*.9*Math.sin(Math.PI*s)` ignores reduced motion. |
| Date readout | 592-593 | ISO format |
| `addObj`, `ringSet` | 609, 614-618 | `ringSet` returns a Group of 3 great circles (a sphere outline). |
| L2 named stars | `buildStars` 632-650 (`addObj` at 642, TRAPPIST-1 at 648) | Objects carry `name, p, rows, how, unk, tag, group`. **They have NO `d` or `m` field**; distance appears only as a formatted string in `rows[0]`. The spec adds `d` and `m` (see F7). |
| L2 radio ring / labels | 653-655 | Zone labels have prio 6, so they are hidden in Key label mode. Captions refer to the ring, not its label. |
| L3 `Sagittarius A* (the centre)` | 684 | Synchronous |
| L4 `Andromeda (M31)` | 701 (inside `buildGroup4`) | **Asynchronous**: created after `catalog.json` loads |
| L5 `Coma cluster` | 741 | Synchronous |
| L6 home, `build6`, `L6.cm` | 775, 787-801 | Synchronous |
| `deepSelect(o,jump,quiet)` | 805-807 | Fly `dur:2`; uses `deep[level]`, so the level must match first. |
| `goLevel(n,dir)` | 808-815 | `dir` "up"/"down"/"jump". Calls `toast(HEAD[n])`. |
| `renderDeepCard()` | 816-821 | |
| Catalogue loader | 823-829 | `pending=3; done()`. **There is NO `ready` promise today**; the spec adds one. Named L2 stars arrive only after `stars.json` (the last two `done()` calls). |
| `window.__cosmos` | 833 | |
| `deep[n].objs`, `deep[n].home` | 608-609 | Zone objects (`zone:1`) have **no `tag`**. Never `deepSelect` a zone: `renderDeepCard` would throw on `o.tag[0]`. |

---

## 1. Rulings

| # | Contested point | Ruling | Reason (one line) |
|---|---|---|---|
| R1 | Missions or a "Found it" list in v1 (P1 and P3 for; P2, P4 and P5 silent) | **IN**: 6 "Find it" missions on the shared engine. The list shows ticks only: no counts, stamps, badges or "3/6". | It's the only self-directed, active play for younger users; it costs about 40 lines on the engine, and every fact is already in the data. |
| R2 | P2's six investigations | **OUT as a lesson format. IN as 4 "Guess first" sequences**: Sunlight, Jupiter, Seasons, Message to Mars. Seasons and Mars are P2's own two picks. | Same engine and same copy rules. More lessons become pure data in v2. |
| R3 | Deep links | **IN, minimal**: read the hash on load, plus "Copy a link to this view" and a `play=` parameter. **No** live hash sync. | That covers the classroom use for about 30 lines, with no history noise and no per-event URL writes. |
| R4 | Go to date | **IN**: the date readout becomes a button that opens a native date picker (1800-2050). | The Seasons guess and teachers need it; about 14 lines. |
| R5 | Auto-advance | **OUT.** Next-driven only; nothing advances on a timer. | WCAG timing rules. It also makes "dragging pauses it" automatically true. |
| R6 | Read aloud | **IN**: a toggle in the caption bar, plus a Read button in the card. Off by default. | Four of the five panelists voted for it; it's the hands-free route for pre-readers. |
| R7 | "Next birthday on Mars" and go to that date | **OUT of v1.** Ask for age only (whole years). Show your age in that world's years, and a jump height. | A next birthday needs a full date of birth, which breaks the agreed "age as a number, no DOB" privacy rule. |
| R8 | Weight vs jump | **Jump height only**, as agreed. Giant planets: "No ground to stand on". | Body image and privacy. |
| R9 | Kid / Explorer / Expert corpus | **OUT**, as agreed. | We can't maintain a parallel corpus for 300+ objects. |
| R10 | Comfort "mode" toggle | **No mode.** Instead, defaults everyone gets: reduced motion gives a calm 0.6 s fly with no swoop; − / + zoom buttons; focus moves to the card after a list pick; `lang`; 44 px targets for new controls on touch. | Better defaults beat a settings screen. |
| R11 | Prev/Next object stepping in the card header (P4) | **v2.** | The card header is already crowded at 300 px. The zoom buttons fix the real blocker (pinch). |
| R12 | Light-birthday ring | **IN**, as one transient gold sphere outline (via `ringSet`). It exists only while the birthday activity is open. | It's the agreed exception to "no on-scene additions". |
| R13 | How a tour ends | **✕ or Esc** restores everything: level, selection, camera, card, time, scale. **"Finish"** on the last step keeps the camera where it is, restores time and scale, and removes temporary objects. | Exiting midway should undo; finishing at the edge of the universe should let you stay and look. |
| R14 | Card during activities on phones | On phones (≤ 760 px) activity moves keep the card **closed** unless a step sets `card:true`. Desktop opens it as usual. | Card sheet + time pill + caption leaves no scene on a phone. |
| R15 | "Light-year" defined at first use | The engine adds a small definition line the first time any caption in the session says "light-year". The tour states it explicitly at its first light-year stop. | One rule covers the tour, missions and the birthday. |
| R16 | Order of guess choices | Shuffled each time it is shown. | Otherwise the answer is always the middle choice, and children learn the pattern. |
| R17 | Wrong-answer copy | "Not quite. Look." followed by the same reveal. Correct gets "Yes." Skipping ("Just show me") gets the reveal alone. Never "Wrong". | Agreed panel tone. |
| R18 | Travel times | Level-1 cards get 4 rows (walk, car, airliner, Voyager speed). Level 2 and 3 cards get one row (Voyager speed). **None at level 4 and beyond.** | Beyond our galaxy's neighbourhood, cosmic expansion makes "at Voyager's speed" meaningless or false. |
| R19 | Plain-word provenance tags | **v2** copy pass. | It's a text audit of every object, not a feature; current tags are mostly plain already. |
| R20 | Coma stop in the tour (P3's optional stop) | **IN.** | It's the only level-5 stop, and it carries the dark-matter idea in one plain sentence. |
| R21 | Missions and camera restore | Missions save and restore nothing. They never move the camera except through "Show me", which the user asked for. | The user explored on their own; yanking the camera back would be hostile. |
| R22 | Investigations' hash `#lesson=` | Folded into `#play=<key>`. | One parameter. |

---

## 2. v1 feature list (build in this order)

### Shared foundations (build first)

**F0.1 One flag, one motion query.** At line 209, replace the `say` definition with:
```js
const RM=matchMedia("(prefers-reduced-motion: reduce)");
let driving=false;                       // true while the play engine itself moves the camera
const say=t=>{if(driving)return;const e=$("#sr");if(e)e.textContent=t;};
```
In `goLevel` (line 813), change `toast(HEAD[n])` to `if(!driving)toast(HEAD[n])`. Reuse `RM` at line 814 instead of the inline `matchMedia`.

**F0.2 `ready` promise.** Declare it in the play section, which is inserted **between line 821 (end of `renderDeepCard`) and line 823 (catalogues)**:
```js
let readyRes;const ready=new Promise(r=>readyRes=r);
```
In the catalogue IIFE (line 824), change `done` so that `if(--pending===0){...;readyRes();}`. In the `.catch` (line 829), also call `readyRes()` so activities never hang. `resolve()` then returns null, and `goTo` falls back to the level's home.

**F0.3 Storage.** Use one key, `cosmos.v1`, wrapped in try/catch:
```js
const store=(()=>{try{return JSON.parse(localStorage.getItem("cosmos.v1"))||{};}catch(e){return{};}})();
const save=()=>{try{localStorage.setItem("cosmos.v1",JSON.stringify(store));}catch(e){}};
```
Fields: `age` (integer 0-3000, or absent), `found` (array of mission keys), `say` (boolean). The age is **never** put in the URL and never sent anywhere.

**F0.4 Generalise popovers** (lines 528-533):
- `openPop`: also check `!$("#pPlay").hidden`.
- `closePops`: loop over `["pSearch","pView","pPlay"]` and reset `aria-expanded` on `#bSearch`, `#bView` and `#bPlay`.
- `togglePop`: the button is `$("#b"+id.slice(1))`, so `pPlay` maps to `bPlay`. If `show&&id==="pPlay"`, call `renderPlay()`.

**F0.5 `setCompressed(v)`.** Move the body of the `#scale` handler (543-544) into `function setCompressed(v){compressed=v; ...same body...}`. The handler becomes `$("#scale").onclick=()=>setCompressed(!compressed);`. Inside it, guard the camera reset (`focus=..., fly=null, dist=...`) with `if(level===1)`. That way the engine can restore the scale while at levels 2-6 without wrecking the deep camera.

**F0.6 Pick hook.** At the end of `select()` (after `say`, line 489) add `onPick(b);`. At the end of `deepSelect()` (line 807) add `if(!quiet)onPick(o);`. `onPick` is a function declaration in the play section, so it is hoisted.

**F0.7 Speech helpers** (play section):
```js
const hush=()=>{if(window.speechSynthesis)speechSynthesis.cancel();};
function speakNow(t,end){if(!window.speechSynthesis)return;hush();const u=new SpeechSynthesisUtterance(t.replace(/<[^>]+>/g," "));
  u.lang="en-GB";u.rate=.95;const v=speechSynthesis.getVoices().find(v=>/^en/i.test(v.lang)&&v.localService);if(v)u.voice=v;if(end)u.onend=u.onerror=end;speechSynthesis.speak(u);}
const speak=t=>{if(store.say)speakNow(t);};
```
Call `hush()` at the start of `select`, `deepSelect` and `goLevel`, and in the card ✕ handler inside `wireToggle`.

---

### F1. Caption bar and step engine (about 115 lines JS, 16 lines CSS)

**Placement and DOM.** Insert after `<div id="sr" ...>` (line 156):
```html
<section id="cap" hidden aria-label="Guide">
  <p id="capT" aria-live="polite"></p>
  <div id="capAsk" role="group" hidden></div>
  <div class="row">
    <button id="capBack">Back</button><button id="capNext">Next</button><button id="capShow" hidden>Show me</button>
    <span id="capN"></span><span class="sp"></span>
    <button id="capSay" aria-pressed="false" aria-label="Read captions aloud" title="Read captions aloud"><!-- speaker SVG --></button>
    <button id="capX" aria-label="Exit">✕</button>
  </div>
</section>
```
Speaker SVG, used for both `#capSay` and `#cardSay`:
`<svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true" style="vertical-align:-2px"><path d="M2 6h3l4-3v10l-4-3H2z" fill="currentColor"/><path d="M11 5.5a3.5 3.5 0 0 1 0 5M12.5 3.5a6 6 0 0 1 0 9" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>`

**CSS.** Add before `.vh` (line 103):
```css
#cap{position:fixed;z-index:6;left:var(--sl);right:calc(var(--sr) + 316px);bottom:calc(var(--sb) + 64px);margin:0 auto;max-width:520px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 14px;backdrop-filter:blur(6px);font:500 16px/1.45 var(--display)}
#capT{margin:0;text-wrap:pretty} #capT small{display:block;margin-top:4px;font:13px/1.4 var(--text);color:var(--dim)}
#capAsk{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px} #capAsk button{flex:1 1 auto}
#capN{font:11px var(--mono);color:var(--dim)}
button:disabled{opacity:.45;cursor:default}
.pl{display:block;width:100%;text-align:left;margin:1px 0;background:transparent;border-color:transparent} .pl:hover{background:#151828} .pl small{display:block;color:var(--dim);font-size:11px}
#pPlay p{margin:4px 0;font-size:12px}
#cardSay{float:right;padding:2px 8px;line-height:1.2;margin-right:6px}
#zoomer{pointer-events:auto;display:flex;gap:4px} #zoomer button{width:36px;height:34px;padding:0;font-size:18px;background:var(--panel)}
@media (pointer:coarse){#cap button,#zoomer button,.pl,#pPlay input{min-height:44px} #cap button,#zoomer button{min-width:44px}}
```
Inside `@media (max-width:760px)` add: `#cap{left:8px;right:8px;bottom:calc(var(--sheet) + var(--sb) + 96px);font-size:15px}`.

**Behaviour.** The engine is fully specified in section 3.

**Accessibility.**
- `#capT` is `aria-live="polite"`. While the engine drives, `say` is silenced, so each step makes one announcement.
- On start, focus `#capNext`, or the first choice for a guess. After a choice, focus `#capNext`. On exit, focus `#bPlay`.
- Every control is a real `<button>`. Nothing runs on a timer.
- Hide `#capSay` when `!window.speechSynthesis`.

**State restored on exit.** See section 3, "Exit".

---

### F2. "Play" button and popover (about 35 lines including DOM)

**DOM.** In `#tools` (line 133), insert first:
`<button id="bPlay" aria-expanded="false" aria-controls="pPlay">Play</button>`
The word "Play" stays visible on phones (no icon, no `.lbl`).

After `#pView` (line 146):
```html
<div id="pPlay" class="pop" hidden>
  <h3>Tour</h3>
  <button class="pl" data-play="tour">Journey out<small>About 4 minutes, from Earth to the edge of what we can see</small></button>
  <h3>Guess first</h3>
  <button class="pl" data-play="g-sun">How fast is sunlight?</button>
  <button class="pl" data-play="g-jup">How big is Jupiter?</button>
  <button class="pl" data-play="g-sea">Why do we have seasons?</button>
  <button class="pl" data-play="g-mars">A message to Mars</button>
  <h3>Find it</h3>
  <div id="finds"></div>
  <button class="pl dim" id="findReset" hidden>Start the list again</button>
  <h3>About you</h3>
  <div class="row"><label for="age">Your age</label><input id="age" type="number" min="0" max="3000" step="1" inputmode="numeric" placeholder="10" style="width:6em;cursor:text"><button id="bBday" disabled>Light-birthday star</button></div>
  <p class="dim">Adds "You here" to planet cards. Your age stays on this device and is never sent anywhere. Clear the box to forget it.</p>
  <h3>Share</h3>
  <button class="pl" id="bLink">Copy a link to this view</button>
  <input id="linkOut" readonly hidden aria-label="Link to this view" style="width:100%;cursor:text">
</div>
```

**Wiring.**
- `$("#bPlay").onclick=()=>togglePop("pPlay")`.
- `#pPlay [data-play]`: `onclick=()=>playStart(btn.dataset.play)`.
- `renderPlay()`:
  - fills `#finds` with one `<button class="pl" data-find="i"><span aria-hidden="true">✓ or ○</span> {label}<span class="vh">, found</span></button>` per mission (the `.vh` span only when found); click calls `playStart("find:"+i)`;
  - sets `#findReset.hidden=!(store.found||[]).length`;
  - sets `#age.value=store.age??""`;
  - sets `#bBday.disabled=store.age==null`.
- `#age` `oninput`: `const v=this.value.trim(),n=Math.round(+v);if(v===""||!isFinite(n)||n<0||n>3000)delete store.age;else store.age=n;save();$("#bBday").disabled=store.age==null;if(cardOpen&&level===1)renderCard();`
- `#bBday` `onclick`: `async()=>{await ready;playStart("bday");}`
- `#findReset` `onclick`: `store.found=[];save();renderPlay();`
- `#bLink`: see F9.

**Accessibility.**
- The popover gets the existing Esc and outside-tap close behaviour through `closePops`.
- The age `<label for>` is explicit.
- Tick state is spoken through the `.vh` ", found" suffix; the ✓/○ glyphs are `aria-hidden`.

---

### F3. Journey out tour (about 32 lines of data)

`ACT.tour={kind:"tour",steps:()=>TOUR}`. There are 13 stops; see section 4.1 for the exact data and copy.

- It forces true scale and real-time rate for its duration. Both are restored on ✕ and on Finish.
- Stops 5, 8, 10, 11 and 12 each cross one level up. They use the climb animation (section 3) unless reduced motion is on.
- Stops 3 and 10 are guesses.

---

### F4. Guess first: 4 sequences (about 34 lines)

Keys: `g-sun` (1 step), `g-jup` (2 steps), `g-sea` (4 steps), `g-mars` (2 steps). See section 4.2.

They force true scale and real-time rate, except `g-sea`, which pauses time at set dates. Everything is restored on exit.

---

### F5. Find it: 6 missions (about 40 lines)

Data: the `FIND` array in section 4.3.

1. `playStart("find:i")` shows the prompt. Buttons: **Show me**, **✕**. Back, Next and the step counter are hidden.
2. The user explores freely, on any level, by any means: tap, label, Search, nav list. Each pick reaches `onPick(o)`.
3. Checks:
   - If `M.ok(o)`, run `found(o)`.
   - Else if `M.near(o)`, the caption becomes "Not this one. Keep looking." with the prompt repeated as a `<small>` line.
   - Otherwise nothing happens.
4. `found(o)`:
   - add `M.k` to `store.found` and `save()`;
   - call `say("")` so the select announcement doesn't compete with the caption;
   - the caption becomes `M.reveal(o)`;
   - `#capShow` hides, and `#capNext` shows with the label "Next mission".
5. **Show me**: `const ref=val(M.show),tok=++P.tok; await goTo(ref,{card:true},tok); if(tok===P.tok)found(resolve(ref));`. `M.show` may be a string or a function.
6. **Next mission** moves to the next unfound mission after the current one, wrapping around. If none are left, the caption reads "You found them all. Try the Journey out tour next." and only ✕ remains.
7. Exit restores nothing (R21).

---

### F6. About you: age, "You here" rows, "Getting there" rows (about 36 lines)

**`yearDays(b)`** parses the app's own `year` string, so it always agrees with the card's "One orbit of the Sun" row:
```js
function yearDays(b){const m=b&&b.year&&/([\d,.]+)\s*(day|year)/.exec(b.year);return m?parseFloat(m[1].replace(/,/g,""))*(m[2]==="day"?1:365.25):0;}
```

**`youRows(b)`** returns `[]` unless `store.age!=null && b.r && b.kind!=="star"`. The host is `b.parent ? byId[b.parent] : b`, because a moon circles the Sun with its planet. Exact formats are in section 4.5.

In `renderCard`, at line 453 after the key `dl` and `<div id="live"></div>`, insert:
`(you.length?'<h3>You here</h3>'+dlHtml(you)+'<p class="dim" style="font-size:12px">'+YOU_NOTE+'</p>':'')`

**`travelRows(b)`** (level 1). Distance:
- the Earth card uses the distance to the Sun;
- every other card uses `V.len(V.sub(b.pos, byId.earth.pos))`.

Durations: `dur=s=>s<172800?fmtLight(s):fmtYears(s/31557600)`. Speeds: 5 km/h, 100 km/h, 900 km/h, and `vVoy()` km/s, where `const vVoy=()=>byId.voyager1.craft.v*AU_KM/31557600;` (16.9 km/s, taken from the app's own tracking data).

In "More" (line 455), after `<div id="liveMore"></div>`, insert:
`'<h3>'+(b.id==="earth"?"Getting to the Sun":"Getting there from Earth")+'</h3><div id="travel"></div><p class="dim" style="font-size:12px">'+TRAVEL_NOTE+'</p>'`
Skip this for the beam card, which has its own branch.

In `updateLive` (line 470), add: `const tv=$("#travel");if(tv&&sel.pos)tv.innerHTML=dlHtml(travelRows(sel));`

**Deep cards** (`renderDeepCard`, line 817). Use `rr=(o.rows||[]).concat(deepTravel(o))`. `deepTravel(o)` returns `[["At Voyager 1's speed", fmtYears(ly*299792.458/vVoy())]]` only when `(level===2||level===3)&&o!==L.home&&!o.zone`, with `ly=V.len(o.p)*L.unitLy`. The row lands in "More", because only `rr.slice(0,2)` is shown in the key area. Do not mutate `o.rows`.

**Accessibility.** These are plain `dl` rows, as today. The note paragraphs are normal text.

---

### F7. Light-birthday star (about 48 lines)

**Data change in `buildStars`** (line 642): add `d:s.d, m:s.m` to the `addObj` literal. For TRAPPIST-1 (line 648), add `d:40.66`. Fallback anywhere: `o.d ?? V.len(o.p)`.

**`birthday(A)`** is pure: no UI, and safe to call from tests.
```js
function birthday(A){const S=deep[2].objs.filter(o=>!o.zone&&o!==L2.home).map(o=>({o,d:o.d??V.len(o.p),vis:o.m!=null&&o.m<6})).sort((a,b)=>a.d-b.d);
  if(!S.length)return null;const tol=Math.max(1,A*.05),near=S.filter(s=>Math.abs(s.d-A)<=tol);let r;
  if(A<S[0].d)r={kind:"under",star:S[0]};
  else if(near.length){const pool=near.some(s=>s.vis)?near.filter(s=>s.vis):near;r={kind:"hit",star:pool.reduce((a,b)=>Math.abs(b.d-A)<Math.abs(a.d-A)?b:a)};}
  else if(A>S[S.length-1].d)r={kind:"beyond",star:S[S.length-1]};
  else r={kind:"gap",prev:S.filter(s=>s.d<A).pop(),star:S.find(s=>s.d>A)};
  r.A=A;r.d=r.star.d;r.name=r.star.o.name;r.far=A>300;r.caps=bdayCaps(r);return r;}
```
The rule is: within ±max(1 ly, 5%), prefer a star visible to the eye (magnitude < 6) that is closest in distance; otherwise take the closest star.

Expected results with the current catalogue:

| Age | Result |
|---|---|
| 0, 4 | under → Proxima Centauri (wait 4.23 y, and 0.23 y ≈ 3 months) |
| 8, 9 | Sirius |
| 10 | Epsilon Eridani |
| 12 | Tau Ceti |
| 17 | Altair |
| 20 | gap, Altair → Vega (passed 3 y ago, reaches in 5 y) |
| 25 | Vega |
| 30 | gap, Fomalhaut → Pollux |
| 40 | TRAPPIST-1 |
| 42 | Capella |
| 50 | Castor |
| 66 | Hamal |
| 500 | Betelgeuse (far note) |
| 2500 | beyond (last named star is Arneb) |

**Activity** `ACT.bday={kind:"bday",steps:()=>bdaySteps(store.age)}`. Two steps:
1. `{go:"2:home", dist:Math.max(8,A*3.2), fx:()=>bdayRing(A), cap:r.caps[0]}`
   - `bdayRing(A)`: if `A>=1`, then `P.ring=ringSet(L2,[0,0,0],A,0xf2c66a,.6,false)`.
   - Below 1 there is no ring (it would be dishonestly small or invisible).
2. The second step depends on the result:
   - hit or gap: `{go:"2:"+r.name, dist:Math.min(5400,Math.max(6,A*5)), cap:r.caps[1]}`
   - under: `{go:"2:"+r.name, dist:14, cap:r.caps[1]}` (this is Proxima Centauri)
   - beyond: `{go:"2:home", dist:5400, cap:r.caps[1]}`

**Camera geometry.** In step 1 the camera is centred on the Sun at 3.2 × radius, so the whole sphere is in view (the half-height at fov 45° is 1.33 A). In step 2 it is centred on the star at 5 × A; the ring reaches at most 2 A from the star, and the half-height is 2.07 A.

**Exit.** `L2.root.remove(P.ring); clearGroup(P.ring); P.ring=null` on every exit path, including Finish.

**Accessibility.** The captions carry everything; the ring is decorative. The age field works with the keyboard.

---

### F8. Read aloud (about 22 lines)

- **`#capSay`**: toggles `store.say`, then `save()` and sets `aria-pressed`. Turning it on speaks the current caption; turning it off calls `hush()`. The initial state comes from `store.say`. Every caption render calls `speak(text)`.
- **Card button.** In `wireToggle` (line 461), after the ✕ wiring:
```js
if(window.speechSynthesis){const t=$("#cardToggle"),b=document.createElement("button");b.id="cardSay";b.innerHTML=SPK_SVG;b.setAttribute("aria-label","Read this card aloud");b.setAttribute("aria-pressed","false");t.after(b);
  b.onclick=()=>{if(speechSynthesis.speaking){hush();b.setAttribute("aria-pressed","false");return;}b.setAttribute("aria-pressed","true");speakNow(cardText(),()=>b.setAttribute("aria-pressed","false"));};}
```
- `cardText()` reads the `#card` h2, the `.kind` line, the first `dl` (each pair as "dt: dd."), and the "You here" `dl` if present.
- Speech is cancelled on card close, select, deepSelect, goLevel and activity exit (F0.7).

---

### F9. Deep links and "Copy a link" (about 30 lines)

```js
function linkHere(){const q=new URLSearchParams();q.set("l",level);const o=level===1?(sel===beam||!sel.id?byId.sun:sel):sel;
  if(level===1){q.set("o",o.id);q.set("t",new Date(simMs).toISOString().slice(0,16));if(compressed)q.set("s","e");}
  else if(o!==deep[level].home)q.set("o",o.name);
  return location.origin+location.pathname+"#"+q;}
function applyHash(){const q=new URLSearchParams(location.hash.slice(1)),l=+q.get("l")||1,o=q.get("o"),pl=q.get("play"),t=Date.parse((q.get("t")||"")+"Z");
  if(pl&&(ACT[pl]||/^find:\d$/.test(pl)))return playStart(pl);
  if(l===1){if(isFinite(t)){simMs=t;compute(simMs);buildOrbits();}if(q.get("s")==="e"&&!compressed)setCompressed(true);if(o&&byId[o]&&KIND[byId[o].kind])select(o);}
  else if(l>=2&&l<=6){goLevel(l,"jump");const x=o&&resolve(l+":"+o);if(x)deepSelect(x,true);}}
```
**Startup** (after line 832): `if(location.hash.length>1){const q=new URLSearchParams(location.hash.slice(1));(+q.get("l")>1)?ready.then(applyHash):applyHash();}`

**Copy button:**
```js
$("#bLink").onclick=()=>{const u=linkHere();(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(()=>{toast("Link copied");say("Link copied");},()=>{const i=$("#linkOut");i.value=u;i.hidden=false;i.select();});};
```
The URL never contains the age, the found list or the speech setting.

---

### F10. Go to date (about 14 lines)

**DOM.** Replace line 151 `<span id="date" ...>` with:
`<button id="date" aria-describedby="dateHint" title="Date shown (UTC). Choose a date"></button><span id="dateHint" class="vh">Choose a date</span><input id="dateIn" type="date" class="vh" tabindex="-1" min="1800-01-01" max="2050-12-31" aria-label="Go to date">`

**CSS.** Add `#time #date{padding:0 2px;border:0;background:none;font:500 12px var(--mono);color:var(--sun)} #time #date.warn{color:var(--radar)}`. Two ids are needed to beat `#time button`.

**JS:**
```js
$("#date").onclick=()=>{const i=$("#dateIn");i.value=new Date(simMs).toISOString().slice(0,10);try{i.showPicker();}catch(e){i.classList.remove("vh");i.tabIndex=0;i.focus();}};
$("#dateIn").onchange=e=>{const v=e.target.value;if(!v)return;const[y,m,d]=v.split("-").map(Number);simMs=Date.UTC(y,m-1,d,12);compute(simMs);buildOrbits();say("Date set to "+DF.format(new Date(simMs))+" UTC");};
$("#dateIn").onblur=e=>{e.target.classList.add("vh");e.target.tabIndex=-1;};
```
The time rate is left unchanged. The 1800-2050 limits keep users inside the valid ephemeris range.

---

## 3. The step engine

### Data format

```js
// A step. All fields are optional except one of cap/ask.
{ go:"n:key",            // camera target: "1:<B id>" | "n:home" | "n:<exact name or name prefix>" (levels 2-6)
  dist:Number,           // camera distance in that level's units (AU; ly; kly; Mly; Mly; Gly). Omit for the default framing.
  card:true,             // open the card even on phones
  at:[month0, day],      // set the date to this UTC day (12:00) of the current sim year, pause time, set P.timeTouched
  fx:()=>{},             // side effect after arriving (e.g. bdayRing)
  cap:String|()=>String, // caption; functions are evaluated on arrival, so numbers are live
  ask:{ q:String|()=>String, opts:()=>[a,b,c], ok:()=>Number /*index into opts*/, reveal:()=>String, then:()=>{} },
  act:{ label:String, fn:()=>{} } }  // one optional extra button shown with the caption (or after the reveal)
```
Activities registry:
```js
const ACT={tour:{kind:"tour",steps:()=>TOUR}, "g-sun":{kind:"guess",steps:()=>[G_SUN]}, "g-jup":{kind:"guess",steps:()=>G_JUP},
  "g-sea":{kind:"guess",steps:()=>G_SEA}, "g-mars":{kind:"guess",steps:()=>G_MARS}, bday:{kind:"bday",steps:()=>bdaySteps(store.age)}};
// Missions are not steps; "find:i" is handled in playStart.
```

### State

```js
const P={on:false,kind:null,key:null,seq:null,i:0,tok:0,saved:null,timeTouched:false,m:-1,found:false,ring:null,ask:null};
let lyDone=false;   // session only
```

### API

```js
function resolve(ref){const n=+ref[0],k=ref.slice(2);if(n===1)return byId[k]||null;const L=deep[n];
  return k==="home"?L.home:L.objs.find(o=>!o.zone&&(o.name===k||o.name.startsWith(k)))||null;}
const flyDone=()=>new Promise(r=>{const f=()=>fly?requestAnimationFrame(f):r();requestAnimationFrame(f);});

async function goTo(ref,o,tok){o=o||{};const n=+ref[0];
  if(n>1&&!resolve(ref))await ready;                 // async deep objects (Andromeda, named stars)
  if(tok!==P.tok)return;
  if(n===level+1&&!RM.matches){                      // CLIMB: zoom out to this level's edge first
    const L=level===1?null:deep[level];sel=L?L.home:byId.sun;cardOpen=false;$("#card").hidden=true;
    fly={from:focus.slice(),fromDist:dist,to:sel,toDist:L?L.max*.95:2900,t:0,dur:2.4};
    await flyDone();if(tok!==P.tok)return;}
  driving=true;
  try{ if(n===1)select(ref.slice(2),o.dist);
       else{ if(level!==n)goLevel(n,(n===level+1&&!RM.matches)?"up":"jump");
             const t=resolve(ref)||deep[n].home;deepSelect(t,RM.matches);
             if(o.dist){if(fly)fly.toDist=o.dist;else dist=o.dist;} } }
  finally{driving=false;}
  if(innerWidth<=760&&!o.card){cardOpen=false;$("#card").hidden=true;}}
```

**`playStart(key)`:**
1. `if(P.on)playExit();` then `closePops();`
2. `if(beam){stopBeam(true);sel=byId.earth;}` This is needed because `stopBeam(true)` leaves `sel` pointing at the dead beam.
3. If the key starts with `"find:"`:
   - `P={...on:true,kind:"find",m:+key.slice(5),found:false,saved:null}`
   - show `#cap`, then call `showFind()` and stop here.
4. Otherwise save `P.saved={level,sel,cardOpen,moreOpen,cmp,compressed,rateIdx,paused,simMs,wall:Date.now(),focus:focus.slice(),dist,az,el}`.
5. Then:
   - `P.seq=ACT[key].steps()`, and reset `P.i`, `P.timeTouched` and `P.kind`;
   - `if(compressed)setCompressed(false); rateIdx=4; paused=false; setRate();`
   - show `#cap` and call `show(0)`;
   - after the first render, focus `#capNext`, or the first choice for a guess.

**`show(i)`:**
1. `const s=P.seq[i]`. If it is missing, call `playExit(true)` (Finish).
2. `P.i=i; const tok=++P.tok; P.ask=null`.
3. `if(s.at)setDay(s.at)`.
4. `if(s.go)await goTo(s.go,s,tok)`, then `if(tok!==P.tok)return`.
5. `if(s.fx)s.fx()`.
6. If `s.ask`, call `askRender(s.ask)`; otherwise `capRender(val(s.cap), s.act)`. Here `val=x=>typeof x==="function"?x():x`.
7. Call `navRender()`.

During a climb, the previous caption stays up and Next stays active. Pressing Next or Back increments `tok`, which cancels the pending step cleanly; the new step's `select`/`deepSelect` replaces the fly.

**`capRender(text, act, small)`:**
1. If `text` contains "light-year" and `!lyDone`, set `lyDone=true`. Unless the text already contains "how far light travels", append `<small>`+LYDEF+`</small>`.
2. Append `small` (if given) as another `<small>`.
3. Set `#capT.innerHTML`. All strings are ours; star names come from our catalogue.
4. If `act` is given, add a button to `#capAsk` (unhide it) whose click runs `act.fn(); P.timeTouched=true;`.
5. Call `speak(plain text)`.

**`askRender(a)`:**
1. `opts=a.opts()`, `ok=a.ok()`, `order=shuffle([0,1,2])`.
2. `P.ask={opts,ok,order,done:false}`.
3. Caption = `val(a.q)`.
4. In `#capAsk` (unhidden), add 3 choice buttons in shuffled order with `data-i` set to the original index, plus a 4th button, "Just show me" (`data-i="-1"`). Set `role="group"` and `aria-label` = the question.
5. Hide `#capNext` until the guess is answered.

**`choose(j)`:**
1. `P.ask.done=true`. Disable all choice buttons and set `aria-pressed="true"` on the chosen one.
2. Append " ✓" to the text of the correct one.
3. Caption = `(j<0?"":j===ok?"Yes. ":"Not quite. Look. ")+a.reveal()`.
4. Run `a.then&&a.then()`, then show `s.act` if present.
5. Unhide `#capNext` and focus it.

**`navRender()`:**
- Tour, guess and bday:
  - `#capBack` is visible and disabled at i=0;
  - `#capNext` reads "Next", or "Finish" on the last step;
  - `#capN` shows `(i+1)+" of "+n`;
  - `#capShow` is hidden.
- Find:
  - `#capBack` and `#capN` are hidden;
  - `#capShow` is visible while not found;
  - `#capNext` is visible only after found, labelled "Next mission".

**Buttons:** `#capNext` → `P.kind==="find"?nextFind():show(P.i+1)`; `#capBack` → `show(P.i-1)`; `#capX` → `playExit()`; `#capShow` → `showMe()`.

**`setDay([m,d])`:** `const y=new Date(simMs).getUTCFullYear();simMs=Date.UTC(y,m,d,12);paused=true;setRate();compute(simMs);buildOrbits();P.timeTouched=true;`

**`onPick(o)`:** `if(!P.on||driving||P.kind!=="find"||P.found)return;` then apply the F5 logic.

### Crossing levels safely

- **Asynchronous objects.** `goTo` awaits `ready` whenever a level-2+ target isn't resolvable yet. This covers Andromeda, which is created in `buildGroup4` after `catalog.json`, and all named stars, created after `stars.json`. If loading failed, `ready` still resolves; `resolve` returns null and the level's home is used.
- **Climb.** Only for exactly one level up, and never under reduced motion:
  - set `sel` to the current level's centre object (the Sun, or `deep[level].home`), so that `step()` keeps focus on it after the fly;
  - hide the card, so `updateLive` doesn't write the Sun's rows into a stale card;
  - fly to 95% of the level's maximum distance (2,900 AU at level 1);
  - then `goLevel(n,"up")`, which sets `dist=L.min*1.04` and focus at the home;
  - then `deepSelect(target)`, which flies outward.
- **Other crossings.** Back, restore and two-level jumps use `goLevel(n,"jump")`. A level-1 target always goes through `select()`, which calls `goLevel(1,"jump")` itself.
- **Never** call `deepSelect` with `level!==target.deep`, and never `deepSelect` a zone object.
- **Silence while driving.** `driving=true` suppresses `say`, the `HEAD` toast in `goLevel`, and `onPick`.

### Dragging, zooming and picking during an activity

- Nothing advances on its own, so dragging, pinching or wheeling "pauses" by definition. The step's caption stays up until the user presses Next, Back or ✕.
- If the user zooms across a level or picks another object mid-tour, the caption stays. Next resumes the script: `goTo` handles whatever level the user is on.
- A drag during an engine fly only changes `az`/`el`. The fly keeps animating `focus` and `dist`, and `zoom()` during a fly only adjusts `fly.toDist` (existing behaviour, line 511).

### Exit

**`playExit(keep)`.** Here `keep=true` means Finish; ✕ and Esc mean `keep` is false.
```js
function playExit(keep){if(!P.on)return;const S=P.saved;P.tok++;P.on=false;hush();$("#cap").hidden=true;$("#capAsk").hidden=true;
  if(P.ring){L2.root.remove(P.ring);clearGroup(P.ring);P.ring=null;}
  if(S){driving=true;
    if(!keep){if(beam)stopBeam(true);if(level!==S.level)goLevel(S.level,"jump");}
    if(S.compressed!==compressed)setCompressed(S.compressed);
    rateIdx=S.rateIdx;paused=S.paused;setRate();
    if(P.timeTouched){simMs=S.simMs+(Date.now()-S.wall)*(S.paused?0:RATES[S.rateIdx]);compute(simMs);buildOrbits();}
    if(!keep){sel=S.sel;cmp=S.cmp;moreOpen=S.moreOpen;cardOpen=S.cardOpen;fly=null;focus=S.focus;dist=S.dist;az=S.az;el=S.el;buildNav();renderCard();}
    driving=false;}
  P.saved=null;$("#bPlay").focus();}
```
Notes:
- The time formula makes the clock land where it would have been had nothing changed. Time is only touched by `at:` steps or the sunbeam act.
- `setCompressed` runs before the camera restore, so the restore wins.
- Missions have `S===null`, so their exit only hides the caption.

**Esc** (line 516). New order:
```js
if(openPop())closePops(); else if(P.on)playExit(); else if(cardOpen){...existing...}
```
That gives: popover, then activity, then card.

### Reduced motion

- **Global**, outside the budget (section 5):
  - `select` and `deepSelect` flies use `dur: RM.matches?.6:<old>`; `startBeam` uses `RM.matches?.6:1.5`;
  - `step()` drops the swoop term when `RM.matches`;
  - `goLevel` already skips the fade.
- **Engine:** no climb animation, and `deepSelect(t,true)` jumps.

---

## 4. All user-facing copy (final)

Copy rules (lint-checked in section 6):
- no "!" and never "Wrong";
- 15 words or fewer per sentence and 25 or fewer per caption; the `<small>` notes are excluded from the count;
- "about" wherever a number is approximate;
- numbers come from live data wherever the app has them.

Helpers:
```js
const LYDEF="A light-year is how far light travels in one year: about 9.5 trillion km.";
const plural=(n,w)=>n+" "+w+(n===1?"":"s");
const sig2=x=>{const p=Math.pow(10,Math.floor(Math.log10(x))-1);return Math.round(x/p)*p;};
const nice=y=>y>=1e9?nf(y/1e9,y<1e10?1:0).replace(/\.0$/,"")+" billion":y>=1e6?nf(y/1e6,y<1e7?1:0).replace(/\.0$/,"")+" million":nf(sig2(y),0);
const re=id=>V.len(V.sub(byId[id].pos,byId.earth.pos));       // AU from Earth, live
const lsec=au=>au*LIGHT_S_PER_AU;
```

### 4.1 Journey out: 13 stops (`TOUR`)

| # | `go` / `dist` | Caption (final) |
|---|---|---|
| 1 | `"1:earth"` | This is Earth, right now. Everyone you have ever known lives on this ball. |
| 2 | `"1:moon"` | `()=>"The Moon is our closest neighbour. Its light reaches us in about "+nf(lsec(re("moon")),1)+" seconds. Twelve people have walked on it so far."` |
| 3 | `"1:sun"`, `dist:4` | **Guess** = `G_SUN` (4.2), including its `act`. |
| 4 | `"1:voyager1"`, `dist:350` | `()=>"Voyager 1 is the farthest thing people have made. It has flown for "+Math.floor((simMs-Date.UTC(1977,8,5))/31557600000)+" years. Its radio messages take about "+Math.round(lsec(re("voyager1"))/3600)+" hours to reach us."` |
| 5 | `"2:home"`, `dist:14` (climb) | Now our whole solar system is one tiny dot. A light-year is how far light travels in a year: about 9.5 trillion km. |
| 6 | `"2:Proxima Centauri"` | `()=>{const d=resolve("2:Proxima Centauri").d;return "Proxima Centauri is the closest star, about "+nf(d,1)+" light-years away. At Voyager's speed, the trip would take about "+nice(d*299792.458/vVoy())+" years.";}` (renders 4.2 and 75,000) |
| 7 | `"2:home"`, `dist:400` | Our first radio signals left Earth about 100 years ago. By now they have spread about as far as this dashed blue ring. |
| 8 | `"3:home"`, `dist:150` (climb) | This is our galaxy, the Milky Way. Nobody has seen it from outside. This picture is built from measurements. |
| 9 | `"3:Sagittarius A*"` | At the centre sits a black hole as heavy as about 4 million Suns. The Sun circles the centre about once every 230 million years. |
| 10 | `"4:Andromeda (M31)"` (climb) | **Guess** = `G_AND` (below) |
| 11 | `"5:Coma cluster"` (climb) | The Coma cluster holds over 1,000 galaxies. They move so fast that something unseen must hold them together. We call it dark matter. |
| 12 | `"6:home"`, `dist:130` (climb) | `()=>"The faint orange shell is the oldest light we can see. It set off about "+nf(L6.cm.look,1)+" billion years ago."` (13.8 at H0 67.4) |
| 13 | (no `go`) | `()=>"Space kept stretching while that light travelled. So that place is now about "+nf(L6.cm.dc,0)+" billion light-years away."` (45 at H0 67.4, the app's own model; do not hard-code 46) |

`G_AND` (tour only):
```js
{go:"4:Andromeda (M31)",ask:{q:"Andromeda is the closest big galaxy. When did the light we see from it set off?",
  opts:()=>{const y=V.len(resolve("4:Andromeda (M31)").p)*1e6;return[nice(y/1e4)+" years ago",nice(y)+" years ago",nice(y*1e3)+" years ago"];}, // 250 / 2.5 million / 2.5 billion
  ok:()=>1, reveal:()=>"About "+nice(V.len(resolve("4:Andromeda (M31)").p)*1e6)+" years ago. When it set off, our early human relatives were making simple stone tools."}}
```

### 4.2 Guess first

**`G_SUN`** (`g-sun`, and tour stop 3):
```js
{go:"1:sun",dist:4,ask:{q:"Light is the fastest thing there is. How long does sunlight take to reach Earth?",
  opts:()=>{const m=Math.round(lsec(V.len(byId.earth.pos))/60);return[m+" seconds",m+" minutes",m+" hours"];}, ok:()=>1,
  reveal:()=>{const t=Math.round(lsec(V.len(byId.earth.pos)));return "About "+plural(Math.floor(t/60),"minute")+" and "+plural(t%60,"second")+" right now. That's like brushing your teeth four times.";}},
 act:{label:"Ride the sunbeam",fn:startBeam}}
```

**`G_JUP`** (`g-jup`), with `n=Math.round(byId.jupiter.r/byId.earth.r)`, which is 11:
1. Step 1:
```js
{go:"1:jupiter",ask:{q:"How many Earths would fit side by side across Jupiter?",
  opts:()=>{const n=Math.round(byId.jupiter.r/byId.earth.r);return[String(Math.max(2,Math.round(n/4))),String(n),String(Math.round(n*9/10)*10)];}, // 3 / 11 / 100
  ok:()=>1, reveal:()=>"About "+Math.round(byId.jupiter.r/byId.earth.r)+" Earths fit across. The card shows them side by side.",
  then:()=>{cmp=byId.earth;moreOpen=true;cardOpen=true;renderCard();}}, card:true}
```
2. Step 2: `{card:true,cap:()=>"Jupiter could hold about "+nf(Math.round(Math.pow(byId.jupiter.r/byId.earth.r,3)/100)*100,0)+" Earths, if you squashed them to fill the gaps."}` (renders 1,300)

**`G_SEA`** (`g-sea`). `dJ`/`dJul` are Earth–Sun distances in millions of km on 4 Jan and 4 Jul of the sim year, computed from `kepler(...elemsAt(byId.earth, ms))`, with no side effects:
```js
const sunKm=(m,d)=>{const y=new Date(simMs).getUTCFullYear(),o=elemsAt(byId.earth,Date.UTC(y,m,d,12));return V.len(kepler(o.a,o.e,o.i,o.O,o.w,o.M))*AU_KM/1e6;};
```
1. `{go:"1:earth",at:[0,4],ask:{q:"Is Earth closer to the Sun in January or in July?",opts:()=>["January","July","The same all year"],ok:()=>sunKm(0,4)<sunKm(6,4)?0:1,reveal:()=>"In early January, Earth is about "+nf(sunKm(0,4),0)+" million km from the Sun. That is its closest all year."}}` (147)
2. `{at:[6,4],cap:()=>"In early July, Earth is farthest away: about "+nf(sunKm(6,4),0)+" million km."}` (152)
3. `{cap:"Yet January is winter in the north. So distance does not cause the seasons."}`
4. `{cap:()=>"Earth is tilted by about "+nf(byId.earth.tilt,0)+" degrees. The half leaning toward the Sun gets summer."}` (23)

**`G_MARS`** (`g-mars`):
1. `{go:"1:mars",ask:{q:"How long does a radio message take to reach Mars right now?",opts:()=>{const m=Math.max(1,Math.round(lsec(re("mars"))/60));return["About 3 seconds","About "+plural(m,"minute"),"About 3 days"];},ok:()=>1,reveal:()=>"About "+plural(Math.max(1,Math.round(lsec(re("mars"))/60)),"minute")+", one way. So Mars rovers follow plans sent ahead, not a joystick."}}`
2. `{cap:"As Earth and Mars move, the delay changes from about 3 to 22 minutes."}` These are well-known, stable values: 54.6 to 401 million km.

Feedback prefixes: correct "Yes. ", wrong "Not quite. Look. ", skip (nothing). The skip button label is "Just show me".

### 4.3 Find it (`FIND`)

| k | List label | Prompt (`q`) | `ok(o)` | `near(o)` | `show()` | Reveal |
|---|---|---|---|---|---|---|
| spin | The planet that spins backwards | Find the planet that spins backwards. It's in the solar system. | `!o.deep&&o.kind==="planet"&&o.rotH<0` (Venus or Uranus) | `!o.deep&&o.kind==="planet"` | `"1:venus"` | `"Found it. "+o.name+" spins the other way from most planets. One spin takes "+fmtRot(Math.abs(spinH(o)))+"."` |
| bigmoon | A moon wider than Mercury | Find a moon that is wider than the planet Mercury. Look near the giant planets. | `!o.deep&&o.kind==="moon"&&o.r>byId.mercury.r` (Ganymede or Titan) | `!o.deep&&o.kind==="moon"` | `"1:ganymede"` | `"Found it. "+o.name+" is "+nf(2*o.r,0)+" km wide. Mercury is only "+nf(2*byId.mercury.r,0)+" km."` |
| far | The farthest thing people made | Find the farthest thing people have ever made. Look for spacecraft in the solar system. | `o===farCraft()` where `farCraft=()=>B.filter(b=>b.craft).reduce((a,b)=>re(b.id)>re(a.id)?b:a)` | `o.kind==="craft"` | `()=>"1:"+farCraft().id` | `"Found it. "+o.name+" is about "+nf(re(o.id)*AU_KM/1e9,0)+" billion km away. Its radio messages take about "+Math.round(lsec(re(o.id))/3600)+" hours to reach us."` |
| near | The closest star to the Sun | Find the closest star to our Sun. Zoom out past the planets to Nearby stars. | `o.deep===2&&o===nearStar()`, where `nearStar` is the minimum `d` over non-zone L2 objects excluding home | `o.deep===2&&!o.zone&&o!==L2.home` | `()=>"2:"+nearStar().name` | `"Found it. "+o.name+" is about "+nf(o.d,1)+" light-years away. Its light left it over "+Math.floor(o.d)+" years ago."` |
| hole | The black hole at the centre | Find the giant black hole at the centre of our galaxy. Zoom out to the Milky Way. | `o.deep===3&&/^Sagittarius A\*/.test(o.name)` | `o.deep===3&&!o.zone` | `"3:Sagittarius A*"` | `"Found it. It is as heavy as about 4 million Suns. Its light left about "+nice(V.len(o.p)*1e3)+" years ago."` (27,000) |
| first | The most distant galaxy | Find the most distant galaxy ever confirmed. Zoom all the way out. | `o===farGal()`, where `farGal` is the L6 object with `z!=null` and `/^Galaxy/.test(o.kind)` and maximum `z` | `o.deep===6&&o.z!=null` | `()=>"6:"+farGal().name` | `"Found it. We see "+o.name+" as it was long ago. The universe was only about "+Math.round(cosmo(o.z,L6.H0).age*100)*10+" million years old then."` (280) |

More copy:
- Near miss: "Not this one. Keep looking." with `<small>`{prompt}`</small>`.
- All found: "You found them all. Try the Journey out tour next."
- Buttons: "Show me", "Next mission".
- `show` values may be strings or functions; evaluate them with `val()`.

### 4.4 Light-birthday strings (`bdayCaps(r)`)

Let `A=r.A`, `N=r.name`, and `dist=A<1?"less than one light-year":"about "+plural(A,"light-year")`.

**Caption 1**, every kind:
- `A>=1`: `"Light left Earth on the day you were born. The gold ring shows how far it has gone: "+dist+"."`
- `A<1`: `"Light left Earth on the day you were born. It has gone less than one light-year so far."`

**Caption 2**, by kind:
- **hit**, with `diff=r.d-A`. The first sentence is:
  - `Math.abs(diff)<.5` → `"That light is reaching "+N+" about now."`
  - `diff>0` → `"That light reaches "+N+" in about "+plural(Math.round(diff),"year")+"."`
  - `diff<0` → `"That light passed "+N+" about "+plural(Math.round(-diff),"year")+" ago."`

  Then append `" Light from "+N+" reaching us tonight left it around your birth year."`
- **under**, with `w=r.d-A` and `W=w<1?plural(Math.max(1,Math.round(w*12)),"month"):plural(Math.round(w),"year")`:
  `"It has not reached any star yet. It reaches "+N+", the closest star, in about "+W+"."`
  For example: age 4 gives "about 3 months"; age 0 gives "about 4 years".
- **gap**:
  `"Your light passed "+r.prev.o.name+" about "+plural(Math.round(A-r.prev.d),"year")+" ago. It reaches "+N+" in about "+plural(Math.round(r.d-A),"year")+"."`
  For example, age 20: "passed Altair about 3 years ago … reaches Vega in about 5 years."
- **beyond**: `"Your light is now past every named star here. Thousands of unnamed stars lie inside your ring."`

**Small note on caption 2:**
- If `r.far` (A > 300): "Star distances this far are uncertain by 10% or more, so this match is rough."
- Otherwise: "We use whole years, so every match is approximate."

The definition line `LYDEF` is added automatically the first time "light-year" appears in a session (R15).

### 4.5 "You here" rows (level-1 card; only when an age is stored)

| Label | Value format |
|---|---|
| `Your age here` | `v=A*365.25/yearDays(host)`. If `v>=10`: `nf(v,0)+" "+host.name+" years"`. If `1<=v<10`: `nf(v,1)+" "+host.name+" years"`. If `v<1` and `v*100>=1`: `nf(v*100,0)+"% of one "+host.name+" year"`. Otherwise: `"under 1% of one "+host.name+" year"`. Examples at age 10: Mercury "41 Mercury years"; Mars "5.3 Mars years"; Neptune "6% of one Neptune year"; Io "84% of one Jupiter year"; Moon "10 Earth years". |
| `A 30 cm hop here` | Giant planets (`kind==="planet"&&r>20000`): `"No ground to stand on"`. Other bodies with `g`, except Earth: `k=9.81/g, h=.3*k` → `(h<1?nf(h*100,0)+" cm":nf(h,1)+" m")+", "+nf(k,k<10?1:0)+"× as high"`. Examples: Moon "1.8 m, 6.1× as high"; Mars "79 cm, 2.6× as high"; Pluto "4.7 m, 16× as high". |

`YOU_NOTE` = "A year here is one trip around the Sun. Jumps assume the same leg push and no spacesuit."

### 4.6 "Getting there" rows

Section heading: "Getting there from Earth", or "Getting to the Sun" on the Earth card.

| Label | Value |
|---|---|
| `Walking, non-stop` | `dur(km/5*3600)` (Moon: about 8.8 years) |
| `By car, 100 km/h` | `dur(km/100*3600)` (Sun: about 171 years) |
| `By airliner, 900 km/h` | `dur(km/900*3600)` |
| `At Voyager 1's speed` | `dur(km/vVoy())` (Moon: about 6 h) |

On deep cards at levels 2 and 3 only: `At Voyager 1's speed` → `fmtYears(ly*299792.458/vVoy())` (Proxima: about 74.9 thousand years).

`TRAVEL_NOTE` = "Straight line at today's distance, never stopping. Real spacecraft fly curved paths."

### 4.7 Labels, aria-labels, and the honesty notes

**Labels:**
- `#bPlay` "Play".
- Popover headings: "Tour", "Guess first", "Find it", "About you", "Share".
- Tour button: "Journey out", with the small line "About 4 minutes, from Earth to the edge of what we can see".
- Guess buttons: "How fast is sunlight?", "How big is Jupiter?", "Why do we have seasons?", "A message to Mars".
- Find list: the labels in 4.3, plus "Start the list again".
- About you: "Your age" (label), "Light-birthday star" (button).
- Share: "Copy a link to this view". Toast on copy: "Link copied".

**Caption bar:**
- Visible text: "Back", "Next", "Finish", "Show me", "Next mission", "Just show me", and the counter "3 of 13".
- `#cap` `aria-label="Guide"`.
- `#capSay` `aria-label="Read captions aloud"`.
- `#capX` `aria-label="Exit"`.
- Card: `#cardSay` `aria-label="Read this card aloud"`.

**Zoom and date controls:**
- Zoom: group `aria-label="Zoom"`; `#zOut` "Zoom out", title "Zoom out ( - )"; `#zIn` "Zoom in", title "Zoom in ( + )".
- Date: `#date` has the hint "Choose a date"; `#dateIn` `aria-label="Go to date"`.

**Honesty notes:** the Play popover's age note (F2), `YOU_NOTE`, `TRAVEL_NOTE`, the birthday small notes, and stop 8 ("built from measurements").

**Sources dialog.** Add to the Positions list after line 172:
`<li>The Moon's orbit ring is drawn at its average distance, 384,400 km, tilted 5.1° to Earth's orbit and turning once every 18.6 years. The real distance swings between about 356,000 and 407,000 km.</li>`
Also add under Positions:
`<li>Travel times use Voyager 1's speed from its tracking data, about 17 km/s, along a straight line at today's distance.</li>`

---

## 5. Fixes outside the feature budget (about 30 lines)

### 5.1 Moon orbit ring tilt (honesty bug)

**Problem.** The ring (built at lines 369-370 from the ecliptic basis, because `eclPlane:1`) lies flat in the ecliptic. The Moon itself, from `moonPos`, moves up to **5.29°** off that plane.

**Math.** The lunar orbit is inclined i = 5.145° to the ecliptic. Its ascending node regresses (Meeus 47.7):

Ω = 125.0445479° − 1934.1362891° T, where T is Julian centuries from J2000.

Subtract 1.396971° T to match the J2000 frame that `moonPos` uses (line 317).

Ecliptic unit vectors:
- node direction ex' = (cos Ω, sin Ω, 0);
- orbit normal n' = (sin i sin Ω, −sin i cos Ω, cos i);
- ey' = n' × ex' = (−sin Ω cos i, cos Ω cos i, sin i).

The existing ring's local points are `t3([cos a, sin a, 0])`. Rotating local X→t3(ex'), Y→t3(n'), Z→t3(ex'×n') (= −t3(ey')) maps them to t3(cos a·ex' + sin a·ey'). This is the same `makeBasis` pattern as line 352.

**Code** (near the moon helpers):
```js
const _mq=new THREE.Quaternion(),_mm=new THREE.Matrix4();
function moonNode(ms){const T=(ms-J2000)/864e5/36525,O=(125.0445479-1934.1362891*T-1.396971*T)*D2R,i=5.145*D2R;
  return{ex:[Math.cos(O),Math.sin(O),0],n:[Math.sin(i)*Math.sin(O),-Math.sin(i)*Math.cos(O),Math.cos(i)]};}
```
In `step()` at line 589, inside `if(b.orbLine){...}`, add:
`if(b.id==="moon"){const m=moonNode(simMs);b.orbLine.quaternion.copy(_mq.setFromRotationMatrix(_mm.makeBasis(t3(m.ex),t3(m.n),t3(V.cross(m.ex,m.n)))));}`

**Verified.** Over 2,000 dates from 2020, the Moon's direction stays within **0.17°** of the tilted plane, against 5.29° for the flat ring. The ring keeps its mean radius, so in true scale the Moon may sit up to about 7% inside or outside the ring. That is real, and it's now stated in Sources (4.7).

### 5.2 Comfort and access basics (ruled IN, R10)

1. **Reduced motion:**
   - line 488: `dur:RM.matches?.6:2.2`;
   - line 806: `dur:RM.matches?.6:2`;
   - line 493: `dur:RM.matches?.6:1.5`;
   - line 581: replace `+sep*.9*Math.sin(Math.PI*s)` with `+(RM.matches?0:sep*.9*Math.sin(Math.PI*s))`.
2. **Zoom buttons.**
   - In `#foot` after `<span class="sp"></span>` (line 162): `<div id="zoomer" role="group" aria-label="Zoom"><button id="zOut" aria-label="Zoom out" title="Zoom out ( - )">−</button><button id="zIn" aria-label="Zoom in" title="Zoom in ( + )">+</button></div>`.
   - JS: `$("#zOut").onclick=()=>zoom(2);$("#zIn").onclick=()=>zoom(.5);`. A factor of 2 per press crosses a level in about 5 presses; crossing levels downward uses the existing `zoom()` logic.
   - On phones, `#foot` already lifts with `--sheet`.
3. **Language:** `document.documentElement.lang="en";` at startup (line 830). Line 1 stays untouched.
4. **Focus to the card after a list pick.** In `buildNav`'s `add` (line 476) and in the search result click (line 540), call `focusCard()` after `fn()`:
   `function focusCard(){requestAnimationFrame(()=>{const h=$("#card h2"),c=$("#card");if(h&&!c.hidden){h.tabIndex=-1;h.focus({preventScroll:true});}});}`
   Without this, focus is lost to `<body>` when the popover hides.
5. **Readable date.** Define `const DF=new Intl.DateTimeFormat("en-GB",{timeZone:"UTC",day:"numeric",month:"short",year:"numeric",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});` once. At line 592, replace `ds.toISOString().slice(0,16).replace("T"," ")+" UTC"` with `DF.format(ds)+" UTC"`. Output: "21 Dec 2026, 10:00 UTC".
6. **Touch targets:** 44 px on coarse pointers for all new controls (CSS in F1). Existing controls are left for v2.

---

## 6. Test hooks and acceptance checklist

### Additions to `window.__cosmos` (line 833)

Keep every existing key and add these:
```js
ready, birthday, resolve, play:playStart, exit:playExit, next:()=>$("#capNext").click(), answer:j=>choose(j),
tour:async n=>{if(!P.on||P.key!=="tour")playStart("tour");await show(n);},   // resolves after goTo (and any climb)
get playState(){return{on:P.on,kind:P.kind,i:P.i,n:P.seq?P.seq.length:0,cap:$("#capT").textContent,ask:P.ask&&{opts:P.ask.opts,ok:P.ask.ok,done:P.ask.done},found:store.found||[]};},
hash:linkHere, moonNode,
copy:()=>[...TOUR,...[G_SUN],...G_JUP,...G_SEA,...G_MARS].flatMap(s=>s.ask?[val(s.ask.q),s.ask.reveal()]:[val(s.cap)])
  .concat(FIND.flatMap(M=>{const t=resolve(val(M.show));return t?[M.q,M.reveal(t)]:[M.q];}))
  .concat([0,1,4,10,20,25,40,66,500,2500].flatMap(a=>birthday(a).caps))   // call after `await ready`
```
Also set `P.key=key` in `playStart`. The `state` getter gains `rateIdx, paused`.

### Acceptance checks (headless, for example Playwright against `python3 -m http.server`)

**Light birthday**, after `await __cosmos.ready`:
1. `__cosmos.birthday(10)` returns `{kind:"hit", name:"Epsilon Eridani"}` with `Math.abs(r.d-10)<=1`.
2. `birthday(4)` returns kind `"under"`, name `"Proxima Centauri"`, and `caps[1]` contains "about 3 months".
3. `birthday(0).caps[0]` contains "less than one light-year".
4. `birthday(20)` returns kind `"gap"`, `prev.o.name==="Altair"`, `name==="Vega"`, and `caps[1]` contains "about 3 years ago" and "about 5 years".
5. Name checks:
   - `birthday(8).name==="Sirius"`;
   - `birthday(40).name==="TRAPPIST-1"`;
   - `birthday(66).name==="Hamal"`;
   - `birthday(500)` gives `far===true` and "Betelgeuse";
   - `birthday(2500).kind==="beyond"`.

**Copy lint.** Run:
```js
__cosmos.copy().filter(s=>{const t=s.replace(/<small>.*?<\/small>/g,"").trim();return /!|\bwrong\b/i.test(t)||t.split(/\s+/).length>25||t.split(/(?<=[.?])\s+/).some(x=>x.split(/\s+/).length>15);})
```
It must return `[]`.

**Tour:**
1. `__cosmos.play("tour")` gives `playState.i===0`, `level===1`, and the caption starts with "This is Earth".
2. `await __cosmos.tour(5)` gives `level===2` and `$("#card h2")` (desktop) reads "Proxima Centauri". The caption contains "4.2 light-years" and "75,000".
3. `await __cosmos.tour(9)` gives `level===4`. `playState.ask.opts` equals `["250 years ago","2.5 million years ago","2.5 billion years ago"]`, with `ok===1`.
4. `__cosmos.answer(0)` makes the caption start with "Not quite. Look." `answer` with `ok` starts with "Yes." No caption ever contains "Wrong".
5. `await __cosmos.tour(11)` gives `level===6`, and the caption contains `nf(L6.cm.look,1)`. Then `tour(12)` contains "45 billion light-years" (at H0 67.4).
6. Exit, full restore:
   - Start with `compressed` true and `rateIdx` 6 at level 1 with Mars selected. Play the tour, go to step 7, then press Esc.
   - Expect `level===1`, `sel` Mars, compressed true, `rateIdx===6`, and `#cap` hidden.
7. Finish:
   - Run the tour to its end and press Finish.
   - Expect level 6 kept, compressed and rate restored, and the caption hidden.
8. Starting the tour while the sunbeam runs gives no console error, and `sel` is no longer the beam.

**Guesses:**
1. `play("g-sea")` sets the sim date to 4 Jan with time paused. The option at index `ok` is "January". Next sets 4 Jul. Exit restores the original date (± the elapsed time × rate) and the rate.
2. `play("g-jup")`, then answer: `cmp===byId.earth`, and the card's "More" is open with two discs.

**Find it:**
1. `play("find:0")`, then `__cosmos.select("mars")`: the caption is "Not this one. Keep looking."
2. Then `select("venus")`: the caption starts "Found it. Venus", `store.found` includes "spin", and `localStorage["cosmos.v1"]` contains "spin".
3. `play("find:3")`, then press Show me: level 2, Proxima selected, found.
4. The `#finds` list shows no numbers or counts.

**Age rows:**
1. Type 10 in `#age` and select Mars: the card shows "Your age here" with "5.3 Mars years", and "A 30 cm hop here" with "79 cm".
2. Jupiter: "No ground to stand on".
3. Clearing the field removes the rows and the `age` key.
4. `location.href` never contains the age.

**Travel:** the Moon card's "More" shows "Walking, non-stop" matching `/\d(\.\d)? years/`. The Proxima card's "More" shows "At Voyager 1's speed". The Andromeda card does not.

**Deep links:**
1. Load `/#l=2&o=Sirius`: once ready, `level===2` and the card shows Sirius.
2. Load `/#l=1&o=mars&t=2030-01-01T00:00`: Mars selected, and the date reads "1 Jan 2030".
3. Load `/#play=tour`: the tour starts.
4. `__cosmos.hash()` round-trips.

**Moon ring.** For 30 dates spaced 9.7 days apart:
- run `compute(ms)` and take `d=norm(moon.pos−earth.pos)` and `n=__cosmos.moonNode(ms).n`;
- check `Math.asin(Math.abs(dot(d,n)))*180/Math.PI < 0.3`.

**Reduced motion** (emulate `reducedMotion:"reduce"`): `await tour(4)` completes in under 400 ms, with no climb and `fly` null or `dur<=.6`.

**Phone** (390×844):
- during the tour, `#card` is hidden and `#cap` doesn't overlap `#time` or `#foot`;
- the controls in `#cap` are at least 44 px tall (emulate touch);
- from the "Whole system" view (80 AU), the − button crosses into level 2 in 6 presses or fewer. From a planet close-up it takes about 23 presses at ×2 each; that is accepted for v1, and press-and-hold is v2.

**Keyboard and accessibility:**
- Tab reaches `#bPlay`, the popover items, and the caption buttons.
- Esc closes the popover first, then the activity, then the card.
- Focus returns to `#bPlay` after exit.
- After a nav-list pick, `document.activeElement` is the card h2.

**Clean console** across all of the above. The existing CLAUDE.md manual checklist still passes.

### Line budget

| Item | Lines |
|---|---|
| Foundations F0 (ready, store, popover generalisation, setCompressed, hooks, speech) | 30 |
| F1 engine and caption bar, JS | 115 |
| F1 CSS | 16 |
| F2 Play popover DOM and wiring | 35 |
| F3 tour data | 32 |
| F4 guesses | 34 |
| F5 missions | 40 |
| F6 You here and Getting there | 36 |
| F7 light birthday | 48 |
| F8 read aloud | 22 |
| F9 deep links | 30 |
| F10 go to date | 14 |
| Test hooks | 18 |
| **Total features** | **about 470** |
| Section 5 fixes (Moon ring, RM, zoom, lang, focus, date, Sources) | about 30 |

---

## 7. Deferred to v2

| Item | Why deferred |
|---|---|
| "Seen from Earth" inset (Moon/Venus phase) and eclipse finder | It needs a second render pass or a viewport inset. It's a large (M/L) job on its own. |
| Motion traces: "Speed now" (vis-viva), equal-area sweep, Mars retrograde loop, Halley's Comet | Each is new scene geometry, against the uncluttered-scene rule. It is better as a v2 investigation set. |
| More investigations (Kepler, Moon phases, retrograde, look-back) | Pure data on the v1 engine once v1 is proven. |
| Next birthday on each world and "go to that date" | Needs a decision on asking for a full date of birth (R7). |
| Live hash sync and Back-button history | Not needed for sharing; the risk is per-event URL churn. |
| Auto-advance tour toggle | WCAG timing. Revisit with user testing. |
| Prev/Next object stepping and N/P keys; a shortcut help sheet | The card header has no room. Needs a layout pass. |
| Plain-word provenance tags ("Real photo", "Radar map", "Artist's drawing", "Made from data") | A copy audit of every object, not a feature. |
| Sound effects and orbit sonification | Opt-in audio needs its own settings and text twins. It's the lowest learning value per line. |
| Postcard (render to image and share) | Canvas capture plus compositing is about 35 lines with fiddly mobile sharing. |
| Seasons lens (axis line, subsolar latitude, day length) | New scene geometry. The Seasons guess covers the core idea in v1. |
| Squish-o-meter dot fill | The Jupiter guess's step 2 delivers the fact in words. |
| 44 px targets for existing controls; "big mode" | A whole-UI resize pass. v1 covers new controls only. |
| Kid / Explorer / Expert text levels | Rejected by the panel (R9). |
| Extra missions ("Where you are in the Milky Way", "The oldest light") | One data row each. Add after v1 feedback. |
