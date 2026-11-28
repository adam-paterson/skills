# Publishing to the Artifact Server

The server is remote: it cannot read your disk and refuses inline content. You describe the files, PUT their bytes, then commit. `SKILL` below is this skill's folder.

## Calling the tools

- **Claude Code, Codex, other MCP hosts**: the `artifacts` MCP server's tools, by name.
- **Pi**: `mcporter call artifacts.<tool> --args '<json>' --output json`.

Run `artifact_capabilities` once when limits or sharing modes matter.

## Steps

1. Describe the files. The output is exactly the `artifact_create_upload` arguments:

   ```bash
   python3 SKILL/scripts/manifest.py artifacts/<slug>/index.html --project <projectId> > "$TMP/manifest.json"
   ```

   Pass a directory instead of a file for a multi-file artifact; add `--spa` for client-side routing, `--entry <rel>` when the entry is not `index.html`.

2. Call `artifact_create_upload` with that JSON. Save its whole response to `$TMP/plan.json`. In Pi, one pipe does both:

   ```bash
   mcporter call artifacts.artifact_create_upload --args "$(cat "$TMP/manifest.json")" --output json > "$TMP/plan.json"
   ```

   Upload URLs expire after about an hour.

3. PUT the bytes. The script reads the credential itself and never prints it:

   ```bash
   python3 SKILL/scripts/upload.py artifacts/<slug>/index.html "$TMP/plan.json"
   ```

   Same path as step 1. Every line must start `200`.

4. Call `artifact_commit_upload` with `uploadId` from the plan, a fresh `idempotencyKey` (16+ characters, e.g. `<slug>-<unix time>`; reuse it only to retry this same commit), and a `target`:

   - New: `{"kind": "new_artifact", "name": "<Readable name>", "tags": ["<repo>"]}`. Sharing defaults to `account_required`; use `public_link` only when the person asks for it.
   - Update: `{"kind": "new_version", "artifactId": "<id>", "expectedCurrentVersionId": "<current version id from artifact_get>"}`. On a version conflict, `artifact_get` again and look at what changed before retrying.

5. Read `links.review` from the result.

`$TMP` is the host's scratch directory (`$CLAUDE_JOB_DIR/tmp` in a Claude Code background job, else a `mktemp -d`).

## Credential

`upload.py` uses `$ARTIFACT_SERVER_AGENT_TOKEN`, else `~/.config/mcp/artifact-server-token`. When neither exists, stop and tell the person which one to set; the token lives only on their machines.

## Names and tags

- Name: what the person would call it ("Checkout flow mock"), not the slug.
- Tags: the repo name (the folder name of `git rev-parse --show-toplevel`). Outside a repo, the client or topic.
