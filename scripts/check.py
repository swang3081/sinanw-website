"""Check local links, duplicate IDs, asset integrity, and migration fidelity."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re

from build import ROOT, DIST, SITES


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.references = []
        self.ids = []
        self.body = []
        self.inside_body = False
        self.inside_script = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'body':
            self.inside_body = True
        if tag == 'script':
            self.inside_script = True
        if 'id' in attributes:
            self.ids.append(attributes['id'])
        for key in ('src', 'href', 'data-src', 'poster'):
            if attributes.get(key):
                self.references.append(attributes[key])
        if self.inside_body and tag != 'script':
            self.body.append(('start', tag, tuple(sorted(attrs))))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == 'script':
            self.inside_script = False
            return
        if self.inside_body:
            self.body.append(('end', tag))
        if tag == 'body':
            self.inside_body = False

    def handle_data(self, data):
        if self.inside_body and not self.inside_script:
            self.body.append(('text', data))


def migrated_original(source):
    source = source.replace('href="https://sinanwang142@gmail.com"', 'href="mailto:sinanwang142@gmail.com"')
    for site in SITES:
        host = 'sinanw.com' if site == 'home' else site + '.sinanw.com'
        target = '/' if site == 'home' else f'/{site}/'
        source = re.sub(r'(<a\b[^>]*\bhref=")https://' + re.escape(host) + r'/?(?=")', lambda m: m[1] + target, source)
    return source


def check(fidelity=False):
    failures = []
    count = 0
    for file in DIST.rglob('*.html'):
        source = file.read_text(encoding='utf-8')
        doc = Document(source)
        if len(doc.ids) != len(set(doc.ids)):
            failures.append(f'Duplicate IDs: {file}')
        if re.search(r'\{\{[a-zA-Z0-9_.]+\}\}', source):
            failures.append(f'Unresolved template: {file}')
        for ref in doc.references:
            parsed = urlsplit(ref)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            target = DIST / unquote(parsed.path.lstrip('/')) if parsed.path.startswith('/') else file.parent / unquote(parsed.path)
            if not target.exists():
                failures.append(f'Missing resource: {file.relative_to(DIST)} -> {ref}')
            count += 1
        for ref in re.findall(r'(?:src|data-src|poster)="(https?://[^"]*sinanw\.com[^"]*)"', source):
            failures.append(f'Old hosting dependency: {ref}')
    for css in (DIST / 'styles').glob('*.css'):
        for ref in re.findall(r'url\([\"\x27]?([^\)\"\x27]+)', css.read_text(encoding='utf-8')):
            if not ref.startswith('/'):
                continue
            if not (DIST / urlsplit(ref).path.lstrip('/')).exists():
                failures.append(f'Missing CSS asset: {ref}')
    if fidelity:
        for name in SITES:
            original = (ROOT / 'migration/original' / name / 'index.html').read_text(encoding='utf-8')
            output = (DIST / ('' if name == 'home' else name) / 'index.html').read_text(encoding='utf-8')
            if Document(migrated_original(original)).body != Document(output).body:
                failures.append(f'Original body DOM differs: {name}')
            prefix = '/' if name == 'home' else f'/{name}/'
            css = re.search(r'<style>(.*?)</style>', original, re.S)[1].replace('assets/', prefix + 'assets/')
            if css != (DIST / 'styles' / f'{name}.css').read_text(encoding='utf-8'):
                failures.append(f'Original CSS differs: {name}')
            script = re.search(r'<script>(.*?)</script>', original, re.S)[1]
            if script != (DIST / 'scripts' / f'{name}.js').read_text(encoding='utf-8'):
                failures.append(f'Original runtime differs: {name}')
        for item in json.loads((ROOT / 'migration/assets.json').read_text()):
            path = ROOT / item['file']
            if sha256(path.read_bytes()).hexdigest() != item['sha256']:
                failures.append(f'Migrated asset changed: {item["file"]}')
    if failures:
        raise SystemExit('\n'.join(failures))
    print(f'PASS: {len(SITES)} sites, Gallery, {count} local references, unique IDs, complete assets' +
          ('; all original body DOM, CSS, runtimes and asset hashes match' if fidelity else ''))


if __name__ == '__main__':
    import sys
    check('--fidelity' in sys.argv)
