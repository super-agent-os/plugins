# A custom page that stores answers

Publish with `super_publish {slug, html, visibility: "private", policy}`. Without `policy`, nothing is stored.

## Policy

All top-level keys are required.

```json
{"policyVersion": 1, "writes": "upsert", "perUser": "single", "read": "own", "retentionDays": 365,
 "recordCap": {"perVisitor": 1, "perArtifact": 500},
 "fields": [
  {"name": "attending", "type": "choice", "required": false, "pii": "none", "choices": ["yes", "no", "maybe"]},
  {"name": "guests", "type": "integer", "required": false, "min": 0, "max": 10, "pii": "none"},
  {"name": "email", "type": "text", "required": false, "max": 200, "pii": "contact"}]}
```

- Types: `text identity number integer boolean date datetime choice url image video file`. There is no `long_text`, `rating`, `multi_choice` or `email` type here.
- `pii`: `none contact sensitive secret`. `sensitive` needs a finite `retentionDays`.
- `perUser: "single"` needs `recordCap.perVisitor: 1`. For a log of many entries per person use `perUser: "many"`, `writes: "append-only"`, `perVisitor: null`.
- `read: "public"` allows no personal fields.
- At most 24 fields and 6,144 bytes.

## Code the page needs

Nothing is injected. Use these relative URLs and the `api` value from the token; hardcode no origin.

```js
async function save(answer) {
  const {token, artifact, api} = await fetch('__sa/data-token').then(r => r.json())
  const url = api + '/api/data/artifacts/' + artifact + '/responses'
  const res = await fetch(url, {method: 'POST',
    headers: {'content-type': 'application/json', authorization: 'Bearer ' + token},
    body: JSON.stringify(answer)})
  const body = await res.json()
  if (!res.ok) throw new Error(body.error?.message ?? 'Could not save')
  return body
}
```

Prefill: `GET url + '?scope=own&limit=1'`, then `responses[0].payload`. Remove own answer: `DELETE url + '/mine'`.

Show the visitor "Saved" only after a successful response, and show the error text otherwise.

## Page rules

The page runs in a sandbox: no cookies, IndexedDB or service workers; relative paths only (`app.js`, never `/app.js`); `localStorage` is a temporary stand-in. Include a `width=device-width` viewport.
