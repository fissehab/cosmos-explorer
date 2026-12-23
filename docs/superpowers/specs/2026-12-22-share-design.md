# Sharing a view — design (approved 2026-12-22)

## Intent
Press Share, send the exact view (level, object, zoom, angle, date, settings) to someone on Facebook, any app, or as a link. They land on the same view. Personal site on GitHub Pages; no server.

## Approaches
- **Neptic Fathers pattern (chosen by the user).** One ↗ Share button opens a small share panel: Share… (device sheet, link only), Copy link, Save picture (a file through the sheet, or a download), and on computers without a share sheet the service buttons. Prebuilt share pages with their own preview picture; the build lists changed pages for the Sharing Debugger.
- Brief's original: Share jumps straight to the device sheet with link + picture. Rejected: apps like Facebook and WhatsApp keep the picture and drop the link when both are sent.
- Plain app link only, one site-wide card. Kept as the fallback for objects without a share page.

## Decided
- One capture/restore pair: `viewQ()` / `applyView()`; bookmarks, links and sharing all use it.
- The view travels after `?` (Facebook's documentation does not promise that `#…` survives; the scraper never sees it). The app reads both `?` and `#`; old `#` links keep working. `linkHere()` keeps writing `#` for course tooling; shares write `?`.
- Short links: parameters at their defaults are left out.
- Share pages: `share/<slug>/index.html` (served as `share/<slug>/`), 332 in the end (17.7 MB): level-1 bodies with the larger moons, constellations and asterisms, notable level-2 stars, nebulae and clusters, level 3 non-zone objects, level 4 major galaxies, level 5 and 6 non-zone objects, the six level openings. Each has og/twitter tags, a 1200×630 JPEG rendered from the app (only already-credited imagery), **no og:url and no rel=canonical** (they would make Facebook drop the view), and a JS redirect into the app carrying the query; a plain link when JS is off; no meta refresh.
- index.html gets site-wide og/twitter tags and one 1200×630 picture, again without og:url.
- Share panel on computers: Share… (if the browser has a sheet), Copy link, Save picture, then Facebook, WhatsApp, Telegram, X, Email as plain links (on computers, or wherever there is no sheet; on phones ⓘ folds into the book menu at ≤ 480 px so Share fits). No SDKs, no third-party scripts.
- Picture: the current frame plus a caption strip (object, date, site address), grabbed at the end of a frame like bookmark thumbnails.
- Arrival: the scene first, then a quiet line "Shared view: Saturn, 22 Dec 2026", "Explore from here", and on level 1 "Today's date".
- Untrusted input: every value validated and clamped by `applyView` (already), unknown keys ignored, text set only as text; missing parts reported.
- Copy refused → the link shown selected in a text box.
- Test hooks: `__cosmos.share.link()`, `__cosmos.share.open(url)`.

## Honest limit
The preview card shows the object, not the exact camera angle; the link restores the exact view; Save picture posts the exact view as an image.

## Left to the builder
Exact list of notable stars; slug rules; caption styling; panel CSS within the existing dialog style.
