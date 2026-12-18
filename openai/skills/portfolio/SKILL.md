---
name: portfolio
description: Set up and run portfolio management on Super Agent OS Memory - one Memory per project, a private Staffing roster with rates, saved Portfolio views - and collect project facts, people and weekly hours from transcripts and time sheets without losing or inventing anything. Use for a services firm, a project pipeline, revenue, margin, utilisation, capacity or "did the portfolio grow".
metadata:
  area: memory
---

# Portfolio on Memory

Each project has its own Memory. A Staffing Memory holds people with their rates and capacity, and only leadership and finance can open it. Reports add up hours across every Memory the reader can open. Money is worked out from the rates only for someone who can open Staffing. Never copy a rate, revenue or cost into a project Memory, a note, a file or a message.

Discover current argument schemas with `super_search` before the first call of each operation.

## Set up

1. Ask which template fits. Use `services-firm` for hourly delivery work, or `project-pipeline` for stage-gate intake. Call `memory.template_apply {template}` without `confirm`, show the person what it would create, then call it again with `confirm: true`. Only a workspace owner or admin can apply a template. Applying it a second time creates nothing new.
2. Ask who leads the firm and who works in finance. Add them to Staffing with `memory.access`, and add nobody else.
3. Fill Staffing People with one record per person: name, email, role, practice, manager, `bill_rate`, `cost_rate` and `capacity_hours_week`. Ask for rates and never guess them.
4. For each project, call `projects.create`, then `memory.create {name, project, like: "project-model"}`, then capture the project card in the `project` table. Add the project's engineers as Memory editors and grant their agents.
5. When the owner adds a field to Project model, call `memory.sync` and report the drift. Run `memory.sync {apply: true}` only when the owner agrees.

## Collect from a transcript or notes

1. Store the source first with `memory.file_upload`, so every value can cite it.
2. List every speaker and every person named before writing anything. Resolve each one against Staffing People, the project's People table, and the person's connected directory (Slack, mail) to get the right spelling and email. Never invent an email. If you cannot resolve a person, capture them with `confidence: "low"` so they wait in Review.
3. Make one `memory.capture` call per source. Run it with `dry_run: true` first, then for real. Use an `idempotency_key` built from the source (for example `transcript:<file ref>`). Put a quote on every value. In the same batch, reference people by their batch key.
4. Record the project card (`stage`, `health`, `pm`, `start`, `end`, `budget_hours`, `summary`), tasks with an assignee and status, decisions as notes, and people.
5. Read back what came back as `created`, `merged`, `held` and `skipped`, and tell the person. Held items are not lost: they wait in `memory.review` for a person to decide. Never retry to get around a hold.

## Weekly hours

Record one `time_entries` row per person per week. Name it `<week Monday> · <email>`, for example `2026-12-14 · ana@firm.example`, so a repeat updates the row instead of adding a second one. Fill `person` (a batch key or ref of a People record that has an email), `week` (the Monday), `hours` and `billable`. A person without an email is counted in `coverage.unmatched_people` and earns no revenue in reports until you fix the email.

## Report

Use `memory.report` and quote its numbers exactly. Read [the recipes](skill://portfolio/references/report-recipes.md) for revenue, margin, utilisation, growth and pipeline counts. If `restricted` names a key, tell the person they cannot see that number. Do not estimate it, and do not work it out from other answers. To keep a question for later, save it with `memory.portfolio_views`. A view stores the question, not the answer, so a shared view shows each reader only what they can open. Only an owner or admin can share a view.

## Limits

A report allows two groupings, six measures, six derived values, eight conditions, twelve columns and 100 selected Memories or projects. It returns at most 500 groups or rows. Over MCP the answer fits 4,000 tokens; groups drop from the end and totals stay exact. A view spec is at most 8 KB.
