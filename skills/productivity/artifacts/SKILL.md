---
name: artifacts
description: "Build, check and publish an artifact the person reads or tries: an HTML mock, prototype, report, diagram, rendered doc or static site. Use when making one, publishing a file to the Artifact Server, or updating one already published."
---

An **artifact** is a real file on disk, published as an immutable version to the Artifact Server (`artifacts` MCP server) and handed to the person with its review link. Work through the steps in order; each ends on its done-when line.

## 1. Shape

Pick the smallest form that does the job:

- **One self-contained `index.html`** by default: mocks, prototypes, reports, diagrams, rendered docs. Inline CSS, JS, SVG and small images; load libraries from pinned CDN URLs.
- **A finished directory** with `index.html` at its root for multi-page work or a built static site. Client-side routing publishes with `--spa`.

Save it inside the project at `artifacts/<slug>/`, with a kebab-case slug naming the thing (`checkout-flow-mock`). The local copy stays there: the Inbox attaches it and the next version starts from it.

Done when: the form and the path are chosen.

## 2. Build

- **Interactive UI** (forms, dialogs, menus, tabs, pickers): use UI SDK web components. Read [`references/ui-sdk.md`](references/ui-sdk.md) before writing markup.
- **Charts and dashboards**: follow the `dataviz` skill when it is installed.
- **Diagrams**: inline SVG, or Mermaid from a pinned CDN.
- **Everything else**: semantic HTML and one `<style>` block.

Make it read on its own: a title, a one-line purpose at the top, real or realistic data, and both light and dark schemes (`color-scheme: light dark`). Every control does something visible.

Done when: the file opens with no build step and nothing is a placeholder the person would have to imagine.

## 3. Check

Open it in a real browser (the `agent-browser` skill, Playwright, or the host's browser tool), served over `http://` when it loads module scripts from disk. Take a screenshot of the first screen, read the console, and click through the main flow once.

Done when: you hold a screenshot, the console shows zero errors, and every control in the main flow has been clicked once. Fix and repeat until all three hold.

## 4. Publish

Follow [`references/publish.md`](references/publish.md) for the exact calls. In short:

1. **Project**: `project_list`, pick the one matching the repo or client, else `Default`. Ask before creating a project.
2. **New or update**: `artifact_list` with `tag` set to the repo name. The same thing already published gets a new version (`artifact_get`, then `expectedCurrentVersionId`); a different thing gets a new artifact.
3. **Upload**: `scripts/manifest.py`, `artifact_create_upload`, `scripts/upload.py`, `artifact_commit_upload`.
4. **Tag** a new artifact with the repo name.

Done when: `artifact_commit_upload` returned a version and you have its `links.review`.

## 5. Hand off

- Give `links.review` first. Add `links.version` only when the raw file is useful.
- Keep bootstrap URLs, upload URLs and credentials out of chat and messages.
- **Plannotator Inbox**, when you have it: attach the local file (`attachments`), or put it on a choice's `Prototype:` line when it shows one option of a question, and write the review link beside it. Put the step-3 screenshot in the body as `![alt](path)`.

Done when: the person has the review link, and the Inbox message (if any) shows the file.

## Updating after feedback

Read review comments with `comment_list`. Edit the local file, run steps 3 to 5 again as a new version of the same artifact, then `comment_reply` and `comment_resolve` each thread you addressed.
