---
name: publish-document
description: Publish a document as a Super Agent OS artifact with its own link. Use when the person asks for a Super Agent OS artifact, or for a doc, report, plan, proposal, agenda, brief, notes or write-up published as a link through Super Agent OS, to share, send or open on a phone. Plain requests to write a document stay local. For forms use collect-responses; for slides use present-slides.
metadata:
  area: artifacts
---

# Publish a document

"Artifact" here means a Super Agent OS artifact: a hosted page with a link. Not a file in the chat.

Write the markdown, publish it, give the link. One call; no search needed. Publishing something new needs no lookup first: do not list artifacts or collections to check for duplicates. Use a specific slug (subject and date) so it cannot collide; a result with `version` above 1 means you overwrote an older page, so roll it back (manage-artifacts).

`super_publish`:

```json
{"template": {"slug": "markdown-viewer"}, "slug": "q3-plan", "visibility": "private",
 "values": {"document": {"title": "Q3 plan", "subtitle": "What ships and who owns it", "markdown": "## Goals\n\n..."}}}
```

- `slug`: lowercase-kebab, 3 to 63 characters, named after the subject. The same slug again is a new version at the same link.
- Never send markdown as `html`.

## Write it well

The person gave you little; make the page complete anyway. Use only facts they gave or you can verify. Mark a gap as "To confirm", do not invent it.

- Title goes in `title`, not in the markdown. Sections start at `##`; never skip a level.
- Lead with the answer or the decision, then detail.
- Tables for comparisons (six columns at most reads on a phone).
- At most one callout per section: `> [!NOTE]`, `> [!WARNING]`.
- Mermaid fences for flows and timelines.
- Numbers worth seeing get a chart or a stat. Types: `bar line area stacked pie donut`.

````
:::chart{type="bar" title="Revenue by month" x="month" y="revenue"}
```csv
month,revenue
Jan,10
Feb,14
```
:::
````

- Layout blocks (cards, columns, tabs), video and the full block list: https://superagentos.sh/markdown-catalog.json. Quote every attribute value. Fetch it only if you need a block not shown here.

## Revise

1. `super_run_read {"operation": "artifacts.read", "args": {"artifact": "q3-plan", "path": "_source.md"}}` and note `version`.
2. Publish the same slug with the edited text and `values.document.baseVersion` set to that version. This keeps edits people made in the browser.

## Finish

Put the URL on its own line. Say who can open it: `private` is only the person and people they share with. To share with someone or make it public, use manage-artifacts, and only when asked.

If a call is refused, read `message` and `fix` and change the call. Never repeat it unchanged. `invalid_values` lists every problem at once.

If your tools are named per operation (`artifacts_publish`, `artifacts_read`), call that tool with the same arguments. If you have no Super Agent OS tools at all, the person needs to connect `https://mcp.superagentos.sh/mcp`.
