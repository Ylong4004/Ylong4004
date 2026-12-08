"""Fine pixel-art room with actual typing frames and a day/night window.

The source illustrations are approved imagegen outputs. SVG supplies all motion;
the daily generator is deterministic and never calls an image-generation API.
"""
from html import escape
from brand import png_uri, brand_layers, brand_css

PIXEL_NAME = {
    'Y':['10001','10001','01010','00100','00100','00100','00100'],
    'l':['110','010','010','010','010','010','111'],
    'o':['00000','00000','01110','10001','10001','10001','01110'],
    'n':['00000','00000','11110','10001','10001','10001','10001'],
    'g':['00000','01111','10001','10001','01111','00001','01110'],
}


def pixel_name(name):
    if name!='Ylong':
        return '<text x="118" y="270" font-size="32" fill="#cce7e9">'+escape(name)+'</text>'
    result=[]; x=118; scale=4
    for letter in name:
        for y,row in enumerate(PIXEL_NAME[letter]):
            for i,bit in enumerate(row):
                if bit=='1': result.append('<rect x="%s" y="%s" width="4" height="4" fill="#c4e7e7"/>'%(x+i*scale,246+y*scale))
        x+=(len(PIXEL_NAME[letter][0])+1)*scale
    return ''.join(result)


def motion_css(art):
    return ('''
.typing{animation:typing %(typing)ss steps(1,end) infinite}
.window-cycle{animation:day-night %(day)ss linear infinite}
.cloud{animation:cloud-drift 22s steps(32,end) infinite}
.playhead{animation:playhead %(playhead)ss steps(42,end) infinite}
.key-a{animation:key-a 1.8s steps(1,end) infinite}
.key-b{animation:key-a 1.8s steps(1,end) -.5s infinite}
.steam{animation:steam 5s steps(18,end) infinite}
.dust{animation:dust 9s linear infinite}
.lamp{animation:lamp 7s ease-in-out infinite}
@keyframes typing{0%%,18%%{opacity:0}19%%,28%%{opacity:1}29%%,43%%{opacity:0}44%%,54%%{opacity:1}55%%,72%%{opacity:0}73%%,83%%{opacity:1}84%%,100%%{opacity:0}}
@keyframes day-night{0%%,15%%{opacity:0}30%%,58%%{opacity:1}75%%,100%%{opacity:0}}
@keyframes cloud-drift{0%%,100%%{transform:translateX(0)}50%%{transform:translateX(22px)}}
@keyframes playhead{0%%{transform:translateX(0)}95%%,100%%{transform:translateX(202px)}}
@keyframes key-a{0%%,18%%,29%%,43%%,55%%,72%%,84%%,100%%{opacity:0}19%%,28%%,44%%,54%%,73%%,83%%{opacity:.75}}
@keyframes steam{0%%{transform:translate(0,8px);opacity:0}20%%{opacity:.25}80%%{opacity:.12}100%%{transform:translate(5px,-15px);opacity:0}}
@keyframes dust{0%%,100%%{transform:translate(0,0);opacity:.2}50%%{transform:translate(4px,-7px);opacity:.48}}
@keyframes lamp{0%%,100%%{opacity:.035}50%%{opacity:.075}}
''' % dict(typing=art.get('typing_seconds',1.8),day=art.get('day_night_seconds',48),playhead=art.get('playhead_seconds',8))) + brand_css(art.get('logo_seconds',12),180) + '''
@media(prefers-reduced-motion:reduce){
  .typing,.window-cycle,.cloud,.playhead,.key-a,.key-b,.steam,.dust,.lamp,.brand-scan,.brand-glow{animation:none!important}
  .typing,.window-cycle,.key-a,.key-b,.steam,.brand-scan{opacity:0!important}
  .playhead{transform:none!important}.cloud{transform:none!important}
  .dust{opacity:.25!important}.lamp{opacity:.035!important}.brand-glow{opacity:.15!important}
}'''


def render_scene(profile, theme='dark', mobile=False, animated=True):
    art=profile['artwork']; is_dark=theme=='dark'
    # Wider than a portrait crop: character + screens + some window stay in view.
    view='100 28 1450 890' if mobile else '0 0 1672 941'
    width,height=(480,295) if mobile else (960,540)
    base=png_uri(art['night'] if is_dark else art['day'])
    title=escape(profile['name']+"'s pixel developer room")
    desc='A finely detailed Minecraft creator room: a pixel character at an animation workstation, replay monitor, block models, card table, and the original Fimel Studio wordmark.'
    if animated: desc+=' The hand types in a repeating two-pose loop; the screen playhead moves; the window alternates day and night every %s seconds. All motion stops for reduced motion.'%art.get('day_night_seconds',48)
    b=['<image id="room-base" x="0" y="0" width="1672" height="941" href="'+base+'"/>']
    b.append(brand_layers(profile,112,88,418,159,'wall-brand'))
    b.append(pixel_name(profile['name']))
    b.append('<text x="273" y="268" font-size="12" fill="#a7c0d5">'+escape(profile.get('tagline',"Creator's workshop"))+'</text>')
    if animated:
        alternate_window=png_uri(art['window_day'] if is_dark else art['window_night'])
        typing=png_uri(art['typing_night'] if is_dark else art['typing_day'])
        b.append('''<defs>
<clipPath id="window-panes"><path d="M1318 65L1462 43L1459 198L1316 207ZM1477 43L1597 19L1628 177L1478 196ZM1313 219L1455 209L1454 359L1311 362ZM1473 210L1631 197L1637 358L1470 360Z"/></clipPath>
<clipPath id="typing-area"><path d="M688 626L707 613L734 616L755 629L770 642L790 650L802 671L802 706L785 705L769 690L758 679L735 676L713 666L692 664L682 651Z"/></clipPath>
<clipPath id="timeline-area"><rect x="579" y="537" width="256" height="40"/></clipPath>
</defs>''')
        b.append('<g clip-path="url(#window-panes)"><image class="window-cycle" opacity="0" x="1300" y="10" width="350" height="370" href="'+alternate_window+'"/>')
        b.append('<g class="cloud" opacity=".19" fill="#a6c9e4"><path d="M1327 144h25v-5h22v-7h19v7h18v8h23v6h-107Z"/><path d="M1515 88h18v-7h20v-6h16v7h19v12h-73Z"/></g></g>')
        b.append('<g clip-path="url(#typing-area)"><image class="typing" opacity="0" x="675" y="610" width="145" height="105" href="'+typing+'"/></g>')
        b.append('<g clip-path="url(#timeline-area)"><g class="playhead"><path d="M596 537h10l-5 6Z" fill="#a8eff3"/><path d="M601 543v32" stroke="#a8eff3" stroke-width="2" opacity=".8"/></g></g>')
        b.append('<g fill="#a6f1ff"><rect class="key-a" opacity="0" x="634" y="646" width="9" height="4"/><rect class="key-b" opacity="0" x="659" y="660" width="8" height="4"/></g>')
        b.append('<g class="steam" opacity="0" fill="#c7daeb"><path d="M472 608h5v-9h-3v-8h7v-5h4v9h-5v8h-3v5Z"/></g>')
        b.append('<g class="dust" opacity=".25" fill="#f7d7a5"><rect x="1190" y="550" width="3" height="3"/><rect x="1225" y="588" width="2" height="2"/><rect x="1150" y="603" width="2" height="2"/></g>')
        b.append('<path class="lamp" opacity=".035" d="M1207 498L1253 515L1238 642L1146 640Z" fill="#ffd69b"/>')
    css="text{font-family:Consolas,Menlo,monospace}image{image-rendering:pixelated}"
    if animated: css+=motion_css(art)
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="%s" role="img" aria-labelledby="title desc"><title id="title">%s</title><desc id="desc">%s</desc><style>%s</style>%s</svg>\n'%(width,height,view,title,escape(desc),css,''.join(b))
