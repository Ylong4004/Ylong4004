# Ylong's detailed pixel workshop / v2

## Art direction

The supplied room reference clarified the desired quality: dense, carefully
shaded pixel illustration, with an inhabited room and a character who actually
types. Version 2 replaces the simplified geometric illustration with a detailed
original raster scene and SVG animation layers.

The reference establishes detail density and atmosphere. Its gaming characters,
composition, and large pink symbol are not copied. The creator character is
fictional, not a portrait of Ylong.

The room connects to actual projects: an animation rig and keyframe timeline
for BBS MCP, a recording monitor for Simple Replay, a block and wireframe model
for OBJ Cubizer, and a card table for Fimel Card. Shelves, cables, fabric, notes,
plants, monitor light, and warm desk lighting provide the finer texture.

**Positioning remains:** Minecraft creator & toolmaker, working on datapack
systems, animation, modeling tools, and AI-assisted workflows with Fimel Studio.
No new career, achievement, or membership claims are introduced.

## Palette and type

| Token | Value | Role |
| --- | --- | --- |
| Midnight | `#0b1328` | Dark terminal, project panels, brand plaque |
| Slate | `#2d4262` | Panel edges and technical details |
| Paper | `#f4eddc` | Light theme surfaces |
| Grass | `#9ac878` | Minecraft props and active accents |
| Amber | `#edb86f` | Desk light and wood highlights |
| Cyan | `#7dc9c3` | Screen and animation accents |

The illustrations have their own fine color ramps and pixel texture. These
tokens unify surrounding assets; they are not an official Fimel brand palette.
The actual Fimel wordmark comes from the supplied PNG. README body text follows
GitHub's native typography; SVG technical lettering uses local monospace fonts.
Ylong's small room signature is drawn as pixel geometry.

## Asset architecture

- `assets/source/pixel-workshop-night.png`: original detailed night illustration.
- `assets/source/pixel-workshop-day.png`: matching daylight version.
- `*-typing.png`: localized alternate hand poses, generated for each palette.
- `fimel-studio-original.png`: the supplied logo, copied without modification.
- `assets/source/sprites/`: lossless window, hand, and wordmark crops.
- `assets/source/provenance.json`: the final four imagegen prompts and source
  relationships. Built-in image generation was used, without CLI/API fallback.
- `scripts/scene.py`: composes base art, brand, masks, and loop animation.
- `scripts/brand.py`: preserves the wordmark and adds a light scan using alpha.

The supplied logo has a transparent square canvas. The room plaque and standalone
wide banner use its central FIMEL / STUDIO wordmark, selected by a rectangular
crop, without redrawing the letterforms. The complete original stays in source.
`fimel-original-dark.svg` and its theme/static variants additionally animate
the complete original square artwork, including its original transparency.

PNG pixels are embedded directly inside each SVG as `data:image/png;base64`.
All assets are self-contained images; there is no external font/image fetch,
script, React runtime, foreignObject, or hover dependency. The raster base gives
the scene its fine texture; the SVG layers make it move without page scripts.

## Loops

| Layer | Default loop | Treatment |
| --- | --- | --- |
| Typing hand | 1.8 seconds | Discrete alternate hand frame; no cross-faded fingers |
| Window | 48 seconds | Day/night cross-fade restricted to four glass panes |
| Screen playhead | 8 seconds | Stepped motion along the animation timeline |
| Fimel wordmark | 12 seconds | Cyan/amber scan through the original alpha shape |
| Clouds | 22 seconds | A few pixel clouds drift within the window clip |
| Steam and warm light | 5–7 seconds | Low contrast decorative movement |

The head, body, chair, keyboard layout, and window frame remain stable. Only the
hand patch switches during typing. Browser tests compare those regions
separately, rather than treating any whole-image change as proof of typing.

The page theme selects a day or night room baseline. The window's day/night
loop is independent of that selection. Under reduced motion, it stays at the
selected baseline and the hand stays in its resting frame.

## Layout and accessibility

The hero is the main expressive element. The README retains its eight requested
sections; descriptions and links remain real Markdown text. The standalone
Fimel banner appears in the studio section. Project panels remain quieter so
the page reads as one personal workspace.

Desktop uses the complete 1672×941 scene at 960×540. Mobile uses a slightly
tighter focus crop (`viewBox="100 28 1450 890"`) at 480×295, preserving the
owner plaque, workstation, character, and part of the window/card-table area.
Small scene text is decorative and is not the only location of any important
project description or link.

Every image has an accessible title/description and README alt text. Separate
static hero, terminal, and brand assets are selected by reduced-motion sources;
the animated SVGs also disable all CSS animation under reduced motion.

Hero files are around 3.8 MB because they contain the detailed image pixels.
The local budget is 4.8 MB for room/brand assets and 500 KB for other SVGs.
Only the selected theme/device variant is loaded by the browser.

`<picture>` uses browser color preference, which may differ from a manually
chosen GitHub theme. Camo caching and client rendering remain environmental
variables; local checks do not establish a hosted GitHub profile test.

## Skills

The [Frontend Design Skill](skills/frontend-design/SKILL.md) guides composition,
palette, restraint around the hero, and screenshot critique. The installed
Imagegen skill was applied to the detailed room and targeted alternate poses.
The existing logo is preserved through code-based composition and animation.
