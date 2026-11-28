# Worked example: UI SDK web components

UI SDK is an accessible component library from Vercel, published under Apache-2.0 at `vercel-labs/ui` and still in beta. It ships as `ui-*` custom elements, so it works in a plain HTML page. It loads its components as modules, which makes it the bundling case in [`libraries.md`](libraries.md).

## Before writing markup

Fetch `https://ui-sdk.dev/web.md`, the whole web-components doc in one file. Each component has its own page at `https://ui-sdk.dev/docs/web-components/components/<name>.md`. Those pages are the source of truth for tag and attribute names. The notes below give the shape, for when a fetch fails.

## Make it self-contained

Keep the stylesheet tag from the docs, pinned to an exact version. Leave out the `web.js` script tag. Then bundle the components the page uses:

```html
<link rel="stylesheet" href="https://ui-sdk.dev/web@0.1.0-beta.19.css" />
```

```bash
python3 SKILL/scripts/inline.py artifacts/<slug>/index.html \
  --npm @ui-sdk/web@0.1.0-beta.19 --npm @ui-sdk/core@0.1.0-beta.19 \
  --import @ui-sdk/web/tabs --import @ui-sdk/web/dialog
```

Use one `--import @ui-sdk/web/<component>` per component. A component's name is its root tag without `ui-`, so `<ui-alert-dialog-content>` belongs to `alert-dialog`. Three components came to about 250 KB. `npm view @ui-sdk/web dist-tags` shows the newest release. Use the same version in the stylesheet URL and both packages.

## Markup shape

- The root is `ui-<name>` and its parts are `ui-<name>-<part>`, as in `ui-popover`, `ui-popover-trigger` and `ui-popover-content`.
- Triggers and close parts wrap your own native element: `<ui-toggle><button type="button">Bold</button></ui-toggle>`. `as-child` binds a part to its first child, as in `<ui-menu-item as-child><a href="#settings">Settings</a></ui-menu-item>`.
- `default-open`, `default-value`, `default-checked` and `default-pressed` set the starting state. Lists are comma-separated.
- The elements fire `openchange`, `valuechange` and `pressedchange`. These events do not bubble, so listen on the element itself and read `event.detail.value`.
- Setting a property or attribute from script fires no change event. Data lists such as `items` on Select and Menu are JavaScript properties. Set them after `await customElements.whenDefined("ui-select")`.
- Browsers render unknown elements inline. Give layout roots such as `ui-tabs`, `ui-accordion` and their panels `display: block` so they fill their container.
- Write `hidden` on popup content, backdrops and closed accordion panels, as the component docs do, so nothing flashes before the script runs.
- Keep dialogs outside forms. Popups open in the top layer and need no portal.

## Styling

- `web.css` gives the default look and follows the system light or dark scheme through `light-dark()`.
- Its rules sit in `@layer ui-sdk`, so your unlayered CSS wins. Put `@layer ui-sdk;` first in your `<style>` to fix the layer order.
- Theme it with variables on `:root`. The main ones are `--ui-background`, `--ui-foreground`, `--ui-primary`, `--ui-primary-foreground`, `--ui-muted`, `--ui-border`, `--ui-ring`, `--ui-radius` (default `0`), `--ui-font-sans`, `--ui-font-mono` and `--ui-font-size`.
- Style state with the attributes the elements set, such as `[data-pressed]`, `[data-disabled]` and `[data-slot="…"]`.
- Your own CSS can use the `--ui-*` variables only while `web.css` is in the page. Give each a fallback, as in `var(--ui-foreground, CanvasText)`, so the page still reads without it.
