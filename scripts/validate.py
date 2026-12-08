#!/usr/bin/env python3
"""Check README image references and standalone SVG compatibility, offline."""
import json
import base64
import binascii
import re
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.w3.org/2000/svg}'


def main():
    errors = []
    profile = json.loads((ROOT / 'profile.json').read_text(encoding='utf-8'))
    if not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})', profile['username']):
        errors.append('Invalid GitHub username in profile.json')
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    for ref in re.findall(r'(?:src|srcset)="([^"]+)"', readme):
        if ref.startswith('assets/') and not (ROOT / ref).is_file():
            errors.append('Missing README image: ' + ref)
    for image in re.findall(r'<img\b[^>]*>', readme):
        if not re.search(r'\balt="[^"]+"', image):
            errors.append('README image missing meaningful alt text: ' + image)
    if re.search(r'<(?:script|iframe|style|svg)\b', readme, flags=re.I):
        errors.append('README includes unsupported inline content')
    for path in sorted((ROOT / 'assets' / 'generated').glob('*.svg')):
        try:
            raw = path.read_text(encoding='utf-8')
            element = ET.fromstring(raw)
            assert element.tag == NS + 'svg', 'Not an SVG root'
            assert element.get('viewBox'), 'Missing responsive viewBox'
            assert element.get('role') == 'img', 'Missing image role'
            assert element.find(NS + 'title') is not None, 'Missing accessible title'
            assert element.find(NS + 'desc') is not None, 'Missing accessible description'
            ids = [node.attrib['id'] for node in element.iter() if 'id' in node.attrib]
            assert len(ids) == len(set(ids)), 'Duplicate SVG IDs'
            for node in element.iter():
                tag = node.tag.split('}')[-1]
                assert tag not in {'script', 'foreignObject', 'iframe'}, 'Forbidden element: ' + tag
                for key, value in node.attrib.items():
                    assert not key.lower().startswith('on'), 'Event handler: ' + key
                    if key.endswith('href'):
                        if tag == 'image':
                            prefix='data:image/png;base64,'
                            assert value.startswith(prefix), 'Only embedded PNG images are allowed'
                            embedded=base64.b64decode(value[len(prefix):],validate=True)
                            assert embedded.startswith(b'\x89PNG\r\n\x1a\n'), 'Invalid embedded PNG signature'
                        else:
                            assert value.startswith('#'), 'External SVG dependency: ' + value[:120]
            assert not re.search(r'@import|url\(\s*[\'"]?(?:https?:|data:|//)', raw, re.I), 'External CSS dependency'
            limit=4_800_000 if path.name.startswith(('room-','fimel-')) else 500_000
            assert len(raw.encode('utf-8')) < limit, 'SVG exceeds local file budget'
            if '-static.svg' in path.name:
                assert not re.search(r'<animate|@keyframes|animation\s*:', raw), 'Static asset contains animation'
        except (ET.ParseError, AssertionError, binascii.Error) as exc:
            errors.append(str(path.relative_to(ROOT)) + ': ' + str(exc))
    if errors:
        raise SystemExit('\n'.join(errors))
    print('README image references and standalone SVG constraints passed.')


if __name__ == '__main__':
    main()
