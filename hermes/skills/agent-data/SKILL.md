---
name: agent-data
description: Build and maintain tables, records, files and links in Super Agent OS Data. Use for a client tracker, inventory, content management, attachments, row history, table changes or a report assembled from Data and Memory.
metadata:
  area: data
---

# Work with Data

For a new tracker, ask what records the person wants to keep and what each should point to. Use the workspace named by the person. Check `super_whoami` when the connection or workspace is uncertain. Discover operations and their live argument schemas with `super_search`.

## Plan the tables

Read existing tables with `tables.list` through `super_run_read`. Use `tables.define` through `super_run_write` to preview related tables together. For a client tracker, a project references a client and an invoice references a project. Give the invoice a file field for its PDF. Show the proposed fields and links before creating the tables.

Use `tables.alter` for a table drop or field removal or retype. Use the destructive runner to preview and confirm. Check the affected records with the person before applying the exact change. A confirm code expires in ten minutes. A changed target or schema needs a new preview.

## Read and edit records

- Use `records.list` to filter, search, sort or summarize. Use `records.get` to read one row and its current version. Expand a reference only when needed.
- Use `records.write` through `super_run_write` to create or update at most 50 records. Read the current base version before editing. Preview bulk changes. On conflict, reread and show the changed values before retrying.
- Use `records.delete` through `super_run_destructive` to send rows to 30-day Trash. Above 50 records, preview and confirm. If other rows refer to the target, leave them attached unless the person wants them detached and you have permission to edit every source row.
- Use `records.history` to read a row's changes and `records.restore` to restore a row or older version. Review schema differences before restoring. Secret values stay out of history and exports. Ask the workspace owner to enter a new value for each required secret in Data. When the caller already holds new values, send them in `replacementSecrets` keyed by required secret field name. Optional secrets come back empty.
- Read visitor form submissions with the existing `data.rows` operation. Form access and retention follow the artifact. Use [collect-responses](skill://collect-responses/SKILL.md) for that workflow.

## Keep and link files

- If the person says to save a file to Memory or names a Memory project, use `memory.file_upload`. Measure the original's exact byte count, reserve, then PUT the bytes to `put_url`. Check `memory.files` for indexed status.
- If the person says to attach a file to a Data record, use `super_upload` with `keep: true`. Transfer the exact bytes and store the resulting file reference in the record.

A file for Memory never goes through `super_upload`, `files.upload` or `super_publish` because `memory.recall` does not read those files.

```json
memory.file_upload {"memory":"<id>","name":"Q3 review.pptx","bytes":48213}
```

For Data attachments, `files.list` finds a file and `files.get` returns its ten-minute download link. For questions about an indexed file, use its text and cite the page. Use `files.delete` through the destructive runner when asked to remove the file itself.

Verify you can edit the source row and open the target before linking a page, thread, signature, file or row. A link does not give anyone access to its target. Keep Memory files and records inside their own projects.

## Report across sources

Read a table summary for counts, groups, sums, averages, minima or maxima. For a cross-source report, read each named Data table or Memory project through its own permission checks. Cite sources and say which named sources were unavailable. Leave the source records in place. Check with the person before sharing a report; use a private artifact for a report they want to review.

For a vector field, use the person's chosen embedding model and the same model for queries. Supply at most 2,048 numbers per value. Nearest searches compare at most 5,000 rows and return up to 50 matches. Prefer a narrower filter when the scan reaches its limit.

## Hand it back

Give the table or record link and tell the person where to edit it in Data. Summarize what changed, what remains in preview and what failed. When operations are exposed as individual tools, use the matching tool and its published schema.
