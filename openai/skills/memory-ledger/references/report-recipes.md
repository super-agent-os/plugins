# Report recipes

All recipes read `time_entries` with `person: "person"` and `roster: "staffing"` unless noted.

Revenue last month, with growth on the month before:

```json
{"table": "time_entries", "person": "person", "roster": "staffing",
 "period": {"field": "week", "range": "last_month"}, "compare": true,
 "measures": [{"key": "revenue", "fn": "sum", "field": "hours", "times": "bill_rate",
   "where": [{"field": "billable", "op": "eq", "value": true}]}],
 "derive": [{"key": "growth", "op": "growth", "a": "revenue"}]}
```

`totals.growth` of 0.05 means 5%.

Margin by project: add `{"key": "cost", "fn": "sum", "field": "hours", "times": "cost_rate"}`, derive `{"key": "margin", "op": "sub", "a": "revenue", "b": "cost"}` and `{"key": "margin_pct", "op": "ratio", "a": "margin", "b": "revenue"}`, and group `[{"by": "memory"}]`.

Utilisation by person: group `[{"by": "person"}]`, measure billable hours (`sum` of `hours` where `billable`) and `{"key": "capacity", "fn": "capacity", "field": "capacity_hours_week"}`, derive `ratio` of billable hours to capacity. People with capacity and no hours appear too: that is the bench.

Margin by practice: group `[{"by": "roster", "field": "practice"}]`.

Trend: group `[{"by": "time", "field": "week", "bucket": "month"}]` with `period` `ytd`.

My own hours: add `"mine": true`.

Project list: `{"table": "project", "columns": ["client", "stage", "health", "pm", "start", "end", "budget_hours"]}`.

Pipeline counts: `{"table": "initiatives", "memories": ["project-pipeline"], "group": [{"by": "field", "field": "stage"}], "measures": [{"key": "n", "fn": "count"}]}`.
