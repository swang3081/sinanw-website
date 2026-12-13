"""One-time migration of the owner's public Carrd sites. Do not run for updates.

Requires requests and beautifulsoup4; the normal build uses only Python stdlib.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import html
import json
import re

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SITES = {"home": "https://sinanw.com/", **{
    name: f"https://{name}.sinanw.com/"
    for name in ("hamwave", "ogpp", "vpfm", "evm")
}}
HEADERS = {"User-Agent": "Mozilla/5.0"}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def inner(element):
    return element.decode_contents(formatter="minimal")


def import_site(item):
    name, origin = item
    original = ROOT / "migration" / "original" / name / "index.html"
    source = original.read_text(encoding="utf-8")
    prefix = "" if name == "home" else f"{name}/"
    assets = sorted(set(re.findall(r"assets/[^\s\"'<>;)]+", source)))
    manifest = []
    for asset in assets:
        url = urljoin(origin, html.unescape(asset))
        path = ROOT / "public" / prefix / urlsplit(asset).path
        path.parent.mkdir(parents=True, exist_ok=True)
        response = requests.get(url, headers=HEADERS, timeout=60)
        response.raise_for_status()
        path.write_bytes(response.content)
        manifest.append({"source": url, "file": path.relative_to(ROOT).as_posix(),
                         "bytes": len(response.content), "sha256": sha256(response.content).hexdigest()})

    # Keep every rule and original runtime; only relocate the CSS asset URLs.
    styles = re.findall(r"<style>(.*?)</style>", source, flags=re.S)
    css = styles[0].replace("assets/", f"/{prefix}assets/")
    write(ROOT / "public" / "styles" / f"{name}.css", css)
    source = source.replace(f"<style>{styles[0]}</style>", f'<link rel="stylesheet" href="/styles/{name}.css" />', 1)
    script = re.search(r"<script>(.*?)</script>", source, re.S).group(1)
    write(ROOT / "public" / "scripts" / f"{name}.js", script)
    source = source.replace(f"<script>{script}</script>", f'<script src="/scripts/{name}.js"></script>', 1)
    source = source.replace('href="https://sinanwang142@gmail.com"', 'href="mailto:sinanwang142@gmail.com"')
    # Site-owned navigation stays inside the new installation. Canonicals stay
    # on the existing domains until the eventual DNS cutover.
    for other, url in SITES.items():
        target = "/" if other == "home" else f"/{other}/"
        source = re.sub(r'(<a\b[^>]*\bhref=")' + re.escape(url.rstrip('/')) + r'/?(?=")',
                        lambda m: m.group(1) + target, source)
    # Share cards must also be independent of the old Carrd hosting.
    source = source.replace(origin.rstrip('/') + '/assets/', '{{site_url}}/' + prefix + 'assets/')
    soup = BeautifulSoup(source, "html.parser")
    texts = {}
    publications = []
    if name == "home":
        rows = soup.select('.container-component.style-3.columns')
        for row in rows:
            paras = row.find_all('p')
            image_wrapper = row.select_one('.image-component')
            img = image_wrapper.img
            ids = [p['id'] for p in paras]
            publications.append({
                "title_html": inner(paras[0]), "authors_html": inner(paras[1]),
                "venue_html": inner(paras[2]),
                "links": [{"label": a.get_text(), "url": a['href']} for a in paras[3].find_all('a')] if len(paras) > 3 else [],
                "thumbnail": img.get('data-src') or img['src'],
                "thumbnail_alt": img.get('alt', ''),
                "layout": {"container_id": row['id'], "container_instance": int(row['id'].replace('container','')),
                           "image_id": image_wrapper['id'], "image_instance": int(image_wrapper['id'].replace('image','')),
                           "text_ids": ids,
                           "frame_class": ' '.join(image_wrapper.span.get('class', [])),
                           "deferred": img.has_attr('data-src')}
            })
        # Replace a contiguous run of publication containers in the raw source.
        first = source.index('<div id="' + rows[0]['id'] + '"')
        last = source.index('<p id="text45"')
        source = source[:first] + '{{publications}}' + source[last:]

    # Preserve raw inline markup (including spaces, bold names, and line breaks).
    for match in list(re.finditer(r'<(p|h[1-6]) id="([^"]+)"([^>]*)>(.*?)</\1>', source, re.S)):
        tag, ident, attrs, content = match.groups()
        texts[ident] = content
        source = source.replace(match.group(0), f'<{tag} id="{ident}"{attrs}>{{{{text.{ident}}}}}</{tag}>', 1)

    write(ROOT / 'src' / 'pages' / f'{name}.html', source)
    data = {"source_url": origin, "texts": texts}
    if publications:
        data['publications'] = publications
    write(ROOT / 'src' / 'data' / f'{name}.json', json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    print(f'{name}: {len(assets)} assets; {len(texts)} text blocks; {len(publications)} publications')
    return manifest


if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=5) as executor:
        manifest = [entry for result in executor.map(import_site, SITES.items()) for entry in result]
    write(ROOT / 'migration' / 'assets.json', json.dumps(manifest, indent=2) + '\n')
