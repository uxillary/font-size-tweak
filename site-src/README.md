# Static localisation sources

Run from the Free repository with Python 3.9+ (standard library only):

```powershell
python scripts/build-localisation.py
python scripts/build-localisation.py --check
python scripts/build-localisation.py --check --serve --port 8766
```

If `python` is an unconfigured shim, use an installed Python executable. Preview is
loopback-only at <http://127.0.0.1:8766/font-size-tweak/de/> and
<http://127.0.0.1:8766/font-size-tweak/de/guides/explorer-schriftgroesse/>. The server
exposes only `docs/`, mounted at the production project prefix. Stop with Ctrl+C.

Edit `locales/de.json` for shared UI/metadata and `content/de/*.html` for complete
page bodies. The layout is shared; assets, CSS and download destinations are reused.
The HTML fragments are trusted repository content, not translator-supplied scripts.
The renderer escapes plain-text fields, checks dictionary key/placeholder parity
and rejects missing template slots. Only the two manifest page IDs have German
outputs. No automatic browser-language detection or redirect is used.

`pages.json` maps equivalent pages. All English discovery pages receive a small
language bar; untranslated pages link explicitly to the German start page and are
not hreflang equivalents. Original English content, metadata, analytics scripts
and existing URLs remain hand-authored and unchanged outside marked SEO08 blocks.
German pages introduce no analytics script or dynamic release renderer; their
static links use the same official latest-release fallback as the English site.
No English-string JavaScript is loaded on them.

The renderer emits the two German pages, marked English language UI/alternate
blocks, sitemap additions and `review/de.md` (the complete copy for independent
review). Generated files are checked in for the existing GitHub Pages publishing
model; no new deployment step or dependency is necessary. Never edit generated
German HTML directly. `--check` performs no writes and fails if output is stale.

Translation status is **AI-assisted, with independent AI linguistic/technical
review and targeted back-translation completed**. The owner accepts this standard
for ordinary website content and has approved this pilot's visuals and publication.
Human native-speaker review is desirable, not a mandatory gate; it has not occurred
and is not claimed. Commercial/legal approval requirements remain unchanged.
The review export contains the exact copy, English source links, terminology
references, fingerprints and the actual acceptance status. Generating output alone
does not authorise publication of future work.

When English source content changes, the recorded SHA-256 fingerprint check fails.
Review/update the corresponding translation first, then update its
`english_source_sha256` in the manifest and rebuild. Fingerprints use UTF-8 with LF
line endings and exclude managed SEO08 blocks. Keep internal IDs and technical
values untranslated. Terms such as Originalwerte, Voreinstellung and Verlauf match
the existing Pro desktop glossary; Free's visible English control names remain
English and are explained in German. Do not imply Free itself is localised.

For a future language, separately author and review its dictionary and complete
body files, add its autonym/paths to the manifest, and verify equivalent-page
links, self-canonicals, reciprocal alternates, fallback language links and layouts.
Supply that language's social locale and breadcrumb values in its dictionary;
this pilot creates no additional locale or placeholder route.
Metadata and breadcrumb labels are dictionary values, so future reviewed languages
reuse the same shell without duplicating it.
