# UI SDK web components

UI SDK (Vercel, Apache-2.0, source at `vercel-labs/ui`, in beta) is an accessible component library shipped as `ui-*` custom elements. It works in a plain HTML file with no build step, which is why it suits artifacts.

## Before writing markup

Fetch `https://ui-sdk.dev/web.md`: the whole web-components doc in one file. Per-component docs live at `https://ui-sdk.dev/docs/web-components/components/<name>.md`. Treat those pages as the source of truth for tag and attribute names; what follows is the shape, so a fetch failure does not leave you guessing.

## Load it: inline, never from the CDN

The docs load `https://ui-sdk.dev/web.js` and `web.css` from the CDN. Leave those two tags out: the Review viewer blocks them and the page renders unstyled, with every component dead. Write the markup, then inline the components the page uses:

```bash
python3 SKILL/scripts/inline-ui-sdk.py artifacts/<slug>/index.html
```

It finds every `<ui-*>` tag, bundles those components and `web.css` (pinned to one release; `--version` changes it), and writes them between `<!-- ui-sdk:start -->` and `<!-- ui-sdk:end -->` in `<head>`. Three components came to about 250 KB. Rerun it after adding a component; it replaces its own block. Needs node and npm.

Your own CSS can use the `--ui-*` variables only because `web.css` is inlined with them. Give each one a fallback when the page should still read without UI SDK: `var(--ui-foreground, CanvasText)`.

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

- Beta: APIs may change between 0.x releases, which is why `inline-ui-sdk.py` pins one. Find the newest with `npm view @ui-sdk/web dist-tags`.
