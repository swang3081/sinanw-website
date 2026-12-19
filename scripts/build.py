"""Build the homepage and research pages without dependencies."""
from hashlib import sha256
from pathlib import Path
import html
import json
import re
import shutil
from project_pages import values as project_values

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SUBDOMAINS = ('hamwave', 'ogpp', 'vpfm', 'evm')
MIGRATED_SITES = ('home', *SUBDOMAINS)
SITES = (*MIGRATED_SITES, 'locosplat')
SITE_URL = 'https://sinanw.com'


def render(template, values):
    def replacement(match):
        key = match.group(1)
        if key not in values:
            raise ValueError(f'Unresolved template field: {key}')
        return str(values[key])
    return re.sub(r'\{\{([a-zA-Z0-9_.]+)\}\}', replacement, template)


def is_first_or_cofirst(item):
    """A shared asterisk after the first author's name and Sinan's marks co-first credit."""
    byline = html.unescape(re.sub(r'<[^>]*>', '', item['authors_html']))
    authors = re.split(r'\s*,\s*(?:and\s+)?|\s+and\s+', byline)
    for position, author in enumerate(authors, start=1):
        match = re.match(r'^Sinan\s+Wang\b\s*(\*)?', author.strip())
        if match:
            return position == 1 or (match[1] == '*' and authors[0].rstrip().endswith('*'))
    raise ValueError(f'Cannot find Sinan Wang in the author list for {item["title_html"]}')


def link_authors(byline, urls):
    """Link whole names, leaving the original HTML, separators and credit markers intact."""
    parts = re.split(r'(<[^>]+>|,\s*(?:and\s+)?|\s+and\s+|\s*\(\*[^)]*\)|\*+)', byline)
    for i in range(0, len(parts), 2):
        name = html.unescape(parts[i].strip())
        if name in urls:
            url = html.escape(urls[name], quote=True)
            target = '' if urls[name] == SITE_URL + '/' else ' target="_blank" rel="noopener noreferrer"'
            link = f'<a class="publication-author" href="{url}"{target}>{html.escape(name)}</a>'
            parts[i] = parts[i].replace(parts[i].strip(), link)
    return ''.join(parts)


def publication(item, index, selected, author_urls):
    # Existing IDs preserve the source selectors exactly. New publications may
    # omit layout; the original instance-12 rules provide the same responsive layout.
    layout = item.get('layout', {
        'container_id': f'publication-{index}', 'container_instance': 12,
        'image_id': f'publication-image-{index}', 'image_instance': 15,
        'text_ids': [f'publication-{index}-{part}' for part in ('title', 'authors', 'venue', 'links')],
        'frame_class': 'frame', 'deferred': False,
    })
    src = html.escape(item['thumbnail'], quote=True)
    alt = html.escape(item.get('thumbnail_alt', ''), quote=True)
    image = f'<img src="" data-src="{src}" alt="{alt}" />' if layout['deferred'] else f'<img src="{src}" alt="{alt}" />'
    blocks = [item['title_html'], link_authors(item['authors_html'], author_urls), item['venue_html']]
    if item.get('links'):
        blocks.append(', '.join(f'<a href="{html.escape(link["url"], quote=True)}">{html.escape(link["label"])}</a>' for link in item['links']))
    if item.get('topics'):
        # The flex container starts a new line below the links (or the venue if no links).
        topics = (html.escape(label, quote=True) for label in item['topics'])
        badges = ' '.join(f'<span data-topic="{topic}">{topic}</span>' for topic in topics)
        blocks[-1] = f'<span>{blocks[-1]}</span> <span class="publication-topics">{badges}</span>'
    paragraphs = []
    for ident, style, content in zip(layout['text_ids'], (4, 2, 6, 2), blocks):
        instance = int(ident[4:]) if ident.startswith('text') and ident[4:].isdigit() else 33
        paragraphs.append(f'<p id="{ident}" class="text-component instance-{instance} style-{style}">{content}</p>')
    return render((ROOT / 'src/components/publication.html').read_text(encoding='utf-8').strip(),
                  {**layout, 'image': image, 'text_blocks': ''.join(paragraphs),
                   'visibility': 'selected' if selected else 'all-only'})


def build():
    # The output directory is fixed and verified before removal.
    if DIST.resolve() != ROOT.resolve() / 'dist':
        raise ValueError('Unexpected output path')
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / 'public', DIST)
    for name in SITES:
        data = json.loads((ROOT / 'src/data' / f'{name}.json').read_text(encoding='utf-8'))
        values = {'site_url': SITE_URL, **{f'text.{key}': value for key, value in data['texts'].items()}}
        if name == 'home':
            css = DIST / 'styles' / 'publications.css'
            values['publications_css_version'] = sha256(css.read_bytes()).hexdigest()[:12]
            papers = data['publications']
            selected = [is_first_or_cofirst(item) for item in papers]
            values['selected_count'] = sum(selected)
            values['total_count'] = len(papers)
            values['publications'] = ''.join(
                publication(item, i, selected[i], data['author_urls']) for i, item in enumerate(papers)
            )
        template = f'{name}.html'
        if name != 'home' and 'project' in data:
            template = 'project.html'
            values.update(project_values(name, data))
            values['video'] = ''
            if data['project'].get('youtube'):
                video = (ROOT / 'src/components/project-video.html').read_text(encoding='utf-8')
                values['video'] = render(video.rstrip(), values)
        output = render((ROOT / 'src/pages' / template).read_text(encoding='utf-8'), values)
        path = DIST / ('' if name == 'home' else name) / 'index.html'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(output, encoding='utf-8')
    (DIST / '.nojekyll').touch()
    # Keep #gallery as the original route; this alias supports easy sharing.
    (DIST / 'gallery').mkdir(exist_ok=True)
    (DIST / 'gallery/index.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/#gallery"><title>Gallery — Sinan Wang</title><a href="/#gallery">Open Gallery</a></html>', encoding='utf-8')
    print(f'Built {len(SITES)} sites and Gallery in {DIST}')


if __name__ == '__main__':
    build()
