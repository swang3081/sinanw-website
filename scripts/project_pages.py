"""Render the research pages with the typography and layout of the EPIC site."""
from html import escape, unescape
from pathlib import Path
import re
import struct


def plain(value):
    return unescape(re.sub(r'<[^>]+>', '', value))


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
    return (
        f'<figure{figure_class}>'
        f'<a class="figure-link" href="{escape(original, quote=True)}" '
        f'target="_blank" rel="noopener" aria-label="Open full-resolution figure: {escape(item["alt"], quote=True)}">'
        f'<img src="{escape(item["src"], quote=True)}" alt="{escape(item["alt"], quote=True)}" '
        f'{loading} decoding="async"{dimensions}></a>'
        f'<figcaption>{caption}</figcaption></figure>'
    )


def section(item):
    subtitle = f'<p class="sub">{item["subtitle"]}</p>' if item.get('subtitle') else ''
    paragraphs = ''.join(f'<p>{paragraph}</p>' for paragraph in item.get('paragraphs', []))
    cards = ''.join(
        f'<article class="card"><h3>{card["title"]}</h3><p>{card["text"]}</p></article>'
        for card in item.get('cards', [])
    )
    cards = f'<div class="cards">{cards}</div>' if cards else ''
    figures = ''.join(figure(item) for item in item.get('figures', []))
    return (
        f'<section id="{escape(item["id"], quote=True)}"><div class="wrap">'
        f'<h2>{item["title"]}</h2>{subtitle}'
        f'<div class="prose">{paragraphs}</div>{cards}'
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
        'Code': '<path d="m8 5-7 7 7 7 2-2-5-5 5-5zm8 0-2 2 5 5-5 5 2 2 7-7z"/>',
        'Video': '<path d="M8 5v14l11-7z"/>',
    }
    links = [('Paper', project['links']['paper'])]
    if project['links'].get('code'):
        links.append(('Code', project['links']['code']))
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
    nav += [('video', 'Video'), ('bibtex', 'BibTeX')]
    nav_links = ''.join(f'<a href="#{escape(ident)}">{escape(label)}</a>' for ident, label in nav)
    bibtex = re.sub(r'<br\s*/?>', '\n', data['texts']['text01'])
    bibtex = plain(bibtex).strip()
    youtube = project['youtube']
    video_id = youtube['id']
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}', video_id):
        raise ValueError(f'Invalid YouTube ID for {name}')
    return {
        'title': escape(title), 'acronym': escape(project['acronym']),
        'description': escape(project['description'], quote=True),
        'canonical': f'https://{name}.sinanw.com/',
        'share_image': 'https://sinanw.com' + project['hero']['src'],
        'venue': data['texts']['text02'], 'authors': ''.join(authors),
        'affiliations': affiliations, 'author_note': author_note,
        'nav_links': nav_links, 'buttons': buttons,
        'hero': figure(project['hero'], eager=True), 'stats': stats,
        'tldr': project['tldr'], 'abstract': data['texts']['text07'],
        'sections': ''.join(section(item) for item in project['sections']),
        'video_id': video_id, 'video_title': escape(youtube['title'], quote=True),
        'press': f'<p class="press">{data["texts"]["text09"]}</p>' if data['texts'].get('text09') else '',
        'bibtex': escape(bibtex),
        'paper_url': escape(project['links'].get('arxiv', project['links']['paper']), quote=True),
    }
