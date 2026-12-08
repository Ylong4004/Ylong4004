#!/usr/bin/env python3
"""Build an offline README preview; --github optionally uses GitHub's renderer."""
import argparse
from html import escape
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def inline(value):
    value = escape(value)
    value = re.sub(r'`([^`]+)`', r'<code>\1</code>', value)
    value = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', value)
    return re.sub(r'\[([^]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', value)


def local_markdown(raw):
    """Small renderer for this README's subset. Does not claim GitHub parity."""
    result, paragraph, table, items = [], [], [], []
    def flush():
        if paragraph:
            result.append('<p>'+inline(' '.join(paragraph))+'</p>'); paragraph.clear()
        if items:
            result.append('<ul>'+''.join('<li>'+inline(item)+'</li>' for item in items)+'</ul>'); items.clear()
        if table:
            rows=['<tr>'+''.join('<%s>%s</%s>'%('th' if i==0 else 'td',inline(cell.strip()),'th' if i==0 else 'td') for cell in row.strip('|').split('|'))+'</tr>' for i,row in enumerate(table) if i!=1]
            result.append('<table>'+''.join(rows)+'</table>'); table.clear()
    for line in raw.splitlines():
        stripped=line.strip()
        if not stripped: flush()
        elif stripped.startswith('<'): flush(); result.append(line)
        elif stripped.startswith('#'):
            flush(); level=len(stripped)-len(stripped.lstrip('#')); title=stripped[level:].strip()
            anchor=re.sub(r'[^a-z0-9 -]','',title.lower()).replace(' ','-')
            result.append('<h%s id="%s">%s</h%s>'%(level,anchor,inline(title),level))
        elif stripped.startswith('|'): table.append(stripped)
        elif stripped.startswith('- '):
            if paragraph or table: flush()
            items.append(stripped[2:])
        elif items: items[-1]+=' '+stripped
        else: paragraph.append(stripped)
    flush()
    return '\n'.join(result)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--github',action='store_true',help='Try GitHub Markdown API, falling back to the local renderer.')
    args=parser.parse_args()
    raw = (ROOT / 'README.md').read_text(encoding='utf-8')
    markup=local_markdown(raw)
    if args.github:
        request = Request('https://api.github.com/markdown', data=json.dumps({'text': raw, 'mode': 'gfm'}).encode('utf-8'),
                          headers={'User-Agent': 'Ylong-README-preview', 'Content-Type': 'application/json'})
        try:
            with urlopen(request, timeout=40) as response: markup=response.read().decode('utf-8')
            print('Using GitHub Markdown API output.')
        except OSError as exc: print('GitHub renderer unavailable (%s); using local approximation.'%type(exc).__name__)
    # Outer styling only approximates the containing README surface.
    style = '''
    *{box-sizing:border-box}body{margin:0;background:#fff;color:#1f2328;font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
    article{max-width:1010px;margin:32px auto;padding:24px;border:1px solid #d1d9e0;border-radius:6px;overflow-wrap:break-word}
    img{max-width:100%;height:auto}picture{display:block}h1,h2{border-bottom:1px solid #d1d9e0;padding-bottom:.3em}h1{font-size:2em}h2{margin-top:24px;font-size:1.5em}h3{font-size:1.25em}
    a{color:#0969da;text-decoration:none}a:hover{text-decoration:underline}p{margin:0 0 16px}table{border-collapse:collapse;width:100%;margin-bottom:16px;font-size:15px}td,th{border:1px solid #d1d9e0;padding:8px 12px;text-align:left}tr:nth-child(2n){background:#f6f8fa}code{background:#818b981f;border-radius:4px;padding:.1em .3em}li{margin:5px 0}.anchor{display:none}
    @media(max-width:600px){article{padding:16px;margin:0;border:0}table{font-size:14px}td,th{padding:6px}h1{font-size:1.8em}}
    @media(prefers-color-scheme:dark){body{background:#0d1117;color:#f0f6fc}article,td,th,h1,h2{border-color:#3d444d}a{color:#4493f8}tr:nth-child(2n){background:#151b23}}
    '''
    document = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><base href="../"><title>Ylong — README preview</title><style>' + style + '</style><article>' + markup + '</article></html>'
    target = ROOT / '.preview' / 'index.html'
    target.parent.mkdir(exist_ok=True)
    target.write_text(document, encoding='utf-8')
    print('Open ' + str(target))


if __name__ == '__main__':
    main()
