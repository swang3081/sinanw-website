"""Render the research pages with the typography and layout of the EPIC site."""
from html import escape, unescape
from pathlib import Path
import re
import struct


def plain(value):
    return unescape(re.sub(r'<[^>]+>', '', value))


def comparison(item):
    """Render paired, aligned views. Without JS the paper figure is still available."""
    panels = []
    for scene in item['comparisons']:
        label = escape(scene['scene'], quote=True)
        images = ''.join(
            f'<img src="{escape(scene[key], quote=True)}" alt="{escape(method)} reconstruction of {label}" '
            f'width="{item["size"]}" height="{item["size"]}" decoding="async" draggable="false">'
            for key, method in [('after', item['after']), ('before', item['before'])]
        )
        panels.append(
            f'<div class="comparison-panel">{images}'
            f'<span class="before-label">{escape(item["before"])}</span>'
            f'<span class="after-label">{escape(item["after"])}</span>'
            '<span class="divider" aria-hidden="true"><svg viewBox="0 0 32 32">'
            '<path d="M13 11l-5 5 5 5m6-10 5 5-5 5"/></svg></span>'
            '<input type="range" min="0" max="100" value="50" '
            f'aria-label="Compare {escape(item["before"])} and {escape(item["after"])} on {label}">'
            '</div>'
        )
    return (
        '<figure class="comparison"><div class="comparison-grid">' + ''.join(panels) + '</div>'
        f'<figcaption>{item["caption"]} Drag the dividers to compare the two methods. '
        f'<a href="{escape(item["original"], quote=True)}" target="_blank" rel="noopener">'
        'Full comparison (PDF) ↗</a></figcaption></figure>'
        f'<noscript>{figure(item, eager=True)}</noscript>'
    )


QUALITY_COLUMNS = ('PSNR ↑', 'SSIM ↑', 'LPIPS ↓')


def score_table(title, rows, highlight, columns=QUALITY_COLUMNS):
    """Mark column leaders independently of the authors' highlighted method."""
    def number(value):
        return float(value.replace(',', ''))

    reported = [row for row in rows.values() if isinstance(row, list)]
    if not reported or highlight not in rows or any(len(row) != len(columns) for row in reported):
        raise ValueError(f'Invalid rows in {title}')
    if not columns or any(not col.endswith(('↑', '↓')) for col in columns):
        raise ValueError(f'Expected a direction for each metric in {title}')
    best = []
    for index, column in enumerate(columns):
        choose = max if column.endswith('↑') else min
        best.append(choose(number(row[index]) for row in reported))

    body = []
    for method, values in rows.items():
        style = ' class="ours"' if method == highlight else ''
        if isinstance(values, list):
            cells = ''.join(
                f'<td><strong>{escape(value)}</strong></td>' if number(value) == winner
                else f'<td>{escape(value)}</td>'
                for value, winner in zip(values, best)
            )
        elif values in (None, 'unreported'):
            reason = 'Out of memory' if values is None else 'Not reported'
            cells = f'<td colspan="{len(columns)}">{reason}</td>'
        else:
            raise ValueError(f'Invalid result for {method} in {title}')
        body.append(f'<tr{style}><th scope="row">{escape(method)}</th>{cells}</tr>')

    headings = ''.join(f'<th scope="col">{escape(column)}</th>' for column in columns)
    return (
        f'<table aria-label="{escape(title, quote=True)}">'
        f'<thead><tr><th scope="col">Method</th>{headings}</tr></thead>'
        f'<tbody>{"".join(body)}</tbody></table>'
    )


def benchmark(data):
    """Keep all reported scores available in the HTML, including without JavaScript."""
    if data['default'] not in data['views'] or data['highlight'] not in data['scores']:
        raise ValueError('Unknown default view count or highlighted method')
    for method, scores in data['scores'].items():
        if len(scores) != len(data['views']):
            raise ValueError(f'Expected one result per view count for {method}')
    options = []
    for index, views in enumerate(data['views']):
        ident = f'views-{views}'
        checked = ' checked' if views == data['default'] else ''
        rows = {method: scores[index] for method, scores in data['scores'].items()}
        title = f'{data["dataset"]} with {views} input views'
        options.append(
            f'<div class="view-option"><input type="radio" name="input-views" id="{ident}"{checked}>'
            f'<label for="{ident}">{views} views</label>'
            f'{score_table(title, rows, data["highlight"])}</div>'
        )
    context = f'<p class="benchmark-context">{data["context"]}</p>' if data.get('context') else ''
    return (
        '<div class="benchmark" role="group" aria-label="Number of input views">'
        + ''.join(options) + f'</div>{context}<p class="benchmark-note">{data["note"]}</p>'
    )


def figure(item, eager=False):
    loading = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    original = item.get('original', item['src'])
    caption = item.get('caption', '')
    width, height = item.get('width'), item.get('height')
    image_path = Path(__file__).resolve().parents[1] / 'public' / item['src'].lstrip('/')
    if not width and image_path.suffix.lower() == '.png':
        with image_path.open('rb') as image_file:
            header = image_file.read(24)
        if header[:8] == b'\x89PNG\r\n\x1a\n':
            width, height = struct.unpack('>II', header[16:24])
    dimensions = f' width="{int(width)}" height="{int(height)}"' if width and height else ''
    narrow = item.get('layout') == 'narrow' or (width and height and height > width * 1.15)
    figure_class = ' class="figure-narrow"' if narrow else ''
    labels = ''.join(f'<span>{escape(label)}</span>' for label in item.get('columns', []))
    key = f'<div class="figure-columns">{labels}</div>' if labels else ''
    return (
        f'<figure{figure_class}>'
        f'<a class="figure-link" href="{escape(original, quote=True)}" '
        f'target="_blank" rel="noopener" aria-label="Open full-resolution figure: {escape(item["alt"], quote=True)}">'
        f'<img src="{escape(item["src"], quote=True)}" alt="{escape(item["alt"], quote=True)}" '
        f'{loading} decoding="async"{dimensions}></a>'
        f'{key}<figcaption>{caption}</figcaption></figure>'
    )


def section(item):
    subtitle = f'<p class="sub">{item["subtitle"]}</p>' if item.get('subtitle') else ''
    paragraphs = ''.join(f'<p>{paragraph}</p>' for paragraph in item.get('paragraphs', []))
    cards = ''.join(
        f'<article class="card"><h3>{card["title"]}</h3><p>{card["text"]}</p></article>'
        for card in item.get('cards', [])
    )
    cards = f'<div class="cards">{cards}</div>' if cards else ''
    scores = benchmark(item['benchmark']) if item.get('benchmark') else ''
    tables = ''.join(
        f'<details class="benchmark"><summary>{escape(table["title"])}</summary>'
        f'{score_table(table["title"], table["rows"], table["highlight"], table.get("columns", QUALITY_COLUMNS))}'
        f'<p class="benchmark-note">{table["note"]}</p></details>'
        for table in item.get('tables', [])
    )
    figures = ''.join(figure(item) for item in item.get('figures', []))
    return (
        f'<section id="{escape(item["id"], quote=True)}"><div class="wrap">'
        f'<h2>{item["title"]}</h2>{subtitle}'
        f'<div class="prose">{paragraphs}</div>{cards}{scores}{tables}'
        f'<div class="figure-stack">{figures}</div></div></section>'
    )


def values(name, data):
    project = data['project']
    title = plain(data['texts']['text06'])
    authors = []
    for author in project['authors']:
        label = escape(author['name'])
        if author.get('url'):
            url = 'https://sinanw.com/' if author['url'] == '/' else author['url']
            label = f'<a href="{escape(url, quote=True)}">{label}</a>'
        affiliations = ','.join(escape(str(i)) for i in author.get('affiliations', []))
        marker = f'<sup>{affiliations}</sup>' if affiliations else ''
        authors.append(f'<span>{label}{marker}</span>')
    affiliations = ''.join(
        f'<span><sup>{escape(str(item["id"]))}</sup>{escape(item["name"])}</span>'
        for item in project.get('affiliations', [])
    )
    note = project.get('author_note', '')
    author_note = f'<p class="author-note">{note}</p>' if note else ''
    icons = {
        'Paper': '<path d="M6 2h9l5 5v15H6zM14 3v5h5"/>',
        'OpenReview': '<path fill-rule="evenodd" d="M5 3h14a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3h-8l-6 4v-4a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3zm2 5v2h10V8zm0 4v2h7v-2z"/>',
        'Code': '<path d="m8 5-7 7 7 7 2-2-5-5 5-5zm8 0-2 2 5 5-5 5 2 2 7-7z"/>',
        'Models': '<path d="m12 1 10 5.5-10 5.4L2 6.5zM2 8.6l9 4.9V23l-9-5zM22 8.6l-9 4.9V23l9-5z"/>',
        'Video': '<path d="M8 5v14l11-7z"/>',
    }
    links = [('Paper', project['links']['paper'])]
    if project['links'].get('openreview'):
        links.append(('OpenReview', project['links']['openreview']))
    if project['links'].get('code'):
        links.append(('Code', project['links']['code']))
    if project['links'].get('models'):
        links.append(('Models', project['links']['models']))
    youtube = project.get('youtube')
    if youtube:
        links.append(('Video', '#video'))
    buttons = ''.join(
        f'<a class="btn" href="{escape(url, quote=True)}"><svg viewBox="0 0 24 24" '
        f'aria-hidden="true">{icons[label]}</svg>{label}</a>' for label, url in links
    )
    stats = ''.join(
        f'<div class="stat"><b>{item["value"]}</b><span>{item["label"]}</span></div>'
        for item in project.get('stats', [])
    )
    stats = f'<div class="stats">{stats}</div>' if stats else ''
    nav = [('overview', 'Overview')]
    nav += [(item['id'], item.get('nav_title', item['id'].replace('-', ' ').title()))
            for item in project['sections']]
    if youtube:
        nav.append(('video', 'Video'))
    nav.append(('bibtex', 'BibTeX'))
    nav_links = ''.join(f'<a href="#{escape(ident)}">{escape(label)}</a>' for ident, label in nav)
    bibtex = re.sub(r'<br\s*/?>', '\n', data['texts']['text01'])
    bibtex = plain(bibtex).strip()
    if youtube and not re.fullmatch(r'[A-Za-z0-9_-]{11}', youtube['id']):
        raise ValueError(f'Invalid YouTube ID for {name}')
    hero = project['hero']
    return {
        'title': escape(title), 'acronym': escape(project['acronym']),
        'description': escape(project['description'], quote=True),
        'canonical': escape(data['source_url'], quote=True),
        'share_image': 'https://sinanw.com' + project['hero']['src'],
        'venue': data['texts']['text02'], 'authors': ''.join(authors),
        'affiliations': affiliations, 'author_note': author_note,
        'nav_links': nav_links, 'buttons': buttons,
        'hero': comparison(hero) if hero.get('comparisons') else figure(hero, eager=True),
        'stats': stats,
        'tldr': project['tldr'], 'abstract': data['texts']['text07'],
        'sections': ''.join(section(item) for item in project['sections']),
        'video_id': youtube['id'] if youtube else '',
        'video_title': escape(youtube['title'], quote=True) if youtube else '',
        'press': f'<p class="press">{data["texts"]["text09"]}</p>' if data['texts'].get('text09') else '',
        'bibtex': escape(bibtex),
        'paper_url': escape(project['links'].get('arxiv', project['links']['paper']), quote=True),
    }
