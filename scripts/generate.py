#!/usr/bin/env python3
"""Generate the original, dependency-free SVG artwork. Python 3.9+."""
import argparse
import json
from html import escape
from pathlib import Path

from scene import render_scene
from brand import render_brand, render_full_brand

ROOT = Path(__file__).resolve().parents[1]
PALETTES = {
    "dark": {"bg": "#0b1328", "panel": "#131f38", "edge": "#2d4262", "text": "#e8edf8", "muted": "#aabdd1"},
    "light": {"bg": "#f4eddc", "panel": "#e6ddc8", "edge": "#bdaf91", "text": "#28374c", "muted": "#52617a"},
}


def rect(x, y, w, h, fill, extra=""):
    return '<rect x="%s" y="%s" width="%s" height="%s" fill="%s" %s/>' % (x, y, w, h, fill, extra)


def text(x, y, content, size, color, extra=""):
    return '<text x="%s" y="%s" font-size="%s" fill="%s" %s>%s</text>' % (x, y, size, color, extra, escape(content))


def svg(width, height, title, desc, body, style=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s" role="img" aria-labelledby="title desc">\n'
            '<title id="title">%s</title><desc id="desc">%s</desc>\n'
            '<style>text{font-family:Consolas,Menlo,monospace}%s</style>\n%s\n</svg>\n') % (
                width, height, width, height, escape(title), escape(desc), style, body)


def terminal(profile, theme, mobile=False, animated=True):
    p = PALETTES[theme]
    w, h = (480, 180) if mobile else (960, 142)
    lines = profile["terminal"]
    b = rect(0, 0, w, h, p["bg"])
    b += rect(0, 0, 4, h, profile["palette"]["grass"])
    for i, color in enumerate(["#edb86f", "#9ac878", "#7dc9c3"]):
        b += rect(24 + i * 14, 18, 7, 7, color)
    b += text(80, 25, "~/" + profile["username"] + "/workshop", 12, p["muted"])
    # Only the decorative reveal is animated; all text is present in the file.
    y = 58
    for i, line in enumerate(lines):
        wrapped = [line]
        if mobile and len(line) > 38:
            cut = line.rfind(" ", 0, 38)
            wrapped = [line[:cut], "  " + line[cut + 1:]]
        for part in wrapped:
            b += '<g class="reveal">' + text(24, y, part, 15 if mobile else 17, p["text"] if i == 1 else p["muted"]) + '</g>'
            y += 23 if mobile else 29
    b += rect(w - 32, h - 28, 8, 12, profile["palette"]["grass"], 'class="cursor"')
    style = ""
    if animated:
        style = ('.reveal{animation:type 2.4s steps(36,end) 1 both}.cursor{animation:blink 1.4s steps(2,end) infinite}'
                 '@keyframes type{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}'
                 '@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}'
                 '@media(prefers-reduced-motion:reduce){.reveal,.cursor{animation:none!important;clip-path:none!important;opacity:1!important}}')
    return svg(w, h, profile["name"] + "'s terminal", " ".join(lines), b, style)


def divider(profile, theme):
    p = PALETTES[theme]
    b = rect(0, 16, 960, 2, p["edge"])
    for x, height in [(0, 8), (8, 16), (16, 12), (24, 20), (32, 12), (40, 8)]:
        b += rect(x, 24 - height, 8, height, profile["palette"]["forest"])
        b += rect(x, 24 - height, 8, 4, profile["palette"]["grass"])
    for x in range(904, 952, 16):
        b += rect(x, 12, 8, 8, p["edge"])
    return svg(960, 32, "Pixel grass divider", "A small grassy block edge joins a quiet pixel line.", b)


def project_art(kind, palette):
    """Miniature workbenches, each representing one actual project."""
    forest, grass, amber, cyan = [palette[k] for k in ("forest", "grass", "amber", "cyan")]
    ink = "#192d2b"
    b = rect(12, 96, 180, 8, "#9c6949") + rect(20, 104, 8, 20, "#724d37") + rect(176, 104, 8, 20, "#724d37")
    if kind == "animation":
        b += rect(24, 0, 152, 88, "#456455") + rect(30, 6, 140, 74, ink)
        b += rect(90, 88, 20, 8, "#456455")
        # Skeletal pose, native timeline and keyframe diamonds.
        b += rect(94, 16, 14, 14, amber) + rect(98, 30, 6, 25, cyan)
        b += '<path d="M100 36L79 26M100 36L120 20M101 52L84 64M101 52L118 63" fill="none" stroke="%s" stroke-width="5"/>' % cyan
        b += rect(38, 69, 124, 2, forest)
        for x in [46, 72, 110, 145]:
            b += '<path d="M%s 65l4 5-4 5-4-5z" fill="%s"/>' % (x, amber)
        b += rect(128, 12, 3, 63, grass)
    elif kind == "replay":
        b += rect(24, 3, 152, 81, "#456455") + rect(30, 9, 140, 69, ink)
        for x, opacity in [(48, ".25"), (80, ".5"), (112, "1")]:
            b += '<g opacity="%s">' % opacity
            b += rect(x, 21, 12, 12, amber) + rect(x - 2, 33, 16, 19, cyan)
            b += rect(x - 2, 52, 6, 15, forest) + rect(x + 8, 52, 6, 15, forest) + '</g>'
        b += rect(90, 84, 20, 12, "#456455")
        b += rect(36, 71, 118, 3, forest) + rect(36, 71, 72, 3, cyan)
        b += rect(153, 15, 6, 6, "#edb86f")
    else:
        for x in range(32, 174, 20):
            b += '<path d="M%s 86l42-22M%s 86l-42-22" stroke="%s" stroke-width="1"/>' % (x, x, forest)
        b += '<path d="M65 38l37-20 38 20-38 20z" fill="%s"/>' % grass
        b += '<path d="M65 38v40l37 20V58z" fill="%s"/>' % forest
        b += '<path d="M102 58l38-20v40l-38 20z" fill="#9c6949"/>'
        b += '<path d="M65 38l37 20 38-20M102 58v40" fill="none" stroke="%s" stroke-width="2"/>' % ink
        for x, y in [(61, 34), (98, 14), (136, 34), (98, 54), (61, 74), (136, 74), (98, 94)]:
            b += rect(x, y, 7, 7, cyan)
    return '<g shape-rendering="crispEdges">' + b + '</g>'


def project_card(project, profile, theme, mobile=False):
    p = PALETTES[theme]
    w, h = (480, 206) if mobile else (960, 174)
    b = rect(0, 0, w, h, p["bg"])
    b += rect(0, 0, 5, h, profile["palette"]["forest"])
    b += rect(5, h - 4, w - 5, 4, p["edge"])
    if mobile:
        b += '<g transform="translate(304 8) scale(.72)">' + project_art(project["kind"], profile["palette"]) + '</g>'
        title = project["name"]
        lines = [title] if len(title) <= 16 else (['Simple Replay', 'Datapack'] if project["kind"] == 'replay' else ['Minecraft OBJ', 'Cubizer'])
        for i, line in enumerate(lines):
            b += text(24, 44 + 31 * i, line, 26, p["text"], 'font-weight="700"')
        b += text(24, 136, project["caption"], 16, p["text"])
        b += text(24, 173, " / ".join(project["tags"]), 12, p["muted"])
    else:
        b += text(32, 49, project["name"], 29, p["text"], 'font-weight="700"')
        b += text(32, 84, project["caption"], 18, p["text"])
        b += text(32, 126, " / ".join(project["tags"]), 15, p["muted"])
        b += '<g transform="translate(724 20)">' + project_art(project["kind"], profile["palette"]) + '</g>'
    return svg(w, h, project["name"], project["caption"] + ". " + ", ".join(project["tags"]), b)


def outputs(profile):
    result = {}
    for theme in PALETTES:
        for mobile in (False, True):
            suffix = "-mobile" if mobile else ""
            for animated in (True, False):
                motion = "" if animated else "-static"
                result['room-%s%s%s.svg' % (theme, suffix, motion)] = render_scene(profile, theme, mobile, animated)
                result['fimel-%s%s%s.svg' % (theme, suffix, motion)] = render_brand(profile, theme, animated, mobile)
                result['terminal-%s%s%s.svg' % (theme, suffix, motion)] = terminal(profile, theme, mobile, animated)
            for project in profile["projects"]:
                result['project-%s-%s%s.svg' % (project["id"], theme, suffix)] = project_card(project, profile, theme, mobile)
        result['divider-%s.svg' % theme] = divider(profile, theme)
        for animated in (True,False):
            suffix='' if animated else '-static'
            result['fimel-original-%s%s.svg' % (theme,suffix)] = render_full_brand(profile,theme,animated)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if tracked artwork differs; never writes.')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'assets' / 'generated')
    args = parser.parse_args()
    profile = json.loads((ROOT / 'profile.json').read_text(encoding='utf-8'))
    mismatches = []
    if not args.check:
        args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, content in outputs(profile).items():
        path = args.output_dir / name
        if args.check:
            if not path.exists() or path.read_text(encoding='utf-8') != content:
                mismatches.append(name)
        else:
            with path.open('w', encoding='utf-8', newline='\n') as handle:
                handle.write(content)
    if mismatches:
        raise SystemExit('Outdated artwork. Run python scripts/generate.py: ' + ', '.join(mismatches))
    print('Artwork is current.' if args.check else 'Generated original room, terminal, dividers, and project workbenches.')


if __name__ == '__main__':
    main()
