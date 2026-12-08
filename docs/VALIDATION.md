# Validation record / v2

Checked on **2026-12-08** using Python 3.9.13 and headless Microsoft Edge.
Daily SVG generation, activity updates, and CI remain Python-standard-library
only. Optional Node/Playwright tools export source crops and check animation.

## Deterministic and data checks

- `python scripts/generate.py --check`: all artwork matches current source
  pixels, settings, and generators.
- `python scripts/update_activity.py --offline --check`: contribution artwork
  matches its verified cache, without network access.
- `python scripts/validate.py`: valid SVG XML, viewBox, title/desc, image role,
  unique IDs, README references and alt text. No scripts, handlers, foreignObject,
  or external image/font references. Embedded images must be base64 PNG with
  a valid PNG signature. Static assets contain no animation declarations.
- `python -m unittest discover -s tests -v`: the 12 contribution-data regression
  tests remain in place, covering parsing, unknown values, cache ownership,
  GraphQL results, and cross-year calendar merging.
- There are **46 SVG assets**. The largest room asset is approximately **3.83 MB**,
  below the local 4.8 MB room/brand budget. Other SVGs retain a 500 KB budget.

The verified 365-day activity snapshot and its source/date remain unchanged by
the art revision. It is a dated snapshot, not an estimate or a current-number
guarantee. The updater refreshes it after publication and Actions activation.

## Motion checks

`npm run check:motion` checks both dark and light animated scenes in the browser.
It pauses the scene, advances one animation at a time, and compares screenshots
of the relevant region:

- Resting and alternate typing frames produce different hand pixels.
- Head pixels stay identical while the hand changes; the scene does not shake.
- Advancing the window cycle changes the exterior view.
- The central window mullion stays pixel-identical across that change.
- Advancing the wordmark scan changes the logo's highlight without redrawing it.
- Reduced motion leaves **zero running CSS animations** and hides alternate
  typing/window layers, leaving a complete baseline frame.

Generated inspection crops include `typing-dark-a.png`, `typing-dark-b.png`,
the corresponding light frames, and full room views at the opposite window phase.
These are visual regression evidence, not independent source artwork.

The actual README image embedding is also checked at 1100 px and 375 px in both
themes. All eight README images must load, media sources must select the correct
theme/device/static variant, and the page must have no horizontal overflow.
Ordinary-motion room images must visibly change between sampled frames.

The GitHub Markdown rendering API is an optional additional structure check;
local screenshots use its HTML when the request succeeds. Preview container
styling is approximate. Neither this check nor the image-mode browser checks
constitute a hosted, authenticated GitHub profile test.

## Scope

The PNG scene and two-pose animation frames were generated with the built-in
image tool. The original provided logo is retained unchanged; its wordmark
crop preserves the original pixels. Exact prompts are recorded in
`assets/source/provenance.json`.

The daily Actions workflows do not call an image-generation service or need an
API key. They regenerate SVG wrappers from committed PNG sources and refresh
real contribution data. The hosted workflows have not run during this local
session; write permissions and branch protection apply in the target repository.

## Preview files

- [Night room](previews/room-dark.png)
- [Daylight room](previews/room-light.png)
- [Night room with daytime window](previews/room-dark-opposite-window.png)
- [Typing pose A](previews/typing-dark-a.png) / [pose B](previews/typing-dark-b.png)
- [Desktop README](previews/readme-dark-desktop.png)
- [Mobile README](previews/readme-dark-mobile.png)

See [MAINTENANCE.md](MAINTENANCE.md) for source replacement, sprite export,
animation timing, and GitHub rendering details.
