# Verkeersschool Joop Hagen — hub (joophagen.nl)

One short static page where a visitor chooses between the two Joop Hagen driving schools, Deventer and Vaassen. It is a separate small site, not part of the Deventer site (that one lives in the repo `joophagen-website`; never change it from here). Plain HTML + CSS, no JavaScript, no build step.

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
├─ images/   logos (below), favicon.svg + favicon.png (the fork in ink), og-image.jpg
├─ docs/     og-image.html: the source of images/og-image.jpg (served, but noindex and not linked)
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

The hub is the front door of BOTH schools. In its first version it wore the Deventer look (navy header with the white Deventer logo, orange accents, a navy footer), so it felt like the Deventer site's front door. Since 14 December 2026 the frame belongs to neither: a white header with the name "Verkeersschool Joop Hagen" as text in Overpass 800 (not a branch logo) and a thin light-grey line under it, a plain white page (no orange glow, no dot grain), an ink footer with white text, and a favicon of the road fork in ink. Only the road branches and the stops carry a school's colours, so each stop is clearly its own school at a glance. Keep it that way: no branch colour, logo or claim in the header, footer, 404 or privacy page. (The legal line says "KvK Deventer" because that number is Deventer's.)

### Palette (`:root` in `css/hub.css`)

| Variable | Hex | Use |
|---|---|---|
| `--ink` | #231F20 | text, the shared trunk of the road, start dot, footer background, every focus ring on white |
| `--paper` | #FFFFFF | header and page |
| `--line` | #E4E4E4 | the line under the header |
| `--text-soft` | #5A5958 | streets and phone numbers (7:1 on white) |
| `--orange` | #E17D00 | Deventer: its road branch and badge (shapes only; ink on it is 5.5:1) |
| `--orange-dark` | #A85A00 | Deventer: phone icon (5.1:1 on white) |
| `--navy` / `--navy-dark` | #23436B / #1A3352 | Deventer: place-name plate / its hover |
| `--red` | #FF0000 | Vaassen: its road branch and badge. Only 4.0:1 on white, so shapes only, never small text or icons |
| `--red-dark` | #C80000 | Vaassen: phone icon (6.1:1 on white) |
| `--slate` / `--slate-dark` | #1D252D / #000000 | Vaassen: place-name plate, badge ring and pin / plate hover |

Only `--ink` has an `-rgb` triplet (`--ink-rgb`, for shadows); change both together. Each stop maps these onto its own variables (`--brand`, `--brand-ink`, `--plate`, `--plate-hover`, `--icon`, `--logo-h`) in `.stop--deventer` and `.stop--vaassen`, so a colour change happens in one place.

Type: Overpass 800 (H1, the header name, plates, footer name; Highway Gothic based, the road-sign face the Deventer site uses) and Work Sans 400/600. Served from `/fonts`, so the site makes no third-party request at all. Only these three weights are loaded; a new weight needs a new woff2 file and `@font-face`.

Copy: H1 "Waar wil je lessen?", one line under it, nothing else above the choice.

### The fork (the one memorable element)

- One road (stroke 5, round caps and joins, rounded bends: the line of the Deventer hero route) that splits in two. The shared trunk, from the start dot to the split, is ink. From the split each branch is in its school's colour: orange to Deventer, red to Vaassen.
- Each branch ends in a stop: a badge in the branch colour with a dark ring and pin, the branch's own logo, a place-name plate in the branch's dark colour (white letters with a white line just inside the edge, like a Dutch plaatsnaambord: navy for Deventer, #1D252D for Vaassen) and the street. Badge + logo + plate + street are ONE link to the branch site (the logo has `alt=""`, the link reads "Deventer Hunneperkade 42"); under it a separate click-to-call link ("Bel Deventer" + number, phone icon in the branch's dark colour, 48px high).
- Logo heights: Deventer 40px (a wide wordmark), Vaassen 44px from 700px and 48px from 1280px, so both weigh about the same; on phones 32 and 36px. Both sit centred in a slot of the same height (`--logo-slot`: 44px, 48px from 1280px, 36px on phones), so the two plates line up.
- Two drawings in `index.html`, one shown at a time:
  - `fork-svg--wide` (viewBox 620 x 360, from 700px): the road comes in from the start dot at the bottom left, runs right, goes up the middle and splits at (310, 138) left (Deventer, line end 130,90) and right (Vaassen, 490,90). From 1100px the H1 is left and the fork right; from 1280px the fork is 740px wide and the stops are bigger (badge 72px, plate 1.75rem). Between 700 and 1099px the text is centred above it.
  - `fork-svg--narrow` (viewBox 343 x 540, below 700px): the road comes from the top and splits at (171.5, 48); Deventer ends at 89,150 on the left, Vaassen lower at 254,330 on the right, so the stops are stacked. The box is at most 420px wide, with 16px below it (at 320px the Vaassen phone link hangs 26px below the box).
- Each drawing has three paths: `.road--trunk` (start dot to the split) and `.road--deventer` / `.road--vaassen` (split to the line end). Each branch is clipped to its own side of the split (`clipPath` `side-w-*` / `side-n-*`), so where the two leave the trunk together the line is half orange, half red instead of red lying on top of orange. The trunk is painted last, so its round cap sits on top at the split.
- The stops are HTML placed with `--x`/`--y` percentages of the line ends (`.stop--deventer`, `.stop--vaassen` in `hub.css`); the badge centre sits on the end. Moving a stop = change the path end, the percentages AND the `pathLength` values (below).
- Entrance (CSS only, inside `prefers-reduced-motion: no-preference`): the road draws from the start dot for 1.2s from 0.1s (ease cubic-bezier(.65,0,.35,1)), the badges pop at 1.15s and 1.25s, the logos and labels fade in 0.15s later. About 1.8s in all, on every load. All three paths run the same keyframes (`stroke-dashoffset` 1 to 0) and still draw as ONE line: `pathLength` counts each path in units of the whole route from the start to that stop (= 1). Wide: trunk 0.688 (dash 1), each branch 0.312 with `--dash: 0.312` (the dash equals the branch's `pathLength`), so a branch starts showing exactly when the trunk is complete. Narrow: the routes differ in length; trunk 0.1013 (measured on the longer Vaassen route, which drew the trunk before too), Deventer branch 0.8052, Vaassen branch 0.8987. After changing a path: `pathLength` = its length / the length of the whole route to that stop, and a branch's `--dash` = its `pathLength`. `animation-fill-mode: backwards` only, so the hover works afterwards. Reduced motion: the finished drawing at once (checked with a render 60ms after load).
- Pointing at a stop (hover or keyboard focus anywhere in it, CSS `:has()`): its branch and the trunk go to stroke 8, the other branch to opacity 0.3; the badge lifts 4px and the plate turns its darker shade.
- Tab order: the name in the header, Deventer, Bel Deventer, Vaassen, Bel Vaassen, Privacy. Focus rings: ink on white, white in the footer.

### Footer

Compact (161px at 1440), ink with white text: the name, both addresses (two columns on phones), then one line "© 2026 · KvK Deventer 08114076 · Privacy". The name is not repeated in that last line on purpose (it already heads the footer).

## SEO and tech

- Title "Verkeersschool Joop Hagen | Deventer en Vaassen", one-sentence meta description, canonical and Open Graph on `https://joophagen.nl/` (they only resolve once the domain points here). `theme-color` is white, like the header.
- JSON-LD in `index.html`: an `Organization` (no `logo`: neither branch logo stands for both) with two `LocalBusiness` in `subOrganization` (name, url, logo, telephone, address; KvK only for Deventer). Deventer's `logo` is `logo-deventer-donker.svg`, Vaassen's `logo-vaassen.png`, both on joophagen.nl. schema.org has no `DrivingSchool` type (schema.org/DrivingSchool is a 404), so LocalBusiness it is.
- Share image `images/og-image.jpg` (1200 x 630, 45 KB): light grey (#F5F5F5), the name as text top left, the ink trunk splitting into the orange branch with the navy "Deventer" plate and the red branch with the dark grey "Vaassen" plate. No logos on it. Remake it from `docs/og-image.html` (the command is in its head comment; headless Chrome or Edge, then save as JPG).
- Favicon: `favicon.svg` (the fork in ink on a white rounded square, so it shows on dark tabs too) plus `favicon.png` (192 x 192, white, also the apple-touch-icon).
- `404.html` uses root paths (`/css/hub.css`), because Netlify serves it for every missing address.
- `netlify.toml`: publishes the root, sends `X-Robots-Tag: noindex, nofollow` (preview), caches `/fonts/*` for a year.

## Checked (14 December 2026, after the neutral frame)

- 320, 375, 414, 699, 700, 768, 1100, 1280 and 1440px: no sideways scroll; every logo, plate, street and phone link at least 23px from the roads (the tightest is the Deventer phone link above the bottom road at 700 to 1279px; 42px and more from 1280px, 33px and more on phones) and at least 15px from the other town's parts (320px, Deventer phone link to the Vaassen logo; 44px at 375). At 320px the Deventer logo is 14px from the left edge of the screen. The two plates line up at every width from 700px. Call links are 48px high.
- 1280 x 800, 1440 x 900, 1100 x 760 and 768 x 1024 fit on one screen. A 375 x 812 phone is 1028px (1.27 screens) and both stops are on the first screen: the Vaassen phone link ends at 759px.
- Hover and keyboard focus: the trunk and the chosen branch go to 8, the other branch to 0.3; focus rings visible (ink) on every link.
- Lighthouse mobile (local server): 100 / 100 / 100 / 100, LCP 1.7s, CLS 0. On Netlify the SEO score drops while the noindex header is on; that is expected.
- Network: only the site's own files (HTML, CSS, the two branch logos, three fonts, favicon).

## Git

Work on a branch, the user merges. The first commit (setup files) is on `main`; the site was built on `claude/hub-page`, the neutral frame on `claude/hub-both-branches`. Commit messages in English. Never push (the user pushes).

## Launch TODOs

- New Netlify site from this repo (no build command, publish `.`).
- At launch: point `joophagen.nl` and `www.joophagen.nl` to this Netlify site (www redirects to the bare domain in Netlify's domain settings), move the Deventer site to `deventer.joophagen.nl`, then remove the noindex header block from `netlify.toml` here and in the Deventer repo.
- KvK number of Vaassen (footer of all three pages, JSON-LD), and opening hours if they should go in the JSON-LD.
- Confirm with Sabine: privacy questions for both branches to info@joophagen.nl, and who is named as responsible on the privacy page (now the Deventer address and KvK).
- Ask whether Vaassen has its logo as SVG: the page now uses a resize of the 1260px PNG from their site.
