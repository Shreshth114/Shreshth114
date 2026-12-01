"""Small, self-contained SVGs suitable for GitHub's image sandbox."""
from html import escape
import math

FG, SECONDARY, MUTED = '#f0f3f6', '#b1bac4', '#7d8590'
BLUE, LINE, BG = '#79b8ff', '#30363d', '#0d1117'


def text(x, y, value, size=14, color=FG, weight=400, attrs=''):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" {attrs}>{escape(str(value))}</text>'


def svg(w, h, title, content, panel=False, style=''):
    border = f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="9" fill="{BG}" stroke="{LINE}"/>' if panel else ''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title><style>text{{font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif}}.mono{{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}}{style}</style>{border}{content}</svg>'''


def header():
    # Native SVG timing resets with the image animation timeline on a new load.
    # Reveal once, freeze every glyph, then animate only the glow.
    styles = '@media(prefers-reduced-motion:reduce){.letter{opacity:1!important}.name-glow{opacity:1!important;filter:none!important}}'
    spans = ''
    for i, char in enumerate('Shreshth Agrawal'):
        spans += (f'<tspan class="letter" opacity="0">{escape(char)}'
                  f'<animate attributeName="opacity" from="0" to="1" begin="{1+i*.085:.3f}s" '
                  'dur="0.06s" fill="freeze" repeatCount="1"/></tspan>')
    timing = 'begin="2.6s" dur="3.8s" repeatCount="2" fill="freeze" calcMode="spline" keyTimes="0;0.5;1" keySplines=".42 0 .58 1;.42 0 .58 1"'
    glow = ('<defs><filter id="name-glow" x="-25%" y="-70%" width="150%" height="240%" color-interpolation-filters="sRGB">'
            '<feGaussianBlur in="SourceAlpha" stdDeviation="0" result="blur">'
            f'<animate attributeName="stdDeviation" values="0;8;0" {timing}/></feGaussianBlur>'
            '<feFlood flood-color="#79b8ff"/><feComposite in2="blur" operator="in" result="tinted"/>'
            '<feComponentTransfer in="tinted" result="halo"><feFuncA type="linear" slope="0.65"/></feComponentTransfer>'
            '<feMerge><feMergeNode in="halo"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    b = glow + f'<g class="name-glow" filter="url(#name-glow)"><set attributeName="filter" to="none" begin="10.2s" fill="freeze"/><set attributeName="opacity" to="1" begin="10.2s" fill="freeze"/><animate attributeName="opacity" values="0.86;1;0.86" {timing}/><text x="480" y="133" text-anchor="middle" xml:space="preserve" fill="{FG}" font-size="76" font-weight="700" letter-spacing="-3.2">{spans}</text></g>'
    b = text(480,40,"Hi there, I'm",22,SECONDARY,400,'text-anchor="middle"') + b
    return svg(960, 180, 'Hi there, I am Shreshth Agrawal', b, style=styles)


def github_card(data):
    b = '<rect x=".5" y=".5" width="469" height="243" rx="9" fill="#141321" stroke="#c9c9d1"/>'
    b += text(25, 36, "Shreshth's GitHub Stats", 20, '#fe428e', 700)
    icons = ['<path d="m12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z"/>',
      '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
      '<circle cx="6" cy="4" r="2"/><circle cx="6" cy="20" r="2"/><circle cx="18" cy="20" r="2"/><path d="M6 6v12M18 18v-7a5 5 0 0 0-5-5h-1m3-3-3 3 3 3"/>',
      '<path d="M4 3h16v18l-4-3-4 3-4-3-4 3zM4 15h16"/>']
    values=[data.get('stars'),data.get('lifetime_contributions'),data.get('public_pull_requests'),data.get('contributed_repositories')] if data else [None]*4
    labels=['Total Stars Earned:','Total Contributions:','Total PRs (public):','Contributed to (past year):']
    for y,label,value,icon in zip([78,119,160,201],labels,values,icons):
        b += f'<g transform="translate(25 {y-17}) scale(.85)" fill="none" stroke="#f8d847" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{icon}</g>'
        b += text(59,y,label,14,'#a9fef7',600)
        b += text(435,y,f'{value:,}' if value is not None else '—',18,'#a9fef7',700,'text-anchor="end"')
    return svg(470,244,'GitHub stars, lifetime contributions, and repositories contributed to',b)


def leetcode_card(data):
    b = '<g transform="translate(22 17)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="3"><path d="m16 0-12 12a6 6 0 0 0 0 8l7 6a6 6 0 0 0 8-1" stroke="#e5b567"/><path d="m9 7 8 6" stroke="#e5b567"/><path d="M9 18h15" stroke="#b1bac4"/></g>'
    b += text(61,36,'LeetCode',16,FG,600)
    b += text(445,35,f"#{data['ranking']:,}" if data else 'Awaiting sync',13,MUTED,attrs='text-anchor="end"')
    cx,cy,r=87,145,48
    circumference=2*math.pi*r
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE}" stroke-width="7"/>'
    if data and data.get('available'):
        length=data['counts']['All']/max(data['available']['All'],1)*circumference
        b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#e5b567" stroke-width="7" stroke-linecap="round" stroke-dasharray="{length:.2f} {circumference:.2f}" transform="rotate(-90 {cx} {cy})"/>'
    b += text(cx,cy+3,str(data['counts']['All']) if data else '—',32,FG,600,'text-anchor="middle"')
    b += text(cx,cy+23,'SOLVED',9,MUTED,attrs='text-anchor="middle" letter-spacing="1.5"')
    for y,name,color in [(90,'Easy','#70c8b1'),(146,'Medium','#dbb76b'),(202,'Hard','#cc8294')]:
        count=data['counts'][name] if data else None
        available=data.get('available',{}).get(name) if data else None
        b += text(169,y,name,14,SECONDARY,500)
        label=f'{count} / {available}' if count is not None and available else str(count) if count is not None else '—'
        b += text(445,y,label,12,SECONDARY,attrs='text-anchor="end" class="mono"')
        b += f'<rect x="169" y="{y+12}" width="276" height="5" rx="2.5" fill="{LINE}"/>'
        if count is not None and available:
            b += f'<rect x="169" y="{y+12}" width="{min(276,count/available*276):.2f}" height="5" rx="2.5" fill="{color}"/>'
    return svg(470,244,'LeetCode solved problems, global rank, and progress by difficulty',b,panel=True)


def combined(github, leetcode, mobile=False):
    first=github_card(github).replace('<svg ','<svg x="0" y="0" ',1)
    second=leetcode_card(leetcode).replace('<svg ','<svg x="0" y="258" ' if mobile else '<svg x="490" y="0" ',1)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{470 if mobile else 960}" height="{502 if mobile else 244}" viewBox="0 0 {470 if mobile else 960} {502 if mobile else 244}" role="img" aria-label="GitHub and LeetCode statistics">{first}{second}</svg>'


def light(svg_text):
    for dark, bright in {FG:'#1f2328', SECONDARY:'#424a53', MUTED:'#656d76', BLUE:'#0969da', LINE:'#d0d7de', BG:'#ffffff'}.items():
        svg_text = svg_text.replace(dark, bright)
    return svg_text


def render(assets, github, leetcode):
    for name, content in [('header-two-pulses',header()), ('stats',combined(github,leetcode)), ('stats-mobile',combined(github,leetcode,True))]:
        (assets/(name+'.svg')).write_text(content+'\n')
        (assets/(name+'-light.svg')).write_text(light(content)+'\n')
