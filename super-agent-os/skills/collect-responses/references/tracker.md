# A tracker the person keeps

Rows the owner and their agent write live in a collection. A page shows them.

1. Preview the table and then apply the same definition with `preview: false`. Use a key such as `job_applications`. `tables.define` adds fields. Use `tables.alter` to change or remove fields.

```json
super_run_write {"operation": "tables.define", "args": {"preview": true, "tables": [{"key": "applications", "name": "Job applications",
  "fields": [{"name": "company", "type": "text", "pii": "none"}, {"name": "role", "type": "text", "pii": "none"},
             {"name": "status", "type": "text", "pii": "none"}, {"name": "applied", "type": "date", "pii": "none"}]}]}}
```

If it is refused, follow the response’s validation message.

2. Add rows (50 per call):

```json
super_run_write {"operation": "records.write", "args": {"table": "applications",
  "records": [{"values": {"company": "Corvid", "role": "Designer", "status": "applied", "applied": "2026-12-07"}}]}}
```

3. Publish the page that shows them:

```json
super_publish {"template": {"slug": "markdown-viewer"}, "slug": "job-applications", "visibility": "private",
  "policy": {"collections": [{"key": "applications", "owner": "rw", "visitors": "published"}]},
  "values": {"document": {"title": "Job applications",
    "markdown": "::data-table[Applications]{collection=\"applications\" fields=\"company,role,status,applied\" editable=\"true\"}"}}}
```

`policy.collections` is the only policy key a markdown page takes. It shares the whole collection with visitors who can open the page, so keep it private if the rows are personal.

For an update, read the record and send its `id` and `baseVersion` with the new values in `records.write`. The page shows the change without a republish.

## Show an existing table on an owner’s page

Read the source table with `tables.list` and `records.list`. Reuse the
`data-table` directive with the fields the owner asked to display. Publish
privately with `policy.collections: [{key: "applications", owner: "r", visitors: "none"}]`
and remove `editable="true"` from the directive.

Open as the owner, change a fixture record through Data and reload the page to
verify the result. Check that a non-owner who can open the page cannot read the
collection. The directive’s field list controls what appears on the page.
`visitors: "published"` grants access to the whole collection’s published rows,
subject to masking. Use it when every returned field is approved for that audience.
