"""Check local links, duplicate IDs, asset integrity, and migration fidelity."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re

from build import ROOT, DIST, MIGRATED_SITES, SITES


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


class ProjectDocument(HTMLParser):
    """Collect element attributes and visible text without changing fidelity parsing."""

    VOID_TAGS = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
                 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.stack = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        element = {'tag': tag, 'attrs': dict(attrs), 'text': []}
        self.elements.append(element)
        if tag == 'br':
            self.handle_data('\n')
        if tag not in self.VOID_TAGS:
            self.stack.append(element)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]['tag'] == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        for element in self.stack:
            element['text'].append(data)


def normalized_text(value):
    return ' '.join(value.split())


def normalized_html(value):
    document = ProjectDocument('<div>' + value + '</div>')
    return normalized_text(''.join(document.elements[0]['text']))


def check_project(file, source, data, failures):
    """Protect navigation, media accessibility, and retained research content."""
    name = file.relative_to(DIST)
    project = data['project']
    document = ProjectDocument(source)
    elements = document.elements
    ids = [element['attrs']['id'] for element in elements if 'id' in element['attrs']]
    shared_ids = {'top', 'project-links', 'overview', 'abstract', 'bibtex', 'citation'}
    if project.get('youtube'):
        shared_ids.add('video')
    section_ids = [section.get('id') for section in project.get('sections', [])]
    valid_ids = []
    for ident in section_ids:
        if not isinstance(ident, str) or not re.fullmatch(r'[a-z][a-z0-9-]*', ident):
            failures.append(f'Invalid project section ID: {name} -> {ident!r}')
        else:
            valid_ids.append(ident)
            if ident in shared_ids:
                failures.append(f'Project section ID conflicts with shared markup: {name} -> {ident}')
    if len(valid_ids) != len(set(valid_ids)):
        failures.append(f'Duplicate project section IDs in source data: {name}')
    for ident in shared_ids | set(valid_ids):
        if ids.count(ident) != 1:
            failures.append(f'Expected exactly one project target: {name} -> #{ident}')

    for element in elements:
        attrs = element['attrs']
        href = attrs.get('href', '')
        parsed = urlsplit(href)
        if parsed.fragment and not (parsed.scheme or parsed.netloc or parsed.path or parsed.query):
            if unquote(parsed.fragment) not in ids:
                failures.append(f'Missing project anchor: {name} -> {href}')
        for attribute in ('aria-controls', 'data-copy'):
            if attribute in attrs:
                targets = (attrs[attribute] or '').split()
                if not targets or any(target not in ids for target in targets):
                    failures.append(f'Missing {attribute} target: {name} -> {attrs[attribute]!r}')

    headings = [element for element in elements if element['tag'] == 'h1']
    if len(headings) != 1 or not normalized_text(''.join(headings[0]['text'])):
        failures.append(f'Project page must have one nonempty h1: {name}')

    frames = [element['attrs'] for element in elements if element['tag'] == 'iframe']
    video = project.get('youtube', {})
    if not video:
        if frames or 'video' in ids:
            failures.append(f'Unexpected video without a configured source: {name}')
    elif len(frames) != 1:
        failures.append(f'Project page must have one YouTube iframe: {name}')
    else:
        frame = frames[0]
        url = urlsplit(frame.get('src', ''))
        if (url.scheme != 'https' or url.netloc != 'www.youtube-nocookie.com'
                or url.path != '/embed/' + video.get('id', '')
                or not re.fullmatch(r'[A-Za-z0-9_-]{11}', video.get('id', ''))):
            failures.append(f'Incorrect project YouTube embed: {name} -> {frame.get("src")}')
        if (not (frame.get('title') or '').strip()
                or frame['title'] != video.get('title')):
            failures.append(f'Missing or incorrect project video title: {name}')

    images = [element['attrs'] for element in elements if element['tag'] == 'img']
    for image in images:
        if not (image.get('alt') or '').strip():
            failures.append(f'Missing project image alt text: {name} -> {image.get("src")}')
        if any(not re.fullmatch(r'[1-9][0-9]*', image.get(dimension) or '')
               for dimension in ('width', 'height')):
            failures.append(f'Missing positive image dimensions: {name} -> {image.get("src")}')
    figures = [project['hero']] + [figure for section in project.get('sections', [])
                                  for figure in section.get('figures', [])]
    image_sources = {image.get('src') for image in images}
    links = {element['attrs'].get('href') for element in elements if element['tag'] == 'a'}
    for pair in project['hero'].get('comparisons', []):
        if pair['before'] == pair['after'] or not {pair['before'], pair['after']} <= image_sources:
            failures.append(f'Expected distinct comparison images: {name} -> {pair["scene"]}')
    for resource in ('paper', 'openreview', 'code', 'models'):
        url = project['links'].get(resource)
        if url and url not in links:
            failures.append(f'Missing {resource} link: {name} -> {url}')
    for figure in figures:
        if figure['src'] not in image_sources:
            failures.append(f'Configured project figure was not rendered: {name} -> {figure["src"]}')
        original = figure.get('original', figure['src'])
        if original not in links:
            failures.append(f'Missing full-resolution figure link: {name} -> {original}')
        # Local image and original file existence is covered by the resource checks below.

    abstracts = [element for element in elements
                 if 'abstract' in (element['attrs'].get('class') or '').split()]
    citations = [element for element in elements if element['attrs'].get('id') == 'citation']
    for label, matches, expected in (
            ('abstract', abstracts, data['texts']['text07']),
            ('BibTeX', citations, data['texts']['text01'])):
        if (len(matches) != 1
                or normalized_text(''.join(matches[0]['text'])) != normalized_html(expected)):
            failures.append(f'Project {label} differs from source text: {name}')


def migrated_original(source):
    source = source.replace('href="https://sinanwang142@gmail.com"', 'href="mailto:sinanwang142@gmail.com"')
    for site in MIGRATED_SITES:
        host = 'sinanw.com' if site == 'home' else site + '.sinanw.com'
        target = '/' if site == 'home' else f'/{site}/'
        source = re.sub(r'(<a\b[^>]*\bhref=")https://' + re.escape(host) + r'/?(?=")', lambda m: m[1] + target, source)
    return source


def check(fidelity=False):
    failures = []
    count = 0
    projects = {}
    for site in SITES:
        data = json.loads((ROOT / 'src/data' / f'{site}.json').read_text(encoding='utf-8'))
        if 'project' in data:
            page = DIST / ('' if site == 'home' else site) / 'index.html'
            projects[page] = data
            if not page.is_file():
                failures.append(f'Missing project page: {page.relative_to(DIST)}')
    for file in DIST.rglob('*.html'):
        source = file.read_text(encoding='utf-8')
        doc = Document(source)
        if file in projects:
            check_project(file, source, projects[file], failures)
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
        for name in MIGRATED_SITES:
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
          (f'; {len(projects)} project pages retain content, navigation, and accessible media' if projects else '') +
          ('; all original body DOM, CSS, runtimes and asset hashes match' if fidelity else ''))


if __name__ == '__main__':
    import sys
    check('--fidelity' in sys.argv)
