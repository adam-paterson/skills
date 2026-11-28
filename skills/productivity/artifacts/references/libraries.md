# Making any library self-contained

The Review viewer renders the page in a sandboxed frame. Its CSP lets scripts and styles run only from inline code or the Artifact Server itself. Images, fonts and media may load from any host. Everything below gets a library's code into the page. `SKILL` is this skill's folder.

## Single-file builds

Most charting and UI libraries publish one file that runs alone, as a UMD or IIFE build, a `.min.js`, or a module with no imports. Write its CDN tag as the library documents it, pinned to an exact version, and run:

```bash
python3 SKILL/scripts/inline.py artifacts/<slug>/index.html
```

The script downloads each remote `<script src>` and stylesheet `<link>`, writes its contents into the page and marks each one with `data-inlined-from`. It rewrites relative `url()` paths in CSS to absolute ones, so fonts and images keep loading. Chart.js from `cdn.jsdelivr.net/npm/chart.js@<version>/dist/chart.umd.min.js` is one example.

## Libraries split into modules

Some libraries ship as modules that import other files at runtime. The script refuses those and tells you so. Bundle them from npm instead:

```bash
python3 SKILL/scripts/inline.py artifacts/<slug>/index.html \
  --npm <package>@<version> --import <entry> [--import <entry> ...]
```

esbuild bundles each `--import` entry and its dependencies into one inline module script between `<!-- inline:bundle:start -->` and `<!-- inline:bundle:end -->`. A rerun replaces that block. Pass `--npm` once per package, peer dependencies included. Remove the library's CDN `<script>` tag first, and keep its stylesheet `<link>`, which the same run inlines.

[`ui-sdk.md`](ui-sdk.md) is a worked example with UI SDK web components.

## Diagrams

Render the diagram to SVG at build time and paste the SVG into the page. Mermaid, for example, renders with `npx -y @mermaid-js/mermaid-cli -i diagram.mmd -o diagram.svg`. Graphviz renders with `dot -Tsvg`. A runtime renderer loaded in the page would also work through `inline.py`, but it adds megabytes and renders more slowly.

## Fonts and images

These may stay remote. For an artifact that should also work offline, embed small images as `data:` URLs and use the system font stack.

## Checking

`inline.py --check` lists every remote script or stylesheet left in the page, and exits 1 if there is any. It changes nothing.
