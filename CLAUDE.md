# Verkeersschool Joop Hagen — hub (joophagen.nl)

One short static page where a visitor chooses between the two Joop Hagen driving schools, Deventer and Vaassen. It is a separate small site, not part of the Deventer site (that one lives in the repo `joophagen-website`; never change it from here). Plain HTML + CSS, one small script (the car on the map, `js/map-car.js`), no build step on deploy. The map is drawn once, offline, by the scripts in `docs/kaart/` and committed as inline SVG.

## Client facts (confirmed by Eris, 14 December 2026)

| | Deventer | Vaassen |
|---|---|---|
| Address | Hunneperkade 42, 7418 BT Deventer | Emsterweg 102, 8171 PK Vaassen |
| Phone | 0570 63 50 36 (`tel:+31570635036`) | 0578 571 997 (`tel:+31578571997`) |
| Site the stop links to | https://deventer.joophagen.nl | https://joophagenvaassen.nl |
| KvK | 08114076 | TODO: unknown, Sabine gives it |
| Own look | orange #E17D00 + navy #23436B, logo `logo-deventer-donker.svg` | red #FF0000 + dark grey #1D252D on white, logo `logo-vaassen.*` |

Name on both: "Verkeersschool Joop Hagen". Contact person: Sabine. Language: Dutch, "je" form. Privacy questions go to info@joophagen.nl (the Deventer address; TODO in `privacy.html`: check with Sabine that this also holds for Vaassen). Never put a TODO on the page, only in HTML comments. Don't add facts that were not given (no hours, no KvK, no claims for Vaassen).

## Files

```
/            index.html, privacy.html, 404.html, robots.txt, sitemap.xml, netlify.toml, CLAUDE.md
├─ css/      hub.css: every style, all three pages
├─ fonts/    overpass-latin-800, work-sans-latin-400 and -600 (woff2, from @fontsource 5.3.1) + their OFL licences
├─ js/       map-car.js: the car that drives the route on the map (the only script)
├─ images/   logos (below), favicon.svg + favicon.png (a road fork in ink), og-image.jpg
├─ docs/     og-image.html: the source of images/og-image.jpg (served, but noindex and not linked)
│  └─ kaart/ the map build: fetch.py, build.py, rd.py, three browser checks (check-map.js, scan-labels.js, check-car.js); data/ (downloads) is git-ignored
└─ screenshots/  before/after shots, git-ignored
```

Logos in `images/`, never redrawn or recoloured:

- `logo-deventer-donker.svg`: the Deventer logo for light backgrounds (white letters with an ink outline, orange "verkeersschool" tag and dot), copied from `joophagen-website` (there `logo-joop-hagen.svg`). In the Deventer stop and the Deventer JSON-LD `logo`.
- `logo-deventer-wit.svg`: the same for dark backgrounds (there `logo-joop-hagen-dun.svg`). Not used on the page since the header became neutral; kept for a dark use.
- `logo-vaassen.png`: the Vaassen logo exactly as joophagenvaassen.nl serves it in its header (`/wp-content/uploads/2015/03/joop-hagen.png`, 1260 x 512, RGB on white; that site has no SVG of it). Used as the Vaassen JSON-LD `logo`.
- `logo-vaassen.webp` (400 x 163) and `logo-vaassen-240.webp` (240 x 98): lossless resizes of that PNG for the page, chosen with `srcset` (lossy WebP smears the red edges). The PNG has a white background, which is one reason the page is white: on a grey page it would show as a box.

The entrance and the hover are CSS. The only script is `js/map-car.js` (the car, see "The car" below; ES5, no library, about 12 KB). Don't add GSAP or another library for it.

## Design

### Why the frame is neutral

The hub is the front door of BOTH schools. In its first version it wore the Deventer look (navy header with the white Deventer logo, orange accents, a navy footer), so it felt like the Deventer site's front door. Since 14 December 2026 the frame belongs to neither: a white header with the name "Verkeersschool Joop Hagen" as text in Overpass 800 (not a branch logo) and a thin light-grey line under it, a plain white page (no orange glow, no dot grain), an ink footer with white text, and a favicon of a road fork in ink (from the first design; it still stands for "choose your branch"). Only the two municipalities on the map and the stops carry a school's colours, so each stop is clearly its own school at a glance. Keep it that way: no branch colour, logo or claim in the header, footer, 404 or privacy page. (The legal line says "KvK Deventer" because that number is Deventer's.)

### Palette (`:root` in `css/hub.css`)

| Variable | Hex | Use |
|---|---|---|
| `--ink` | #231F20 | text, the motorways and road shields on the map, footer background, every focus ring on white |
| `--paper` | #FFFFFF | header and page |
| `--line` | #E4E4E4 | the line under the header |
| `--text-soft` | #5A5958 | streets and phone numbers (7:1 on white) |
| `--orange` | #E17D00 | Deventer: the outline and fill of its lesson area, its place dots, and its badge (shapes only; ink on it is 5.5:1) |
| `--orange-dark` | #A85A00 | Deventer: phone icon (5.1:1 on white) |
| `--navy` / `--navy-dark` | #23436B / #1A3352 | Deventer: place-name plate / its hover |
| `--red` | #FF0000 | Vaassen: the outline and fill of gemeente Epe (Vaassen lies in Epe), and its badge. Only 4.0:1 on white, so shapes only, never small text or icons |
| `--red-dark` | #C80000 | Vaassen: phone icon (6.1:1 on white) |
| `--slate` / `--slate-dark` | #1D252D / #000000 | Vaassen: place-name plate, badge ring and pin / plate hover |

Map colours, used only in the svg rules of `hub.css`: the IJssel band #CCD8E2 (soft blue-grey), municipality borders #D4D4D4, the grey town dot (Epe) #9A9898. Deventer's place dots are `--orange`. Town and place names are `--text-soft`, with a white halo (`text-shadow`) so they stay readable where they cross a line.

Only `--ink` has an `-rgb` triplet (`--ink-rgb`, for shadows); change both together. Each stop maps these onto its own variables (`--brand`, `--brand-ink`, `--plate`, `--plate-hover`, `--icon`, `--logo-h`) in `.stop--deventer` and `.stop--vaassen`, so a colour change happens in one place.

Type: Overpass 800 (H1, the header name, plates, footer name; Highway Gothic based, the road-sign face the Deventer site uses) and Work Sans 400/600. Served from `/fonts`, so the site makes no third-party request at all. Only these three weights are loaded; a new weight needs a new woff2 file and `@font-face`.

Copy: H1 "Waar wil je lessen?", one line under it, nothing else above the choice.

### The map (the one memorable element)

Since 14 December 2026 (branch `claude/hub-kaart`) a real map of the area replaces the abstract road fork: Eris found the page too simple, and Deventer and Vaassen are about 15 km apart, so one map holds both and reads as "your local driving school, right here".

**What is on it** (line art on white; no terrain, shading or gradients):
- the borders of gemeente Deventer, Epe and their neighbours Apeldoorn, Voorst, Olst-Wijhe, Heerde, Raalte, Lochem, Rijssen-Holten, Zutphen and Brummen as thin light-grey lines;
- the IJssel as a soft blue-grey band (6px, 4px on phones);
- the A1 and A50 as thin ink lines with small ink shields "A1" and "A50";
- Epe as a small grey name with a dot (left of the dot: the A50 runs just east of it); Deventer's places as small orange dots with their names where they fit, and Apeldoorn as an orange dot with a ring (see "Deventer's lesson area"). The Zutphen arrow on the bottom edge is gone: Zutphen is in the view now;
- the lesson area of Joop Hagen Deventer outlined in orange and gemeente Epe in red, 2.5px, filled with the same colour at 8% (they overlap around Oene, which lies in gemeente Epe but is one of Deventer's places);
- the road from the Vaassen school to the Deventer school as a quiet dotted ink line (2px, dash 1 6, round caps) over a white 4px edge, under the badges; the car of the Deventer hero drives it once (see "The car").
- The caption under the map is one small line, "Oranje: waar Joop Hagen Deventer lesgeeft · Rood: gemeente Epe", with "Kaartdata: © OpenStreetMap-bijdragers, CBS/PDOK" on the right (under it on phones and at 1280 x 800, where the map is narrower). Vaassen's outline is still the municipality: the TODO in the comment above the map asks Sabine where Vaassen gives lessons.

**Deventer's lesson area** (Sabine, 17 December 2026). The orange area shows where Joop Hagen Deventer gives lessons, not the municipality border.
- Her places: circled on her map Oene, Welsum, Olst, Wesepe, Heeten, Nieuw Heeten, Okkenbroek, Nijbroek, Terwolde, Twello, Wilp, Bathmen, Gorssel, Joppe and Harfsen; on her list Olst, Voorst, Eefde, Zutphen, Vaassen and Apeldoorn; and "Deventer itself with Diepenveen, Schalkhaar, Lettele and Epse lies inside all of that". The area (`AREA` in `build.py`) holds all of them except Vaassen and Apeldoorn (`FURTHER`), which lie well outside it.
- The points: `fetch.py plaatsen` asks Overpass once for the `place` nodes with these names in the bounding box and keeps, per name, the highest rank (city, town, village, hamlet, ...), then the one nearest the Deventer school (there is a second Welsum, a hamlet 30 km north). It stops if a name is missing. Written to `data/lesplaatsen.geojson` (RD, properties `naam`, `place`); fetched 17 December 2026, 25 places.
- The outline (`lesgebied()` in `build.py`, with shapely 2.2, `pip install shapely`): a concave hull of the area's points (`HULL_RATIO` 0.3), buffered by `BUFFER` 1500 m, a closing of `CLOSE` 3000 m (fills narrow bays), an opening of `OPEN` 1200 m (rounds the bulges), then a Gaussian along the edge (`SIGMA` 1500 m, sampled every `STEP` 100 m) and a 30 m simplify. If the smoothing brought the edge closer than 1500 m to a place, the outline grows back by the difference (now every place is at least 1532 m inside). The result is also written to `data/lesgebied.geojson`. Tried and dropped: the convex hull (too geometric), a looser concave hull (straight edges), round blobs per place (lumpy), Chaikin smoothing (shrank and left places outside) and a larger sigma (balloon-like).
- The place dots: an orange 7px dot per place, like the grey town dot. Names (`PLACE_NAMES`: r = right of the dot, l = left, t = above, empty = dot only) where they fit without touching anything, near the edge pointing inward so no outline crosses a name. Shown: Olst, Wesepe, Heeten, Nieuw Heeten, Okkenbroek, Diepenveen, Lettele, Bathmen, Twello, Epse, Joppe, Harfsen, Gorssel, Eefde, Voorst and Zutphen, plus Apeldoorn. Dots only: Oene (its name would stand in red Epe), Welsum (1.2 km from Olst), Nijbroek and Terwolde (their names touched Diepenveen and the outline), Wilp (its name kept the car from parking at the school). No dot for Deventer and Schalkhaar (under or touching the Deventer badge) nor for Vaassen: its village centre is 1.2 km from the Vaassen school, under the red badge at every size. On phones (below 700px) only the dots, and the name of Zutphen (`KEEP`); at 320px Zutphen's name touches the outline, readable on its halo.
- Vaassen and Apeldoorn: Sabine listed both, but they lie far outside the area. Apeldoorn is an orange dot with a white gap and an orange ring (`.map-town--ring`) and its name; Vaassen has no dot (see above). The HTML comment `TODO: vraag Sabine of Vaassen en Apeldoorn lesplaatsen of examenplaatsen zijn` sits above the labels in `index.html`.

**How it is built** (`docs/kaart/`, run by hand, never on deploy):
1. `python docs/kaart/fetch.py` downloads once into `docs/kaart/data/` (git-ignored):
   - municipality borders: PDOK OGC API "CBS Gebiedsindelingen", collection `gemeente_niet_gegeneraliseerd`, the latest year it has (2025 on 14 December 2026; 2026 was not published yet), asked in RD (`crs=EPSG:28992`) within a bounding box around the area;
   - OpenStreetMap through the Overpass API: `waterway=river` named IJssel, `highway=motorway` with ref A1 or A50, and the `place` nodes of Deventer, Vaassen, Apeldoorn, Epe and Zutphen; converted to RD with `rd.py` (the approximation formulas of Schreutelkamp and Strang van Hees, about 1 m off, checked against PDOK);
   - the two addresses through the PDOK Locatieserver (`/bzk/locatieserver/search/v3_1/free`, `fq=type:adres`): Hunneperkade 42 at RD 208814, 474180 and Emsterweg 102 at RD 195265, 479174 (it also stores their lon/lat, for the route);
   - the road between them through the OSRM demo server on OpenStreetMap (`router.project-osrm.org/route/v1/driving/`, `overview=full`, `geometries=geojson`), converted to RD: 579 points, 29.6 km, Emsterweg, the A50 south (from 2.9 to 11.8 km), the A50/A1 junction, the A1 east (15.8 to 26.0 km), then through Deventer to the Hunneperkade. Fetched once on 14 December 2026.
   - Deventer's places through the Overpass API (step `plaatsen`, see "Deventer's lesson area").
   One step at a time: `python docs/kaart/fetch.py adressen route` (steps: gemeenten, osm, plaatsen, adressen, route; none = all). With `python -I` (the safe way for scripts that read downloads), run it through `runpy` with `docs/kaart` on `sys.path`, as `-I` leaves the script's own folder out and `rd.py` is not found.
2. `python docs/kaart/build.py` (needs Node and shapely) keeps one carriageway per motorway (OSM has one way per direction; at this scale they are one line), joins the IJssel ways, then simplifies with mapshaper (0.8.23 through npx), in RD metres:
   ```
   npx -y mapshaper -i data/gemeenten.geojson -filter "['Deventer', 'Epe', 'Apeldoorn', 'Voorst', 'Olst-Wijhe', 'Heerde', 'Raalte', 'Lochem', 'Rijssen-Holten', 'Zutphen', 'Brummen'].indexOf(naam) > -1" -simplify interval=40 keep-shapes -o data/gemeenten-s.geojson precision=1 force
   npx -y mapshaper -i data/gemeenten-s.geojson -lines -clip bbox=165500,455500,243000,493500 -o data/grenzen-s.geojson precision=1 force
   npx -y mapshaper -i data/lijnen.geojson -clip bbox=165500,455500,243000,493500 -simplify interval=40 -o data/lijnen-s.geojson precision=1 force
   npx -y mapshaper -i data/route.geojson -simplify interval=40 -o data/route-s.geojson precision=1 force
   ```
   The borders are made from the simplified polygons, so the grey lines and the coloured outlines share every point. 40 m is finer than a pixel at the widest map (about 35 m per px). The clip box follows both views with 3 km to spare. The route keeps 85 points.
3. It writes between the `kaart:begin` / `kaart:end` marks: the svg and the town names and shields in `index.html`, the badge positions (`--bx`/`--by`) in `css/hub.css`, and the map and badge positions of the share image in `docs/og-image.html`. Never edit between the marks; change `build.py` (the view, the shield spots, which side a town name goes) and run it again. A clean rebuild from the downloads gives a byte-identical `index.html`.

- Projection: RD New (EPSG:28992) throughout. The page's view is RD 185000 to 224000 by 458500 to 490500 (39 x 32 km), drawn as an svg of 1950 x 1600 units of 20 m, y flipped. Since the lesson area (17 December 2026) it reaches Zutphen: the area ends 1.6 km above the bottom edge and 1.7 km before the right one, and gemeente Epe (top at 490,216) is whole. The svg path data is about 9.9 KB (the route counts three times: the dots, the edge and the mask); `index.html` is 23 KB.
- Only geometry is svg; every line has `vector-effect: non-scaling-stroke`, so widths are screen pixels at any size. Town names and shields are HTML on top, placed with `--x`/`--y` in percent of the view, so their text size does not shrink with the map.
- `.map` is a CSS query container: the badges are placed in `cqw` of its width (`--bx`/`--by`, percent of the view; the height is the width / `--ratio`), so they stay on the address at every size. `build.py` writes `--vbw`, `--vbh` and `--ratio` (1950, 1600, 1.2188) into the generated block of `hub.css`, so a new view needs no hand edit.

**The stops.** Each stop is still badge + logo + place-name plate + street as ONE link, and a separate "Bel ..." phone link (48px high), in its school's own style (badge in the brand colour with a dark ring and pin; plate navy for Deventer, #1D252D for Vaassen, white letters and a white line inside the edge; phone icon in the dark brand colour). The badge always stands on the real address, inside its own municipality.
- From 1100px each stop's label block (logo, plate, street, phone link) stands BESIDE the map on its school's side: Vaassen left of the map (right-aligned, phone icon on the right), Deventer right of it (left-aligned), `--side` 28px from the map, the top of the block `--dy` -80px from the badge centre, so it stands level with its badge, which stays on the address. `scan-labels.js` lists, for every `--dy`, the room above and below the block within the map's height and whether it is level with the badge; -80px keeps at least 101px at 1100px. Why beside and not on the map (17 December 2026): the lesson area made the map taller (ratio 1.22 instead of 1.69), so on a screen that must hold heading, map, caption and footer top the map is only 624px wide at 1280 x 800. At that size neither block fits in its own area (Vaassen's would not fit in Epe, Deventer's would cover Schalkhaar, Lettele and Bathmen), and the labels under the map made the page too tall. The badge's `left` is computed from the map's width (`1cqw`, the li is its containing block now).
- From 1100px the stops keep their tablet sizes (badge 48px, logos 32 / 40px, plates 1.4rem); the blocks are 162 x 153px (Deventer) and 131 x 157px (Vaassen). Until 17 December 2026 they stood on a 920px map one step smaller.
- Below 1100px only the badges stand on the map; the rest of each stop sits under it in two columns that follow the map: Vaassen left (west), Deventer right (east). The tab order stays Deventer first (the DOM order), so on those widths focus goes right, then left. The map is at most 800px wide there, so on a landscape tablet the stops start just under it. Below 700px the map runs edge to edge.
- Logos: Deventer 28px high (32px from 700px), Vaassen 34px (40px), in a slot of the same height (`--logo-slot`), so the plates line up. The Vaassen logo is an image on white; `mix-blend-mode: multiply` lets the map's tint show through that white where it stands on the map.
- Desktop (16 December 2026, Sabine found the hub too big): the H1 is 2.6rem (was 3.2rem) and the H1 and the line under it are centred above the map, which is centred and as large as the screen's height allows: `max-width: min(760px, calc(100vw - 440px), calc((100vh - 288px) * var(--ratio)))` (288px is the header, heading, caption and spacing plus a strip of footer; 440px leaves room for both label blocks). The heading, the map, its caption and the top of the footer fit on the first screen: on 1440 x 900 the map is 746 x 612, the caption ends at 838px and the footer starts at 865px; on 1280 x 800 the map is 624 x 512, the caption ends at 752px and the footer starts at 776px; from 1920 x 1080 it is 760 x 624. The space above the H1 is `clamp(20px, 2.5vh, 56px)`, below the caption `clamp(20px, 3vh, 40px)`, and the gap between the intro and the map `clamp(16px, 2.4vh, 28px)`.
- Pointing at a stop (hover or keyboard focus anywhere in it, CSS `:has()`): its area's fill goes to 18% and its outline to 4px, the other area steps back to opacity 0.35; the badge lifts 4px and the plate turns its darker shade. Focus: the ink ring goes round the link and round the badge too.
- Entrance (CSS only, inside `prefers-reduced-motion: no-preference`, about 1.8s, on every load): the map lines, town names and shields fade in (0.5s); the two outlines draw themselves from 0.3s (Epe 0.08s later) over 1.2s with the old ease cubic-bezier(.65,0,.35,1) (`pathLength="1"`, a dash of 1 whose offset goes from 1 to 0; the dash array is set only inside the keyframes, so at rest the line is solid), while their fill fades in from 0.9s; the badges pop at 1.3s and 1.38s, the labels fade in from 1.42s and 1.5s. `animation-fill-mode: backwards` only, so the hover works afterwards. Reduced motion: the finished map at once.
- Tab order: the name in the header, Deventer, Bel Deventer, Vaassen, Bel Vaassen, Privacy. Focus rings: ink on white, white in the footer.

### The car (14 December 2026)

Why: Sabine loves the little car on the Deventer hero route. The same car on the hub ties both sites together and makes the map feel alive. It is a finishing touch, not a feature: it drives once, then parks.

- **The drawing** is the `CAR` of `js/hero-intro.js` in `joophagen-website`, copied, not redrawn (viewBox `4 0 112 59`, white body, navy lines, orange roof sign with a white "L"), as inline svg after the labels in `index.html`, `aria-hidden` and without pointer events. Its colours are the hero's own and stay so: it is the Deventer car paying a visit, like the hero's. It pivots on the bottom middle of its wheels (`transform-origin: 50% 94%`), the point that rides on the road.
- **Size:** 34px wide on phones, 40px from 700px (`--car-w` on `.map`; it was 46px from 1100px until the map got smaller on 16 December 2026). On the hero it is 7.5% of the route's width; at that share of the map it would be 83px at 1440, as big as one and a half badges, so it is smaller here on purpose.
- **The moment** (`js/map-car.js`, once per load): it waits for the map's CSS entrance to end (it waits on the `finished` promises of those animations, at most 2.6s), so it starts at about 1.75s. It fades in under the Vaassen badge (0.3s) and drives the road to Deventer in 3.5s with a sine ease-in-out, the dots appearing behind it. It parks at about 5.2s, level, on the road just below the Deventer badge, and stays there. No loop, no second trip, no text about time or distance.
- **On the road:** the car lies along the chord between its wheels, as on the hero, and tilts at most 25 degrees up or down (the hero's `TILT`), so on the steep bits of the map it never stands on its nose. Where the road heads clearly west (more than 30 degrees past north or south) it turns round in 0.28s and back where it heads east again; the turns are planned along the road once, and two turns closer than two car lengths are dropped, so the short loop of the Deventer exit does not make it flip twice. On this route it never turns round, so it parks facing east. The last 1.5 car lengths it levels out.
- **Where it parks:** it walks back from the end of the road until its box is at least 4px from the Deventer badge (`GAP`) and 8px from every label, logo, phone link, town name and shield (`CLEAR`); computed again on every resize, so it never covers anything at any width.
- **The dotted route:** the dots (`.map-route`) sit on top of the A50 and A1, which are ink lines too, so a white 4px edge under them (`.map-route-edge`, drawn under the municipalities) cuts the motorway into dots where the car went. While it drives, both sit behind a mask (`#map-route-reveal`: a copy of the route with `pathLength="1"` whose dash offset follows the car), so the dots appear right behind it. The mask is removed when it parks.
- **Pointing at a stop** (hover or keyboard focus): the parked car turns on the spot to look at that badge (0.45s, the map's ease): Vaassen up and to the left, Deventer up. Leaving turns it back. It never drives again. The tab order is unchanged.
- **Paint order:** under the stops (badges, labels, phone links, logos) and over the map, town names and shields. It passes over the A50 shield for a moment.
- **Reduced motion:** no drive: the dotted route is there whole and the car is parked from the first frame. **Without the script:** no car (it is `hidden` until the script shows it), and the dotted route fades in at 5.6s with CSS.
- To tune it: `DRIVE`, `FADE`, `FLIP`, `TILT`, `GAP` and `CLEAR` at the top of `js/map-car.js`; the sizes in `css/hub.css` (`--car-w`). A new route: `fetch.py route`, then `build.py`.

### Footer

Compact (161px at 1440), ink with white text: the name, both addresses (two columns on phones), then one line "© 2026 · KvK Deventer 08114076 · Privacy". The name is not repeated in that last line on purpose (it already heads the footer).

## SEO and tech

- Title "Verkeersschool Joop Hagen | Deventer en Vaassen", one-sentence meta description, canonical and Open Graph on `https://joophagen.nl/` (they only resolve once the domain points here). `theme-color` is white, like the header.
- JSON-LD in `index.html`: an `Organization` (no `logo`: neither branch logo stands for both) with two `LocalBusiness` in `subOrganization` (name, url, logo, telephone, address; KvK only for Deventer). Deventer's `logo` is `logo-deventer-donker.svg`, Vaassen's `logo-vaassen.png`, both on joophagen.nl. schema.org has no `DrivingSchool` type (schema.org/DrivingSchool is a 404), so LocalBusiness it is.
- Share image `images/og-image.jpg` (1200 x 630, 74 KB): white, the name as text top left, under it a crop of the map from a wider view (`OG_VIEW` in `build.py`, RD 168500 to 240000 by 459000 to 490000, so it fills the image) with Deventer's lesson area in orange with an orange dot for each of its places (no names), gemeente Epe in red, the badges on the addresses and the plates "Deventer" (navy) and "Vaassen" (dark grey) over them. No logos, place names or shields on it. Remade on 17 December 2026. Remake it: run `build.py`, then render `docs/og-image.html` (the command is in its head comment; headless Chrome or Edge) and save it as JPG, quality 88.
- Favicon: `favicon.svg` (the fork in ink on a white rounded square, so it shows on dark tabs too) plus `favicon.png` (192 x 192, white, also the apple-touch-icon).
- `404.html` uses root paths (`/css/hub.css`), because Netlify serves it for every missing address.
- `netlify.toml`: publishes the root, sends `X-Robots-Tag: noindex, nofollow` (preview), caches `/fonts/*` for a year.

## Checked (14 December 2026, after the map)

- With `docs/kaart/check-map.js` at 320, 375, 768, 1099, 1100, 1280 and 1440px: no sideways scroll; both badges inside their own municipality; no overlap between the label blocks, badges, town names and shields (on phones the closest pair is the Apeldoorn name and the A50 shield, 17.6px apart at 320px); every label inside the map. From 1100px both label blocks lie wholly inside their own municipality: at least 12px from its outline at 1100px (Vaassen 12, Deventer 27) and 20 / 32px at 1280 and 1440px; more than 240px from the other outline.
- Phone links 48px high at every width; each stop link (logo, plate, street) 95 to 107px high.
- Phones: both stops on the first screen (375 x 812: the page is 891px; 320 x 700: the phone links end at 668px). 768 x 1024: 1044px. 1440 x 900: H1, map and caption on the first screen (caption ends at 882px). 1280 x 800: both stops on the first screen (the Deventer phone link ends at 742px), the bottom 50px of the map and the caption just below it.
- Hover and keyboard focus: the chosen municipality fills to 18% with a 4px outline, the other one fades to 0.35; focus rings visible (ink) on every link; tab order unchanged (name, Deventer, Bel Deventer, Vaassen, Bel Vaassen, Privacy).
- Entrance frames checked (lines fade in, outlines draw, fill, badges, labels); reduced motion: the finished map 60ms after load.
- Lighthouse mobile (local server): 100 / 100 / 100 / 100, LCP 1.8s, CLS 0, 138 KiB in all. On Netlify the SEO score drops while the noindex header is on; that is expected.
- Network: only the site's own files (HTML, CSS, the two branch logos, three fonts, favicon). The map makes no request.

## Checked (14 December 2026, after the car)

- With `docs/kaart/check-car.js` (every frame of the drive) at 320, 375, 768, 1100, 1280 and 1440px: the drive runs from about 1.75s to 5.24s; the car stays on the road (its wheels at most 0.9px off the line) and moves at most 2.3px a frame at 1440 (0.5px at 320), so there are no jumps; it never turns round; while driving it comes no closer than 5.4px to a stop (the Vaassen link, at the start) and is under the stops in paint order anyway. Parked: 4 to 11px below the Deventer badge, at least 8.8px from the nearest label (the Deventer phone link at 1100 to 1440; the A50 shield or Zutphen, 30 to 54px away, on phones and tablets), inside the map. No sideways scroll.
- `check-map.js` again at 1100, 1280 and 1440 after the view change: no clashes, both label blocks inside their own municipality (at least 12px from the outline at 1100), caption at 894px on 1440 x 900, Deventer phone link on the first screen at 1280 x 800.
- Hover and keyboard focus turn the parked car to the stop and back; the tab order is unchanged.
- Reduced motion (recorded with emulation): the first painted frame already has the whole dotted route and the parked car.
- Lighthouse mobile (local server): 99 / 100 / 100 / 100, LCP 2.0s, CLS 0, TBT 0ms, 156 KiB in all. Network: only the site's own files (HTML, CSS, `js/map-car.js`, two logos, three fonts, favicon); no GSAP, no third party.
- The share image is unchanged (rendered `docs/og-image.html` again: pixel-identical); only lines outside its view moved.

## Checked (16 December 2026, smaller hub)

- `check-map.js` at 1100, 1280 and 1440px: labels on the map, map 920px, no clashes, every label inside the map, both blocks inside their own municipality (Deventer 20.6px from its outline, Vaassen 7.8px; was 12 and 27px at 1100px), the nearest pair the Deventer block and its badge (8px). At 320, 375, 768 and 1099px: labels under the map, no clashes, no sideways scroll, as before.
- `check-car.js` (headless Chrome, every frame) at 320, 375, 768, 1100, 1280 and 1440px: wheels at most 0.7px off the road, at most 1.9px a frame, it never turns round, while driving no closer than 5.4px to a stop (the Vaassen link, at the start); parked 7.4px below the Deventer badge on desktop (4 to 4.5px on phones and tablets), 8.3px from the Deventer phone link, inside the map. Run it with the window in view: a hidden browser pane throttles its frames, which shows as 200px jumps that are not real.
- Phones and tablets unchanged: 375 x 812 is pixel-identical to before (904px high). No sideways scroll and no console errors at 375, 768, 1280 and 1440px. Tab order unchanged (name, Deventer, Bel Deventer, Vaassen, Bel Vaassen, Privacy). Reduced motion: the finished map with the parked car.
- Before and after: `screenshots/hub-kleiner-voor-na.png` (1440 x 900 and 1280 x 800; local, `screenshots/` is git-ignored).

## Checked (17 December 2026, Deventer's lesson area)

- `check-map.js` (updated: it now also reports names an outline runs through, labels outside the map, and the label blocks beside the map) at 320, 375, 768, 1099, 1100, 1280, 1440 and 1920px: no sideways scroll, both badges inside their own area, no overlap between badges, place dots and names, town names and shields, nothing outside the map, no name on an outline (except Zutphen at 320px). Nearest pairs: Wesepe and Nieuw Heeten 3px at 1100 to 1280, Gorssel and Joppe 5.6 to 7.6px at 768 to 1920. From 1100px both blocks are beside the map, 28px from it, level with their badge and inside the window. Footer top at 865px on 1440 x 900 and 776px on 1280 x 800.
- `scan-labels.js` (rewritten for the blocks beside the map) at 1100, 1280, 1440 and 1920px: `--dy` -80px keeps both blocks level with their badge with at least 101px of the map above and 174px below.
- `check-car.js` (headless, every frame) at 320, 375, 768, 1100, 1280 and 1440px: wheels at most 0.6px off the road, at most 1.5px a frame, it never turns round, it passes over the A50 shield as before; parked 4.1 to 4.3px from the Deventer badge from 768px (9.6px from Twello's name), 27px on phones (8.3px from Twello's dot, the nearest spot that clears it).
- No console errors at 375, 768, 1280 and 1440px; reduced motion shows the finished map with the parked car; tab order unchanged (name, Deventer, Bel Deventer, Vaassen, Bel Vaassen, Privacy).
- Before and after: `screenshots/hub-lesgebied-voor-na.png` (1440 x 900, 1280 x 800 and 375; local, `screenshots/` is git-ignored).

## Git

Work on a branch, the user merges. The first commit (setup files) is on `main`; the site was built on `claude/hub-page`, the neutral frame on `claude/hub-both-branches`, the map and the car on `claude/hub-kaart`, the smaller hub and Deventer's lesson area on `tweak/sabine-16-dec`. Commit messages in English. Never push (the user pushes).

## Launch TODOs

- New Netlify site from this repo (no build command, publish `.`).
- At launch: point `joophagen.nl` and `www.joophagen.nl` to this Netlify site (www redirects to the bare domain in Netlify's domain settings), move the Deventer site to `deventer.joophagen.nl`, then remove the noindex header block from `netlify.toml` here and in the Deventer repo.
- KvK number of Vaassen (footer of all three pages, JSON-LD), and opening hours if they should go in the JSON-LD.
- Confirm with Sabine: privacy questions for both branches to info@joophagen.nl, and who is named as responsible on the privacy page (now the Deventer address and KvK).
- Ask whether Vaassen has its logo as SVG: the page now uses a resize of the 1260px PNG from their site.
- Ask Sabine in which places Vaassen gives lessons (TODO above the map in `index.html`); its outline is still gemeente Epe. A new area for Vaassen: an `AREA`-like list and outline in `build.py`, and the caption under the map. Also ask whether Vaassen and Apeldoorn are lesson places or exam places (TODO above the labels).
- When CBS publishes a newer year of the municipality borders, `fetch.py` takes it by itself; run `fetch.py` and `build.py` again only if a border changed (Deventer and Epe have not changed in years).
