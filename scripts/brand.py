"""Animate the supplied Fimel wordmark without redrawing the brand."""
import base64
from functools import lru_cache
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=12)
def png_uri(relative):
    path = (ROOT / relative).resolve()
    if ROOT not in path.parents:
        raise ValueError('Artwork must stay inside the repository.')
    data = path.read_bytes()
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError('Expected a PNG artwork source: ' + relative)
    return 'data:image/png;base64,' + base64.b64encode(data).decode('ascii')


def brand_layers(profile, x, y, width, height, namespace='brand', source=None):
    """One embedded image, reused for original ink, alpha mask, and halo."""
    uri = png_uri(source or profile['artwork']['logo'])
    return ('''<defs>
<image id="{n}-art" x="{x}" y="{y}" width="{w}" height="{h}" href="{uri}" preserveAspectRatio="xMidYMid meet"/>
<mask id="{n}-mask" x="{x}" y="{y}" width="{w}" height="{h}" maskUnits="userSpaceOnUse" style="mask-type:alpha"><use href="#{n}-art"/></mask>
<filter id="{n}-halo" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="2"/></filter>
</defs>
<g class="brand-glow" opacity=".22" filter="url(#{n}-halo)"><use href="#{n}-art"/></g>
<use href="#{n}-art"/>
<g mask="url(#{n}-mask)"><g class="brand-scan" opacity="0"><rect x="{x}" y="{scan_y}" width="{w}" height="8" fill="#7be0e6"/><rect x="{x}" y="{scan_y2}" width="{w}" height="2" fill="#fff0c7"/></g></g>
''').format(n=namespace,x=x,y=y,w=width,h=height,uri=uri,scan_y=y-14,scan_y2=y-6)


def brand_css(seconds=12, distance=190):
    return ('.brand-scan{animation:brand-scan %ss steps(54,end) infinite}'
            '.brand-glow{animation:brand-glow 6s ease-in-out infinite}'
            '@keyframes brand-scan{0%%,15%%{transform:translateY(0);opacity:0}18%%{opacity:.5}58%%{transform:translateY(%spx);opacity:.5}59%%,100%%{transform:translateY(%spx);opacity:0}}'
            '@keyframes brand-glow{0%%,100%%{opacity:.12}50%%{opacity:.3}}') % (seconds,distance,distance)


def render_brand(profile, theme='dark', animated=True, mobile=False):
    w,h = (480,190) if mobile else (960,224)
    bg,edge,text,muted = ('#0b1328','#2d4262','#e8edf8','#aabdd1') if theme=='dark' else ('#f4eddc','#bdaf91','#28374c','#52617a')
    b='<path d="M8 0H%sV8H%sV%sH%sV%sH8V%sH0V8H8Z" fill="%s"/>'%(w-8,w,h-8,w-8,h,h-8,bg)
    if mobile:
        b+='<path d="M24 18H456V146H24Z" fill="#0b1328" stroke="%s"/>'%edge
        b+=brand_layers(profile,80,26,320,122)
        b+='<text x="240" y="172" text-anchor="middle" font-size="13" fill="%s">Minecraft ideas, built together.</text>'%muted
    else:
        b+='<path d="M20 20H468V204H20Z" fill="#0b1328" stroke="%s"/>'%edge
        b+=brand_layers(profile,44,32,400,152)
        b+='<text x="520" y="83" font-size="28" font-weight="700" fill="%s">Built together.</text>'%text
        b+='<text x="520" y="120" font-size="17" fill="%s">Gameplay. Mods. Creator tools.</text>'%muted
        b+='<path d="M520 154h36v8h44v-8h54" fill="none" stroke="#82bba5" stroke-width="2"/>'
        b+='<text x="520" y="189" font-size="13" fill="%s">From blocks to shared experiences.</text>'%muted
    b+='<path d="M16 34V16h24M%s 34V16h-24M16 %sV%sh24M%s %sV%sh-24" fill="none" stroke="%s" stroke-width="2"/>'%(w-16,h-34,h-16,w-16,h-34,h-16,edge)
    css='text{font-family:Consolas,Menlo,monospace}image{image-rendering:pixelated}'
    if animated:
        css+=brand_css(profile['artwork'].get('logo_seconds',12),160)
        css+='@media(prefers-reduced-motion:reduce){.brand-scan,.brand-glow{animation:none!important}.brand-scan{opacity:0!important}.brand-glow{opacity:.15!important}}'
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s" role="img" aria-labelledby="title desc"><title id="title">%s</title><desc id="desc">The supplied Fimel Studio wordmark, preserved from the original PNG, with a subtle light scan. Decorative motion stops under reduced motion.</desc><style>%s</style>%s</svg>\n'%(w,h,w,h,escape(profile['studio']['name']),css,b)


def render_full_brand(profile, theme='dark', animated=True):
    """Full original square canvas, including its original transparency."""
    bg='#0b1328' if theme=='dark' else '#f4eddc'
    b='<rect width="640" height="640" fill="'+bg+'"/><rect x="12" y="12" width="616" height="616" fill="#0b1328"/>'
    b+=brand_layers(profile,20,20,600,600,'full-brand',profile['artwork'].get('logo_original','assets/source/fimel-studio-original.png'))
    css='image{image-rendering:pixelated}'
    if animated:
        css+=brand_css(profile['artwork'].get('logo_seconds',12),630)
        css+='@media(prefers-reduced-motion:reduce){.brand-scan,.brand-glow{animation:none!important}.brand-scan{opacity:0!important}.brand-glow{opacity:.15!important}}'
    return '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="640" viewBox="0 0 640 640" role="img" aria-labelledby="title desc"><title id="title">Fimel Studio — full original logo</title><desc id="desc">The complete supplied PNG with its original lettering, square canvas and transparency, animated with a gentle light scan.</desc><style>'+css+'</style>'+b+'</svg>\n'
