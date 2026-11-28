# UI SDK web components

UI SDK (Vercel, Apache-2.0, source at `vercel-labs/ui`, in beta) is an accessible component library shipped as `ui-*` custom elements. It works in a plain HTML file with no build step, which is why it suits artifacts.

## Before writing markup

Fetch `https://ui-sdk.dev/web.md`: the whole web-components doc in one file, written for a page that loads `web.js` and `web.css`. Per-component docs live at `https://ui-sdk.dev/docs/web-components/components/<name>.md`. Treat those pages as the source of truth for tag and attribute names; what follows is the shape, so a fetch failure does not leave you guessing.

## Load it

Pin an exact release so a published version keeps working. `web@0` redirects to the newest one; read the version from the redirect:

```bash
curl -sI https://ui-sdk.dev/web@0.js | grep -i '^location'   # location: /web@0.1.0-beta.19.js
```

Use that same version in both tags:

```html
<link rel="stylesheet" href="https://ui-sdk.dev/web@0.1.0-beta.19.css" />
<script type="module" src="https://ui-sdk.dev/web@0.1.0-beta.19.js"></script>
```

Each component loads the first time its tags appear on the page. Functions import from the same release, for example `import { createParts, definePrimitive } from "https://ui-sdk.dev/web@<version>/core.js"`.

## Markup shape

- Root `ui-<name>`, parts `ui-<name>-<part>`: `ui-popover`, `ui-popover-trigger`, `ui-popover-content`.
- Triggers and close parts wrap your own native element: `<ui-toggle><button type="button">Bold</button></ui-toggle>`. `as-child` binds a part to its first child: `<ui-menu-item as-child><a href="#settings">Settings</a></ui-menu-item>`.
- Initial state: `default-open`, `default-value`, `default-checked`, `default-pressed` (lists comma-separated).
- Events: `openchange`, `valuechange`, `pressedchange`. They do not bubble; read `event.detail.value`. Listen on the element itself.
- Setting a property or attribute from script fires no change event. Data lists (`items` on Select, Menu) are JS properties, set after `await customElements.whenDefined("ui-select")`.
- Unknown elements render inline: give layout roots (`ui-tabs`, `ui-accordion`, panels) `display: block` so they fill their container.
- Write `hidden` on popup content, backdrops and closed accordion panels, as the component docs do, so nothing flashes before the script loads.
- Keep dialogs outside forms. Popups use the top layer, so they need no portal.

## Styling

- `web.css` gives the default look and follows the OS light/dark scheme through `light-dark()`.
- Its rules sit in `@layer ui-sdk`, so your unlayered CSS wins. Put `@layer ui-sdk;` first in your `<style>` to fix the order.
- Theme through variables on `:root`: `--ui-background`, `--ui-foreground`, `--ui-primary`, `--ui-primary-foreground`, `--ui-muted`, `--ui-border`, `--ui-ring`, `--ui-radius` (default `0`), `--ui-font-sans`, `--ui-font-mono`, `--ui-font-size`.
- Style state with the attributes the elements set: `[data-pressed]`, `[data-disabled]`, `[data-slot="…"]`.

## Limits

- Needs the network: the CDN is the only source in a single-file artifact.
- A strict CSP must allow `https://ui-sdk.dev` in `script-src` and `style-src`; without `'unsafe-inline'` styles, add `<meta property="csp-nonce" />` to the head.
- Beta: APIs may change between 0.x releases, which is why the version is pinned.
