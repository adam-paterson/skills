# Publishing to the Artifact Server

The server is remote. It cannot read your disk and refuses inline content, so you describe the files, PUT their bytes, then commit. `SKILL` below is this skill's folder, and `$TMP` is the host's scratch directory (`$CLAUDE_JOB_DIR/tmp` in a Claude Code background job, otherwise a `mktemp -d`).

## Calling the tools

In Claude Code, Codex and other MCP hosts, call the `artifacts` MCP server's tools by name. In Pi, call them through mcporter with `mcporter call artifacts.<tool> --args '<json>' --output json`.

Run `artifact_capabilities` once when limits or sharing modes matter.

## Steps

1. Describe the files. The script prints exactly the arguments `artifact_create_upload` takes.

   ```bash
   python3 SKILL/scripts/manifest.py artifacts/<slug>/index.html --project <projectId> > "$TMP/manifest.json"
   ```

   Pass a directory instead of a file for a multi-file artifact. Add `--spa` when it routes on the client, and `--entry <rel>` when the entry is not `index.html`.

2. Call `artifact_create_upload` with that JSON and save its whole response to `$TMP/plan.json`. In Pi, one command does both.

   ```bash
   mcporter call artifacts.artifact_create_upload --args "$(cat "$TMP/manifest.json")" --output json > "$TMP/plan.json"
   ```

   The upload URLs expire after about an hour.

3. PUT the bytes. The script reads the credential itself and never prints it. Give it the same path as step 1. Every line it prints must start with `200`.

   ```bash
   python3 SKILL/scripts/upload.py artifacts/<slug>/index.html "$TMP/plan.json"
   ```

4. Call `artifact_commit_upload` with the plan's `uploadId`, a new `idempotencyKey` of at least 16 characters such as `<slug>-<unix time>`, and a `target`. Reuse a key only to retry the same commit.

   For a new artifact, the target is `{"kind": "new_artifact", "name": "<Readable name>", "tags": ["<repo>"]}`. Sharing defaults to `account_required`. Use `public_link` only when the person asks for it.

   For a new version, the target is `{"kind": "new_version", "artifactId": "<id>", "expectedCurrentVersionId": "<current version id from artifact_get>"}`. If the server reports a version conflict, call `artifact_get` again and look at what changed before you retry.

5. Read `links.review` from the result.

## Credential

`upload.py` reads `$ARTIFACT_SERVER_AGENT_TOKEN`, or `~/.config/mcp/artifact-server-token` when the variable is unset. If neither exists, stop and tell the person which one to set. The token lives only on their machines.

## Names and tags

Name the artifact the way the person would, as in "Checkout flow mock", not by its slug. Tag it with the repo name, which is the folder name of `git rev-parse --show-toplevel`. Outside a repo, tag it with the client or topic.
