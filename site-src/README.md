# Static localisation sources

Run from the Free repository with Python 3.9+ (standard library only):

```powershell
python scripts/build-localisation.py
python scripts/build-localisation.py --check
python scripts/build-localisation.py --check --serve --port 8766
```

If `python` is an unconfigured shim, use an installed Python executable. Preview
is loopback-only at <http://127.0.0.1:8766/font-size-tweak/>. The server exposes
only `docs/`, mounted at the production project prefix. Stop with Ctrl+C.

`pages.json` maps exactly two equivalent page IDs: the landing/download page and
the File Explorer font-size guide. Locales are `en`, `de`, `fr`, `es`, matching
the implemented Pro catalogue in `codex/i18n05-multilingual-0.2.0` at `48ea0ff`
(`src/i18n/locales.ts` and `resources.ts`). Main has no i18n catalogue. Polish,
Brazilian Portuguese and Japanese were research candidates, not implemented app
languages; this batch does not publish speculative translations for them.

Edit `locales/<locale>.json` for shared UI/metadata and
`content/<locale>/{home,explorer}.html` for complete page bodies. The shared
layout reuses assets, CSS and official download destinations. Body fragments are
trusted repository content. No framework, dependency or deployment step is added.
English bodies remain hand-authored. Never edit generated translations directly.

The renderer checks dictionary keys, nonempty values, named placeholders, required
template slots and English-source fingerprints. It emits six translated HTML
pages, reciprocal alternates, English x-default, self-canonicals, sitemap additions
and individual `review/{de,fr,es}.md` exports. `--check` performs no writes and fails
on stale output. Generated files are checked in for the established GitHub Pages
model. When English source content changes, review affected translations before
updating `english_source_sha256`. Fingerprints use UTF-8/LF and exclude managed
SEO08 blocks.

All eight English discovery pages receive language navigation. Equivalent pages
switch in context; other English guides explicitly offer each locale's start page
and have no false translated equivalent. `{language}` in fallback strings is an
autonym from the manifest. Links and download fallbacks work without JavaScript.
No browser-language redirects, analytics changes or dynamic English release copy
are introduced. English content and metadata are unchanged outside managed blocks.
German body copy, templates, styles and established URLs remain intact; its
navigation/alternate sets now include French and Spanish.

Use the Pro terminology files and reusable glossary, with natural inflection:
French *préréglage*, *historique*, *tailles d’origine*; Spanish *preajuste*,
*historial*, *tamaños originales*. Original means captured values before the first
change, never assumed Windows defaults. Preserve the visible English Free control
names and explain them locally. Free itself remains English. Microsoft source
links and exact source fingerprints are included in each review export.

The approved ordinary-content standard is context-aware AI translation, separate
AI linguistic and technical review, targeted back-translation, terminology checks,
automated validation, responsive layout and keyboard checks. Native-speaker review
is desirable, not mandatory; no human verification is claimed. Actual review status
and findings are recorded per locale in `pages.json` and its generated export.
Commercial, legal, licensing and purchase approval requirements remain unchanged.

German visuals and publication were owner-approved in SEO08B.1. French and Spanish
require owner visual acceptance and **separate publication authorisation**. A build
or review result does not authorise any commit, push or deployment. The existing
Pro SEO08 report records batch acceptance and the full set of local preview links.
