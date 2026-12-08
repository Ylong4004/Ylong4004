# Repository research / 资料核实

Research date: **2026-12-08**. Sources were read directly through GitHub's
public profile pages and Contents API. This is content research, not a full
code audit. All six repositories use `main` at the time of reading.

| Source | Verified positioning and features | Copy boundary |
| --- | --- | --- |
| [Ylong4004](https://github.com/Ylong4004) | Public display name Ylong; Minecraft and creator-tool repositories. | No education, age, employer, career, or award claims. |
| [FimelStudio](https://github.com/FimelStudio) | Public studio organization; links to studiofimel.com. | The user's stated collaboration is used; private membership or a founder title is not inferred. |
| [BBS MCP README](https://github.com/Ylong4004/bbs-mcp/blob/main/README.md) | Java Fabric extension + Python MCP Server. Direct BBS FS APIs; AI-assisted motion, batch keyframes, FK/IK, PNG render feedback, native editable timelines. | The motion exchange format reserves adapter entry points; it does not establish shipped live video motion capture. |
| [Simple Replay README](https://github.com/Ylong4004/Simple-Replay-Datapack/blob/main/README.md) | Pure mcfunction datapack. Player position, view, pose, equipment, fire and swing frames; mannequin or entity playback; up to eight synchronized players; delta-frame storage. | Does not record/replay block placement, destruction, or container changes. |
| [OBJ Cubizer README](https://github.com/Ylong4004/minecraft_obj_cubizer/blob/main/README.md) | JavaScript Blockbench desktop plugin. OBJ + MTL + PNG to Java cubes; direct schematic/schem/litematic/NBT/MCA import; UV, grouping, range filters, structure preview. | Not a general-purpose mesh converter; desktop support does not imply Blockbench Web support. |
| [Fimel README](https://github.com/FimelStudio/Fimel/blob/main/README.md) | Official studio website for maps, datapacks, mods, and creator tools. React 19, TypeScript, Vite, Three.js, Tailwind CSS v4. Studio direction: gameplay, interactive experiences, mods, and creator workflows. | Promotional “top-tier” language is not converted into an objective ranking or personal achievement. |
| [Bingo × Don't Do It README](https://github.com/FimelStudio/bingo-but-dont-do-it/blob/main/README.md) | Kotlin/Java Fabric fusion of Yet Another Minecraft BINGO and Don't Do It. Hidden own clauses, opponent-visible clauses, shared team hearts. | Explicitly unofficial relative to upstream projects. |
| [Fimel Card README](https://github.com/FimelStudio/fimelcard-dp/blob/main/README.md) | Minecraft Java multiplayer card-table datapack. **24 games**, Chinese/English support, companion resource pack. Authors include Ylong and Cesmos. | Different games have different player counts; one entry remains in development. Do not claim all games are stable or all support 2–8 players. |

The Fimel website README still says Fimel Card cannot be publicly read. The
direct Card repository was readable and contains the detailed 24-game table;
its own README takes precedence for Card's current description.

The selected technologies describe technologies used in these projects, not
an assessment of proficiency or a claim of sole authorship for team projects.

The [treehey profile](https://github.com/treehey) and its
[profile README](https://github.com/treehey/treehey) were read as the reference.
It uses a contribution snake, external cards, trophies, and proficiency bars.
This implementation instead builds a project-specific pixel room and custom
contribution terrain. Reference artwork and personal information are not reused.

The scene palette is an artistic choice, not a claimed official Fimel brand
specification. In the v2 revision, the user supplied the actual FIMEL STUDIO PNG.
The original is retained in `assets/source/fimel-studio-original.png`; the room
and studio banner use its central wordmark without redrawing the letters.
The user also supplied a detailed animated pixel-room image as a visual-density
reference. The new room is original artwork, with local animation layers;
reference characters, logos, and source pixels are not copied.

## README blob identifiers

These are **file blob SHAs**, not repository commit IDs. Each identifies the
README content retrieved through GitHub's Contents API during this research.

| Repository | README blob SHA |
| --- | --- |
| Ylong4004/bbs-mcp | `a5f950e6eba54b253fa6feddbc578de96e745634` |
| Ylong4004/Simple-Replay-Datapack | `5a185e9cd33529b286908c00e9ea7dcd695c34e8` |
| Ylong4004/minecraft_obj_cubizer | `2773d34c12add07418a5bd6d9bf53efcbffbd203` |
| FimelStudio/Fimel | `00e4ae4030b0f9ab89dc958dd95c331f7967c527` |
| FimelStudio/bingo-but-dont-do-it | `93a150248ac8583cb00fe0aec06b04e3410fae8b` |
| FimelStudio/fimelcard-dp | `2bf7876c179a5bbbc7e4151d9931d11425449185` |

Action pins were checked against the official GitHub tag refs:
[checkout v4.2.2](https://github.com/actions/checkout/releases/tag/v4.2.2) and
[setup-python v5.6.0](https://github.com/actions/setup-python/releases/tag/v5.6.0).
They are pinned known releases, not a claim to use the latest release.

## Statistics

Contribution data comes from GitHub GraphQL when authenticated, with the
official public calendar as a fallback. Read public HTML for each calendar year
separately: an observed cross-year `from`/`to` request selected the year in `to`
and returned a single year's grid. Merge actual dated cells; require every day
in the requested 365-day interval. Missing cells are never silently zero-filled.

Daily tooltip counts are exact counts; intensity levels are not counts.
The displayed total is summed only when every recorded day has an exact count.
Failed refreshes preserve a matching verified cache or show an unknown state.
The terrain silhouette uses weekly intensity sums as decoration and is labeled
accordingly. It is not a commit counter or a measure of hours worked.
