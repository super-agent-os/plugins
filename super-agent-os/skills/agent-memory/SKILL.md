---
name: agent-memory
description: Remember and recall people, companies, projects, decisions, tasks and files in Super Agent OS Memory, shared across the person's agents. Use when they ask for Super Agent OS Memory by name, or say save this to Super Agent OS, what does Super Agent OS know about someone, what did we decide there, or paste meeting notes or a call summary to keep there. Plain requests to remember something stay in the agent's own memory.
metadata:
  area: memory
---

# Memory

This is the shared, durable memory of their work, not this chat and not your own notes. Use it when they ask you to remember something about their work.

Reads use `super_run_read`; changes `super_run_write`. Both take `{"operation", "args"}`.

## Start

`memory.list {}` gives the memories you can use. One memory: use its `id`. Several: pick by name, ask if unclear. None: `memory.create {"name": "Work"}` after saying you will. `memory.brief {"memory": "<id>"}` summarises what is in one.

`operation_denied`, or no `memory.` operations: this connection does not include Memory. Say they can reconnect with Memory ticked, and stop. Do not pretend to remember, and do not save it to a file or your own notes instead unless they say yes.

For a scheduled morning or evening briefing, send `memory.brief {"memory":"<id>","period":"morning"}`
or set period to `evening`. Summarise Tasks by assignee, due dates, work in review, blockers and changes
with the person and agent that made them. For an explicit start time, send period `since` and an ISO timestamp in `since`.

## Recall before you answer

```json
memory.recall {"memory": "<id>", "query": "Corvid pilot"}
memory.get {"memory": "<id>", "ref": "<ref>"}
```

Answer only from what comes back, and say when it holds nothing.

## Files
Send a UTF-8 transcript of up to 256 KiB with `memory.file_upload {"memory":"<id>","name":"call.txt","text":"<original text>"}`.
To read it back verbatim, call `memory.files {"memory":"<id>","file":"<ref>","text":true}`.
Pass its next_offset as offset in the next request. A null next_offset ends the transcript.

Use memory.file_upload for a PDF, Word, PowerPoint, Excel or text file the person wants saved in Memory.
A file for Memory never goes through super_upload, files.upload or super_publish because memory.recall does not read those files.

memory.file_upload {"memory":"<id>","name":"Q3 review.pptx","bytes":48213}

Choose the Memory project, measure the original's exact byte count, then reserve and PUT the bytes to the
returned put_url.
Use curl to upload, or set a User-Agent header that identifies your Python client because the default urllib header is refused.
Check memory.files for indexed status; memory.recall searches the text and cites the
page, slide or sheet. If you cannot transfer the bytes, send the person the memory's Files link to drop it there.

## Capture

Send everything from one source in one call:

```json
memory.capture {"memory": "<id>",
 "source": {"kind": "meeting", "title": "Atlas pilot review", "occurred_at": "2026-12-03"},
 "records": [
  {"key": "maya", "type": "person", "values": {"name": "Maya Okafor", "title": "VP Product"}},
  {"key": "corvid", "type": "organization", "values": {"name": "Corvid Health", "domain": "corvid.example"}},
  {"key": "pricing", "type": "task", "values": {"name": "Send Maya the pricing sheet", "assignee": "maya", "due": "2026-12-10"}}],
 "relationships": [{"from": "maya", "to": "corvid", "type": "works_at"}],
 "notes": [
  {"type": "decision", "title": "Pilot extends to March", "about": ["corvid", "maya"], "quote": "we'll run it through March"}]}
```

- `source.kind`: `meeting call email chat document note file other`.
- Use record types `person`, `organization` and `task`. New Tasks default to `backlog`. Use notes for decisions, lessons and facts.
- `key` links items inside this one call. For a record from an earlier answer use its ref.
- Add an email or domain when you have it: that is how duplicates are matched.
- Leave a field out rather than guess. Mark doubtful items `"confidence": "low"`.
- Never store passwords, keys or other secrets.
- Large capture: add `"dry_run": true` first.

Read `merged`, `held` and `skipped` in the answer and say what happened. Held items wait for a person: `memory.review {"memory": "<id>"}`, and `memory.decide` only after they decide.

## Forget

`memory.forget` and `memory.delete` run on `super_run_destructive`, only when asked, after confirming exactly what goes. Use `super_search` for their arguments.

If your tools are named per operation (`memory_recall`, `memory_capture`), call that tool with the same arguments. With no Super Agent OS tools, the person needs to connect `https://mcp.superagentos.sh/mcp`.
