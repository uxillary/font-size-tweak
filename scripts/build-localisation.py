"""Render the bounded static locale pilot; stdlib only. Run --check in review/CI.

English pages stay hand-authored. Only marked language UI/head blocks are managed.
No network, deployment, analytics, application, or purchase operations occur.
"""
import argparse
import hashlib
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from string import Template
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'site-src'
DOCS = ROOT / 'docs'
MARKER = 'SEO08 language'


def read(path):
    return path.read_bytes().decode('utf-8')


def unmanage(text):
    return re.sub(r'<!-- SEO08 language (?:head|nav) -->.*?<!-- /SEO08 language -->', '', text, flags=re.S)


def fingerprint(text):
    return hashlib.sha256(unmanage(text).replace('\r\n', '\n').encode()).hexdigest()


def safe_file(relative):
    result = (DOCS / relative / 'index.html').resolve()
    if not result.is_relative_to(DOCS.resolve()):
        raise ValueError('Page path escapes docs')
    if relative and (not relative.endswith('/') or not re.fullmatch(r'[a-z0-9/-]+/', relative)):
        raise ValueError('Use stable lower-case directory URLs')
    return result


def render(template, values):
    return Template(template).substitute(values)


class ReviewText(HTMLParser):
    """Readable copy export, not a general Markdown converter."""
    def __init__(self):
        super().__init__()
        self.parts = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('p', 'li', 'h1', 'h2', 'h3'):
            self.parts.append('\n\n' + ({'li': '- ', 'h1': '## ', 'h2': '### ', 'h3': '#### '}.get(tag, '')))
        if tag == 'a':
            self.parts.append('[')
            self.links.append(attrs.get('href', ''))

    def handle_endtag(self, tag):
        if tag == 'a':
            self.parts.append('](' + self.links.pop() + ') ')
        if tag in ('p', 'li', 'h1', 'h2', 'h3', 'div'):
            self.parts.append('\n\n')

    def handle_data(self, data):
        self.parts.append(data)

    def markdown(self):
        return '\n\n'.join(re.sub(r'\s+', ' ', part).strip() for part in ''.join(self.parts).split('\n\n') if part.strip())


def build(check=False):
    config = json.loads(read(SOURCE / 'pages.json'))
    site = config['site_url']
    parsed = urlsplit(site)
    origin, base = f'{parsed.scheme}://{parsed.netloc}', parsed.path.rstrip('/')
    if parsed.scheme != 'https' or parsed.query or parsed.fragment:
        raise ValueError('Canonical site_url must be clean HTTPS')
    locales = {code: json.loads(read(SOURCE / f'locales/{code}.json')) for code in config['locales']}
    keys = set(locales['en'])
    for locale, strings in locales.items():
        if set(strings) != keys or not all(isinstance(v, str) and v.strip() for v in strings.values()):
            raise ValueError(f'Missing/empty/extra locale keys: {locale}')
        for key in keys:
            placeholders = lambda value: sorted(re.findall(r'\{[a-zA-Z][a-zA-Z0-9_]*\}', value))
            if placeholders(strings[key]) != placeholders(locales['en'][key]):
                raise ValueError(f'Placeholder mismatch: {locale}.{key}')

    def url(page, locale):
        return site + '/' + config['pages'][page][locale]

    def alternates(page):
        variants = config['pages'][page]
        return '\n'.join(f'  <link rel="alternate" hreflang="{code}" href="{url(page, code)}">' for code in variants) + f'\n  <link rel="alternate" hreflang="x-default" href="{url(page, "en")}">'

    def language_nav(page, locale, current_path):
        links = []
        for target, name in config['locales'].items():
            equivalent = page is not None and target in config['pages'][page]
            destination = url(page, target) if equivalent else (site + '/' + current_path if target == locale else url('home', target))
            current = ' aria-current="page"' if target == locale else ''
            label = name if equivalent or target == locale else locales[locale]['start_fallback']
            help_text = '' if equivalent or target == locale else f' title="{html.escape(locales[locale]["fallback_help"], quote=True)}"'
            # Same-origin path includes the GitHub Pages project prefix.
            links.append(f'<a href="{urlsplit(destination).path}" lang="{target}" hreflang="{target}"{current}{help_text}>{html.escape(label)}</a>')
        return f'  <nav class="container language-bar" aria-label="{locales[locale]["language"]}">' + ''.join(links) + '</nav>'

    outputs = {}
    # Every original discovery page gets context-aware language navigation. Preserve
    # all original metadata/body bytes outside our explicit managed insertions.
    sitemap = read(DOCS / 'sitemap.xml')
    map_base = re.sub(r'  <!-- SEO08 German URLs -->.*?  <!-- /SEO08 German URLs -->\r?\n', '', sitemap, flags=re.S)
    paths = []
    for entry in ET.fromstring(map_base):
        loc = entry.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc').text
        if not loc.startswith(site + '/'):
            raise ValueError('Sitemap URL is outside configured site')
        paths.append(loc[len(site) + 1:])
    english_paths = {v['en']: k for k, v in config['pages'].items()}
    for relative in paths:
        path = safe_file(relative)
        original = unmanage(read(path))
        page = english_paths.get(relative)
        if page and fingerprint(original) != config['english_source_sha256'][page]:
            raise ValueError(f'English source changed: {page}. Review its translation, then update the recorded fingerprint.')
        newline = '\r\n' if '\r\n' in original else '\n'
        head = f'<!-- {MARKER} head -->\n  <link rel="stylesheet" href="{base}/assets/localisation.css">\n' + (alternates(page) + '\n' if page else '') + f'<!-- /{MARKER} -->'
        nav = f'<!-- {MARKER} nav -->\n' + language_nav(page, 'en', relative) + f'\n<!-- /{MARKER} -->'
        if original.count('</head>') != 1 or original.count('</header>') < 1:
            raise ValueError(f'English page lacks expected shell: {path}')
        changed = original.replace('</head>', head.replace('\n', newline) + '</head>', 1)
        changed = changed.replace('</header>', nav.replace('\n', newline) + '</header>', 1)
        outputs[path] = changed

    review = ['# German website copy — SEO08B review', '', config['review']['de']['status'] + ' ' + config['review']['de']['acceptance_standard'], '', f'Date: {config["review"]["de"]["date"]}', '', 'Terminology source: ' + config['review']['de']['terminology_source'], '', 'Microsoft: ' + config['review']['de']['microsoft_source'], '', 'Read for natural formal Sie usage, technical accuracy, limitations, purchase eligibility and English-app disclosure. Compare against the English source linked for each page. Generated from the exact source used for the HTML; edit content/de or locales/de.json, then rebuild.', '', '## Shared strings and metadata', '', '| Key | English reference | German |', '| --- | --- | --- |']
    for key in sorted(keys):
        cells = [key, locales['en'][key], locales['de'][key]]
        review.append('| ' + ' | '.join(cell.replace('|', '\\|') for cell in cells) + ' |')
    template = read(SOURCE / 'layouts/page.html')
    german_urls = []
    for page, variants in config['pages'].items():
        for locale in variants:
            if locale == 'en':
                continue
            strings = {key: html.escape(value, quote=True) for key, value in locales[locale].items()}
            canonical = url(page, locale)
            common = {'base': base, 'home': base + '/' + config['pages']['home'][locale], 'explorer_url': base + '/' + config['pages']['explorer'][locale]}
            body = render(read(SOURCE / f'content/{locale}/{page}.html'), common)
            title = locales[locale][page + '_title']
            description = locales[locale][page + '_description']
            entity = {'@context': 'https://schema.org', '@type': 'WebPage', '@id': canonical + '#content', 'url': canonical, 'inLanguage': locale, 'name': title, 'description': description}
            if page == 'home':
                entity['about'] = {'@type': 'SoftwareApplication', 'name': 'Font Size Tweak', 'operatingSystem': 'Windows 10, Windows 11', 'applicationCategory': 'UtilitiesApplication', 'downloadUrl': 'https://github.com/uxillary/font-size-tweak/releases/latest', 'license': 'https://opensource.org/license/mit'}
            else:
                entity['mainEntity'] = {'@type': 'Article', '@id': canonical + '#article', 'headline': title, 'description': description, 'inLanguage': locale, 'mainEntityOfPage': canonical}
                entity['breadcrumb'] = {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Font Size Tweak', 'item': url('home', locale)}, {'@type': 'ListItem', 'position': 2, 'name': locales[locale]['explorer_breadcrumb'], 'item': canonical}]}
            values = {**strings, **common, 'locale': locale, 'origin': origin, 'canonical': canonical, 'alternates': alternates(page), 'language_nav': language_nav(page, locale, variants[locale]), 'title': html.escape(title, quote=True), 'description': html.escape(description, quote=True), 'image_alt': strings[page + '_image_alt'], 'og_type': 'website' if page == 'home' else 'article', 'body': body, 'schema': json.dumps(entity, ensure_ascii=False).replace('<', '\\u003c')}
            outputs[safe_file(variants[locale])] = render(template, values)
            german_urls.append(canonical)
            reader = ReviewText()
            reader.feed(body)
            review.extend(['', f'# {title}', '', f'English source: {url(page, "en")}', '', 'English content fingerprint: `' + config['english_source_sha256'][page] + '`', '', reader.markdown()])
    block = '  <!-- SEO08 German URLs -->\n' + ''.join(f'  <url><loc>{loc}</loc></url>\n' for loc in german_urls) + '  <!-- /SEO08 German URLs -->\n'
    outputs[DOCS / 'sitemap.xml'] = map_base.replace('</urlset>', block.replace('\n', '\r\n' if '\r\n' in map_base else '\n') + '</urlset>')
    review.extend(['', '## Acceptance and review record', '', '- Owner visual acceptance: ' + config['review']['de']['owner_visual_acceptance'], '- Publication authorisation: ' + config['review']['de']['publication_authorisation'], '- AI linguistic/technical review: independent reviewer; targeted back-translation passed, 2026-12-06.', '- Human native-speaker review: not performed; desirable but not mandatory for this ordinary website content. No human certification is claimed.', '- Changes since initial review: clarified Free wording and setting persistence; matched the exact English button label Undo Last Change.', ''])
    outputs[SOURCE / 'review/de.md'] = '\n'.join(review)
    stale = []
    for path, content in outputs.items():
        if path.exists() and read(path) == content:
            continue
        stale.append(path.relative_to(ROOT).as_posix())
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content.encode('utf-8'))
    if check and stale:
        raise SystemExit('Generated output is stale: ' + ', '.join(stale))
    print(f'{"CHECK PASS" if check else "BUILD PASS"}: {len(config["pages"])} translated page IDs; {len(paths)} English pages; {len(stale)} {"stale" if check else "updated"} outputs; locale keys/placeholders/source fingerprints valid.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--serve', action='store_true', help='Loopback-only preview mounted at the real GitHub Pages project prefix')
    parser.add_argument('--port', type=int, default=8766)
    args = parser.parse_args()
    build(args.check)
    if args.serve:
        prefix = urlsplit(json.loads(read(SOURCE / 'pages.json'))['site_url']).path.rstrip('/')

        class PreviewHandler(SimpleHTTPRequestHandler):
            def translate_path(self, path):
                return super().translate_path(path[len(prefix):])

            def send_head(self):
                if self.path == '/':
                    self.send_response(302)
                    self.send_header('Location', prefix + '/')
                    self.end_headers()
                    return None
                if not urlsplit(self.path).path.startswith(prefix + '/'):
                    self.send_error(404)
                    return None
                return super().send_head()

        server = ThreadingHTTPServer(('127.0.0.1', args.port), partial(PreviewHandler, directory=str(DOCS)))
        print(f'Preview: http://127.0.0.1:{args.port}{prefix}/de/ (Ctrl+C to stop)', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
