---
name: present-slides
description: Make a slideshow or presentation on Super Agent OS, or group several artifacts into one project presented in order. Use when the person asks for slides, a deck, pitch, keynote or presentation, or wants pages put together, ordered, bundled or shown one after another.
metadata:
  area: artifacts
---

# Slides and projects

Two different things. Choose by what the person has:

- Content to turn into slides: **a deck**, one artifact.
- Pages that already exist, or distinct pages (a doc, a dashboard, a form) to show in order: **a project**.

New pages need no lookup first: publish them and create the project.

## A deck

`super_publish`:

```json
{"template": {"slug": "slideshow"}, "slug": "q3-results", "visibility": "private",
 "values": {"deck": {"title": "Q3 results", "slides": [
   {"type": "title", "title": "Q3 results", "notes": "Why we are here."},
   {"type": "big-number", "value": "+18%", "label": "revenue vs Q2"},
   {"type": "chart", "title": "Revenue", "chart": {"kind": "bar", "labels": ["Jul", "Aug", "Sep"], "series": [{"name": "Revenue", "values": [10, 12, 15]}]}},
   {"type": "list", "title": "Next", "items": ["Ship billing", "Hire support"]},
   {"type": "closing", "title": "Questions?"}]}}}
```

Slide types and what each needs: `title`, `section`, `closing` (title); `list` (title, items); `big-number` (value up to 16 characters, label); `chart` (title, chart with kind `bar|line|donut`); `quote` (quote); `two-column` (left, right); `image` (image); `code` (code); `diagram` (diagram).

Plain text is quicker: `{"deck": {"title": "…", "markdown": "# One\n\n---\n\n# Two"}}`, slides split by `---`. Themes: `stage`, `paper`, `field`. Up to 80 slides.

One idea per slide, about a slide per minute, speaker notes on each. Use only the person's facts and numbers; never invent data for a chart. If `invalid_values` comes back it lists every problem: fix them all, publish once.

Change a deck by publishing the same slug again.

## A project

Publish each page first, then:

```json
super_run_write {"operation": "workspaces.create", "args": {"title": "Board pack", "artifacts": ["q3-results", "q3-plan"]}}
super_run_write {"operation": "workspaces.add", "args": {"project": "board-pack-3f9a1c", "artifacts": ["budget"]}}
super_run_write {"operation": "workspaces.update", "args": {"project": "board-pack-3f9a1c", "move": {"artifact": "budget", "to": 1}}}
```

Name the project by the `slug` (or `id`) `workspaces.create` answered: the slug ends in a code, so `board-pack` alone is not found. The order of `artifacts` is the presentation order; `move.to` counts from 1. The result's `url` is the presentation link. Find an existing project with `super_run_read {"operation": "workspaces.list", "args": {}}`.

A new project is private. Sharing it is separate and only on request:

- Named viewers: `artifacts.share {"project": "board-pack-3f9a1c", "emails": [...]}` (viewer only, emails them).
- Public: `workspaces.update {"project": "board-pack-3f9a1c", "visibility": "public"}`. `confirm_private` means it holds private pages: ask the person before adding `"confirm": true`.

Downloads do not work inside the project viewer.

## Finish

The deck or project URL on its own line, and who can open it.

If your tools are named per operation (`artifacts_publish`, `workspaces_create`), call that tool with the same arguments. With no Super Agent OS tools, the person needs to connect `https://mcp.superagentos.sh/mcp`.
