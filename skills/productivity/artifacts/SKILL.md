---
name: artifacts
description: "Build, check and publish an artifact the person reads or tries: an HTML mock, prototype, report, diagram, rendered doc or static site. Use when making one, publishing a file to the Artifact Server, or updating one already published."
---

An **artifact** is a real file on disk that you publish to the Artifact Server (`artifacts` MCP server) as an immutable version, then hand to the person with its review link. Work through the steps in order. Each step ends on a done-when line.

## 1. Shape

Pick the smallest form that does the job.

- One `index.html` is the default, for mocks, prototypes, reports, diagrams and rendered docs.
- A finished directory with `index.html` at its root suits multi-page work or a built static site. Publish it with `--spa` when it routes on the client.

Save it inside the project at `artifacts/<slug>/`, where the slug names the thing in kebab case (`checkout-flow-mock`). Keep the local copy. The Inbox attaches it, and the next version starts from it.

Done when: you have chosen the form and the path.

## 2. Build

Use whatever tools suit the content and the person: any component library, charting library, diagram tool or plain HTML. One rule holds for all of them. **The page carries every script and stylesheet inline.** The Review viewer and the Inbox preview render the HTML in a sandbox that blocks scripts and styles from other hosts. A page that loads its library from a CDN works when opened directly and breaks in review, unstyled and with dead controls. Images and fonts may stay remote.

Write the page with your library's normal CDN tags, then make it self-contained:

```bash
python3 SKILL/scripts/inline.py artifacts/<slug>/index.html
```

`SKILL` is this skill's folder. [`references/libraries.md`](references/libraries.md) covers the cases one command does not: libraries split into many modules, diagram tools, and fonts. Read it when the script refuses a file or the library is not a single-file build.

Make the page readable on its own. Give it a title, one line at the top saying what it is for, real or realistic data, and light and dark schemes (`color-scheme: light dark`). Every control does something the person can see.

Done when: `inline.py --check` prints `self-contained`, and the page has no placeholder the person would have to imagine.

## 3. Check

Open the page in any real browser you can drive: a browser automation skill or CLI, Playwright, or the host's own browser tool. Read the console, click through the main flow once, and take a screenshot.

When Playwright is installed, also run `scripts/review-check.mjs`. It loads the page inside a copy of the Review viewer's sandbox and CSP at phone width, which is where the person usually opens it. It saves a screenshot and lists anything the viewer would block. Setup notes are in the comment at its top.

Done when: the console shows zero errors, every control in the main flow has been clicked once, and you have looked at the screenshot. Fix and repeat until all three hold.

## 4. Publish

[`references/publish.md`](references/publish.md) has the exact calls. In order:

1. Call `project_list` and pick the project that matches the repo or client, or `Default` when none does. Ask the person before creating a project.
2. Call `artifact_list` with `tag` set to the repo name. If this thing is already published, publish a new version of it (`artifact_get`, then `expectedCurrentVersionId`). Otherwise create a new artifact.
3. Upload with `scripts/manifest.py`, `artifact_create_upload`, `scripts/upload.py` and `artifact_commit_upload`.
4. Tag a new artifact with the repo name.

Done when: `artifact_commit_upload` has returned a version and you have its `links.review`.

## 5. Hand off

Give the person `links.review` first. Add `links.version` only when the raw file helps. Bootstrap URLs, upload URLs and credentials stay out of chat and messages.

In the Plannotator Inbox, attach the local file with `attachments` and write the review link beside it. When the artifact shows one option of a question, put the file on that choice's `Prototype:` line instead. Put the step 3 screenshot in the body as `![alt](path)`.

Done when: the person has the review link, and any Inbox message shows the file.

## Updating after feedback

Read review comments with `comment_list`. Edit the local file and run steps 2 to 5 again as a new version of the same artifact. Then answer each thread you addressed with `comment_reply` and close it with `comment_resolve`.
