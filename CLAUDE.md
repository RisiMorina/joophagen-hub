# Verkeersschool Joop Hagen — hub (joophagen.nl)

One short static page where a visitor chooses between the two Joop Hagen driving schools, Deventer and Vaassen. It is a separate small site, not part of the Deventer site (that one lives in the repo `joophagen-website`; never change it from here). Plain HTML + CSS, no JavaScript, no build step on deploy. The map is drawn once, offline, by the scripts in `docs/kaart/` and committed as inline SVG.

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
├─ images/   logos (below), favicon.svg + favicon.png (a road fork in ink), og-image.jpg
├─ docs/     og-image.html: the source of images/og-image.jpg (served, but noindex and not linked)
│  └─ kaart/ the map build: fetch.py, build.py, rd.py, two browser checks; data/ (downloads) is git-ignored
└─ screenshots/  before/after shots, git-ignored
```

Logos in `images/`, never redrawn or recoloured:

- `logo-deventer-donker.svg`: the Deventer logo for light backgrounds (white letters with an ink outline, orange "verkeersschool" tag and dot), copied from `joophagen-website` (there `logo-joop-hagen.svg`). In the Deventer stop and the Deventer JSON-LD `logo`.
- `logo-deventer-wit.svg`: the same for dark backgrounds (there `logo-joop-hagen-dun.svg`). Not used on the page since the header became neutral; kept for a dark use.
- `logo-vaassen.png`: the Vaassen logo exactly as joophagenvaassen.nl serves it in its header (`/wp-content/uploads/2015/03/joop-hagen.png`, 1260 x 512, RGB on white; that site has no SVG of it). Used as the Vaassen JSON-LD `logo`.
- `logo-vaassen.webp` (400 x 163) and `logo-vaassen-240.webp` (240 x 98): lossless resizes of that PNG for the page, chosen with `srcset` (lossy WebP smears the red edges). The PNG has a white background, which is one reason the page is white: on a grey page it would show as a box.

There is no `/js`: the entrance and the hover are CSS. Add the folder only when something really needs a script.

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
| `--orange` | #E17D00 | Deventer: the outline and fill of gemeente Deventer, and its badge (shapes only; ink on it is 5.5:1) |
| `--orange-dark` | #A85A00 | Deventer: phone icon (5.1:1 on white) |
| `--navy` / `--navy-dark` | #23436B / #1A3352 | Deventer: place-name plate / its hover |
| `--red` | #FF0000 | Vaassen: the outline and fill of gemeente Epe (Vaassen lies in Epe), and its badge. Only 4.0:1 on white, so shapes only, never small text or icons |
| `--red-dark` | #C80000 | Vaassen: phone icon (6.1:1 on white) |
| `--slate` / `--slate-dark` | #1D252D / #000000 | Vaassen: place-name plate, badge ring and pin / plate hover |

Map colours, used only in the svg rules of `hub.css`: the IJssel band #CCD8E2 (soft blue-grey), municipality borders #D4D4D4, town dots and the Zutphen arrow #9A9898. Town names are `--text-soft`.

Only `--ink` has an `-rgb` triplet (`--ink-rgb`, for shadows); change both together. Each stop maps these onto its own variables (`--brand`, `--brand-ink`, `--plate`, `--plate-hover`, `--icon`, `--logo-h`) in `.stop--deventer` and `.stop--vaassen`, so a colour change happens in one place.

Type: Overpass 800 (H1, the header name, plates, footer name; Highway Gothic based, the road-sign face the Deventer site uses) and Work Sans 400/600. Served from `/fonts`, so the site makes no third-party request at all. Only these three weights are loaded; a new weight needs a new woff2 file and `@font-face`.

Copy: H1 "Waar wil je lessen?", one line under it, nothing else above the choice.

### The map (the one memorable element)

Since 14 December 2026 (branch `claude/hub-kaart`) a real map of the area replaces the abstract road fork: Eris found the page too simple, and Deventer and Vaassen are about 15 km apart, so one map holds both and reads as "your local driving school, right here".

**What is on it** (line art on white; no terrain, shading or gradients):
- the borders of gemeente Deventer, Epe and their neighbours Apeldoorn, Voorst, Olst-Wijhe, Heerde, Raalte, Lochem and Rijssen-Holten as thin light-grey lines;
- the IJssel as a soft blue-grey band (6px, 4px on phones);
- the A1 and A50 as thin ink lines with small ink shields "A1" and "A50";
- small grey town names with a dot for Epe and Apeldoorn (left of the dot: the A50 runs just east of both), and "Zutphen" with an arrow down on the bottom edge, straight above the town (it lies south of the view; hidden on phones);
- gemeente Deventer outlined in orange and gemeente Epe in red, 2.5px, filled with the same colour at 8%.
- The caption under the map is one small line, "Gemeente Deventer en gemeente Epe", with "Kaartdata: © OpenStreetMap-bijdragers, CBS/PDOK" on the right (under it on phones). The outlines are the municipalities, NOT the lesson areas, and the page must not claim otherwise: the TODO in the comment above the map asks Sabine where each branch gives lessons, then the outline can follow that.

**How it is built** (`docs/kaart/`, run by hand, never on deploy):
1. `python docs/kaart/fetch.py` downloads once into `docs/kaart/data/` (git-ignored):
   - municipality borders: PDOK OGC API "CBS Gebiedsindelingen", collection `gemeente_niet_gegeneraliseerd`, the latest year it has (2025 on 14 December 2026; 2026 was not published yet), asked in RD (`crs=EPSG:28992`) within a bounding box around the area;
   - OpenStreetMap through the Overpass API: `waterway=river` named IJssel, `highway=motorway` with ref A1 or A50, and the `place` nodes of Deventer, Vaassen, Apeldoorn, Epe and Zutphen; converted to RD with `rd.py` (the approximation formulas of Schreutelkamp and Strang van Hees, about 1 m off, checked against PDOK);
   - the two addresses through the PDOK Locatieserver (`/bzk/locatieserver/search/v3_1/free`, `fq=type:adres`): Hunneperkade 42 at RD 208814, 474180 and Emsterweg 102 at RD 195265, 479174.
2. `python docs/kaart/build.py` (needs Node) keeps one carriageway per motorway (OSM has one way per direction; at this scale they are one line), joins the IJssel ways, then simplifies with mapshaper (0.8.23 through npx), in RD metres:
   ```
   npx -y mapshaper -i data/gemeenten.geojson -filter "['Deventer', 'Epe', 'Apeldoorn', 'Voorst', 'Olst-Wijhe', 'Heerde', 'Raalte', 'Lochem', 'Rijssen-Holten'].indexOf(naam) > -1" -simplify interval=40 keep-shapes -o data/gemeenten-s.geojson precision=1 force
   npx -y mapshaper -i data/gemeenten-s.geojson -lines -clip bbox=176000,466000,232770,494000 -o data/grenzen-s.geojson precision=1 force
   npx -y mapshaper -i data/lijnen.geojson -clip bbox=176000,466000,232770,494000 -simplify interval=40 -o data/lijnen-s.geojson precision=1 force
   ```
   The borders are made from the simplified polygons, so the grey lines and the coloured outlines share every point. 40 m is finer than a pixel at the widest map (about 35 m per px).
3. It writes between the `kaart:begin` / `kaart:end` marks: the svg and the town names and shields in `index.html`, the badge positions (`--bx`/`--by`) in `css/hub.css`, and the map and badge positions of the share image in `docs/og-image.html`. Never edit between the marks; change `build.py` (the view, the shield spots, which side a town name goes) and run it again. A clean rebuild from the downloads gives a byte-identical `index.html`.

- Projection: RD New (EPSG:28992) throughout. The page's view is RD 184800 to 223600 by 469200 to 490700 (38.8 x 21.5 km, both municipalities with a little room), drawn as an svg of 1940 x 1075 units of 20 m, y flipped. The svg path data is about 7 KB; `index.html` is 16 KB.
- Only geometry is svg; every line has `vector-effect: non-scaling-stroke`, so widths are screen pixels at any size. Town names and shields are HTML on top, placed with `--x`/`--y` in percent of the view, so their text size does not shrink with the map.
- `.map` is a CSS query container: the badges are placed in `cqw` of its width (`--bx`/`--by`, percent of the view; the height is the width / `--ratio` 1.8047), so they stay on the address at every size.

**The stops.** Each stop is still badge + logo + place-name plate + street as ONE link, and a separate "Bel ..." phone link (48px high), in its school's own style (badge in the brand colour with a dark ring and pin; plate navy for Deventer, #1D252D for Vaassen, white letters and a white line inside the edge; phone icon in the dark brand colour). The badge always stands on the real address, inside its own municipality.
- From 1100px the labels stand on the map, beside the badge on the side away from the other school (Deventer to the right, left-aligned; Vaassen to the left, right-aligned, phone icon on the right), inside the school's own municipality, so they never cover each other or an outline. `--gap` 36px from the badge centre, the top of the block `--dy` from the badge centre: Deventer -120px, Vaassen -98px, found with `scan-labels.js` (the clearance to the outline for every `--dy`). Below 1100px the map is too small for that (labels need about 26 px per km).
- Below 1100px only the badges stand on the map; the rest of each stop sits under it in two columns that follow the map: Vaassen left (west), Deventer right (east). The tab order stays Deventer first (the DOM order), so on those widths focus goes right, then left. The map is at most 800px wide there, so on a landscape tablet the stops start just under it. Below 700px the map runs edge to edge.
- Logos: Deventer 28px high (32px from 700px), Vaassen 34px (40px), in a slot of the same height (`--logo-slot`), so the plates line up. The Vaassen logo is an image on white; `mix-blend-mode: multiply` lets the map's tint show through that white where it stands on the map.
- Desktop: the H1 (3.2rem) and the line under it are left-aligned above the map, which takes the full container width (1112px). At 1440 x 900 the H1, the map and its caption fit on the first screen (the caption ends at 882px); the footer is below it.
- Pointing at a stop (hover or keyboard focus anywhere in it, CSS `:has()`): its municipality's fill goes to 18% and its outline to 4px, the other municipality steps back to opacity 0.35; the badge lifts 4px and the plate turns its darker shade. Focus: the ink ring goes round the link and round the badge too.
- Entrance (CSS only, inside `prefers-reduced-motion: no-preference`, about 1.8s, on every load): the map lines, town names and shields fade in (0.5s); the two outlines draw themselves from 0.3s (Epe 0.08s later) over 1.2s with the old ease cubic-bezier(.65,0,.35,1) (`pathLength="1"`, a dash of 1 whose offset goes from 1 to 0; the dash array is set only inside the keyframes, so at rest the line is solid), while their fill fades in from 0.9s; the badges pop at 1.3s and 1.38s, the labels fade in from 1.42s and 1.5s. `animation-fill-mode: backwards` only, so the hover works afterwards. Reduced motion: the finished map at once.
- Tab order: the name in the header, Deventer, Bel Deventer, Vaassen, Bel Vaassen, Privacy. Focus rings: ink on white, white in the footer.

### Footer

Compact (161px at 1440), ink with white text: the name, both addresses (two columns on phones), then one line "© 2026 · KvK Deventer 08114076 · Privacy". The name is not repeated in that last line on purpose (it already heads the footer).

## SEO and tech

- Title "Verkeersschool Joop Hagen | Deventer en Vaassen", one-sentence meta description, canonical and Open Graph on `https://joophagen.nl/` (they only resolve once the domain points here). `theme-color` is white, like the header.
- JSON-LD in `index.html`: an `Organization` (no `logo`: neither branch logo stands for both) with two `LocalBusiness` in `subOrganization` (name, url, logo, telephone, address; KvK only for Deventer). Deventer's `logo` is `logo-deventer-donker.svg`, Vaassen's `logo-vaassen.png`, both on joophagen.nl. schema.org has no `DrivingSchool` type (schema.org/DrivingSchool is a 404), so LocalBusiness it is.
- Share image `images/og-image.jpg` (1200 x 630, 66 KB): white, the name as text top left, under it a crop of the map from a wider view (`OG_VIEW` in `build.py`, so it fills the image) with both outlines, the badges on the addresses and the plates "Deventer" (navy) and "Vaassen" (dark grey) over them, each inside its own municipality. No logos, town names or shields on it. Remake it: run `build.py`, then render `docs/og-image.html` (the command is in its head comment; headless Chrome or Edge) and save it as JPG, quality 88.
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

## Git

Work on a branch, the user merges. The first commit (setup files) is on `main`; the site was built on `claude/hub-page`, the neutral frame on `claude/hub-both-branches`, the map on `claude/hub-kaart`. Commit messages in English. Never push (the user pushes).

## Launch TODOs

- New Netlify site from this repo (no build command, publish `.`).
- At launch: point `joophagen.nl` and `www.joophagen.nl` to this Netlify site (www redirects to the bare domain in Netlify's domain settings), move the Deventer site to `deventer.joophagen.nl`, then remove the noindex header block from `netlify.toml` here and in the Deventer repo.
- KvK number of Vaassen (footer of all three pages, JSON-LD), and opening hours if they should go in the JSON-LD.
- Confirm with Sabine: privacy questions for both branches to info@joophagen.nl, and who is named as responsible on the privacy page (now the Deventer address and KvK).
- Ask whether Vaassen has its logo as SVG: the page now uses a resize of the 1260px PNG from their site.
- Ask Sabine in which places each branch gives lessons (TODO above the map in `index.html`); the outlines now show the two municipalities, not lesson areas. A new area means new outlines in `build.py` (and the caption under the map).
- When CBS publishes a newer year of the municipality borders, `fetch.py` takes it by itself; run `fetch.py` and `build.py` again only if a border changed (Deventer and Epe have not changed in years).
