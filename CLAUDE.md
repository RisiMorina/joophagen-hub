# Verkeersschool Joop Hagen — hub (joophagen.nl)

One short static page where a visitor chooses between the two Joop Hagen driving schools, Deventer and Vaassen. It is a separate small site, not part of the Deventer site (that one lives in the repo `joophagen-website`; never change it from here). Plain HTML + CSS, no JavaScript, no build step.

## Client facts (confirmed by Eris, 14 December 2026)

| | Deventer | Vaassen |
|---|---|---|
| Address | Hunneperkade 42, 7418 BT Deventer | Emsterweg 102, 8171 PK Vaassen |
| Phone | 0570 63 50 36 (`tel:+31570635036`) | 0578 571 997 (`tel:+31578571997`) |
| Site the stop links to | https://deventer.joophagen.nl | https://joophagenvaassen.nl |
| KvK | 08114076 | TODO: unknown, Sabine gives it |

Name on both: "Verkeersschool Joop Hagen". Contact person: Sabine. Language: Dutch, "je" form. Privacy questions go to info@joophagen.nl (the Deventer address; TODO in `privacy.html`: check with Sabine that this also holds for Vaassen). Never put a TODO on the page, only in HTML comments. Don't add facts that were not given (no hours, no KvK, no claims for Vaassen).

## Files

```
/            index.html, privacy.html, 404.html, robots.txt, sitemap.xml, netlify.toml, CLAUDE.md
├─ css/      hub.css: every style, all three pages
├─ fonts/    overpass-latin-800, work-sans-latin-400 and -600 (woff2, from @fontsource 5.3.1) + their OFL licences
├─ images/   logo-joop-hagen-dun.svg (white, header), logo-joop-hagen.svg (dark, JSON-LD logo), favicon.png (the J), og-image.jpg
├─ docs/     og-image.html: the source of images/og-image.jpg (served, but noindex and not linked)
└─ screenshots/  before/after shots, git-ignored
```

There is no `/js`: the entrance and the hover are CSS. Add the folder only when something really needs a script.

The Deventer repo has no WebP of the logo, only the two SVGs, so those were copied. `logo-joop-hagen.svg` is used only as the JSON-LD `logo`.

## Design

- Family of the Deventer site: same navy header with the white logo and the orange hairline under it, same light grey page with the faint orange glow and dot grain, same route line, same compact navy-dark footer.
- Palette (`:root` in `css/hub.css`): `--navy` #23436B (header, place-name plates), `--navy-dark` #1A3352 (footer, plate hover), `--orange` #E17D00 (the road, the stop badges; ink on it is 5.5:1), `--orange-dark` #A85A00 (icons, focus rings on light), `--ink` #231F20 (text, badge rings, start dot), `--paper-dim` #F5F4F3 (page), `--text-soft` #5A5958 (street lines; 6.4:1). Change a colour AND its `-rgb` triplet.
- Type: Overpass 800 (H1, plates, footer name; Highway Gothic based, the road-sign face the Deventer site uses) and Work Sans 400/600. Served from `/fonts`, so the site makes no third-party request at all. Only these three weights are loaded; a new weight needs a new woff2 file and `@font-face`.
- Copy: H1 "Waar wil je lessen?", one line under it, nothing else above the choice.

### The fork (the one memorable element)

- One orange road (stroke 5, round caps and joins, rounded bends: the line of the Deventer hero route) that splits in two. Each branch ends in a stop: an orange badge with an ink ring and a pin, a place-name plate (the town name white on navy with a white line just inside the edge, like a Dutch plaatsnaambord) and the street. Badge + plate + street are ONE link to the branch site; under it a separate click-to-call link ("Bel Deventer" + number, phone icon, 48px high).
- Two drawings in `index.html`, one shown at a time:
  - `fork-svg--wide` (viewBox 620 x 360, from 700px): the road comes in from the start dot at the bottom left, runs right, goes up the middle and splits left (Deventer, line end 130,90) and right (Vaassen, 490,90). From 1100px the H1 is left and the fork right; from 1280px the fork is 740px wide and the stops are bigger (badge 72px, plate 1.75rem). Between 700 and 1099px the text is centred above it.
  - `fork-svg--narrow` (viewBox 343 x 540, below 700px): the road comes from the top, splits, Deventer ends at 89,150 on the left, Vaassen lower at 254,330 on the right, so the stops are stacked. The box is at most 420px wide.
- Each drawing has two full paths, start to stop (`.road--deventer`, `.road--vaassen`), which lie on top of each other along the shared part. The stops are HTML placed with `--x`/`--y` percentages of the line ends (`.stop--deventer`, `.stop--vaassen` in `hub.css`); the badge centre sits on the end. Moving a stop = change the path end AND the percentages.
- Entrance (CSS only, inside `prefers-reduced-motion: no-preference`): both paths draw from 0.1s for 1.2s (`stroke-dashoffset` with `pathLength="1"`, ease cubic-bezier(.65,0,.35,1)), the badges pop at 1.15s and 1.25s, the labels fade in 0.1s later. About 1.8s in all, on every load. `animation-fill-mode: backwards` only, so the hover transforms work afterwards. Reduced motion: the finished drawing at once (checked with a render 60ms after load).
- Pointing at a stop (hover or keyboard focus anywhere in it, CSS `:has()`): its road goes to stroke 8, the other road to opacity 0.3; the badge lifts 4px and the plate turns navy-dark.
- Tab order: logo, Deventer, Bel Deventer, Vaassen, Bel Vaassen, Privacy. Focus rings: orange-dark on light, white in the header and footer.

### Footer

Compact (161px at 1440): the name, both addresses (two columns on phones), then one line "© 2026 · KvK Deventer 08114076 · Privacy". The name was taken out of that last line on purpose (it already heads the footer, and sits in the logo and the subline).

## SEO and tech

- Title "Verkeersschool Joop Hagen | Deventer en Vaassen", one-sentence meta description, canonical and Open Graph on `https://joophagen.nl/` (they only resolve once the domain points here).
- JSON-LD in `index.html`: an `Organization` with two `LocalBusiness` in `subOrganization` (name, url, telephone, address; KvK only for Deventer). schema.org has no `DrivingSchool` type (schema.org/DrivingSchool is a 404), so LocalBusiness it is.
- Share image `images/og-image.jpg` (1200 x 630, 40 KB): navy, white logo, the fork with "Deventer" and "Vaassen" plates. Remake it from `docs/og-image.html` (the command is in its head comment; headless Edge, then save as JPG).
- `404.html` uses root paths (`/css/hub.css`), because Netlify serves it for every missing address.
- `netlify.toml`: publishes the root, sends `X-Robots-Tag: noindex, nofollow` (preview), caches `/fonts/*` for a year.

## Checked (14 December 2026)

- 320, 375, 414, 699, 700, 768, 1100, 1280 and 1440px: no sideways scroll; every label, street and phone link at least 33px from the roads and at least 34px from the other town's labels (320px is the tightest); the call links are 48px high. 1280 x 800 and 1440 x 900 fit on one screen; a 375 x 812 phone is 1041px (1.3 screens) with both stops on the first screen.
- Lighthouse mobile (local server): 100 / 100 / 100 / 100, LCP 1.5s, CLS 0. On Netlify the SEO score drops while the noindex header is on; that is expected.
- Network: only the site's own files (HTML, CSS, logo, three fonts).

## Git

Work on a branch, the user merges. The first commit (setup files) is on `main`; the site itself was built on `claude/hub-page`. Commit messages in English. Never push (the user pushes).

## Launch TODOs

- Create the GitHub repo `RisiMorina/joophagen-hub`, push `main` and the work branch, merge.
- New Netlify site from this repo (no build command, publish `.`).
- At launch: point `joophagen.nl` and `www.joophagen.nl` to this Netlify site (www redirects to the bare domain in Netlify's domain settings), move the Deventer site to `deventer.joophagen.nl`, then remove the noindex header block from `netlify.toml` here and in the Deventer repo.
- KvK number of Vaassen (footer of all three pages, JSON-LD), and opening hours if they should go in the JSON-LD.
- Confirm with Sabine: privacy questions for both branches to info@joophagen.nl.
