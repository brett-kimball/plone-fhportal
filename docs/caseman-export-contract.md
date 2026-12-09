# Caseman export contract (draft, version 1)

Status: **proposal**. Not yet implemented in caseman or in the sync worker.

Caseman publishes one JSON document per publication. The sync worker turns it
into content on a Plone site through `plone.restapi`. The Plone side is the
`fhportal.obituaries` package (types `Obituary` and `Video`).

## Document

```json
{
  "contract_version": 1,
  "publication": {
    "id": 101,
    "updated_at": "2026-06-02T14:05:00Z",
    "status": "published",
    "site": "karrersimpson",
    "headline": "Jane Q. Doe",
    "summary": "Jane Q. Doe of Marysville, 1940-2026",
    "body_html": "<p>Jane loved gardening.</p>",
    "publish_from": "2026-06-02T00:00:00Z",
    "publish_until": null
  },
  "subject": {
    "first_name": "Jane", "middle_name": "Q", "last_name": "Doe",
    "suffix": null, "alias_name": null, "maiden_name": null,
    "birth_date": "1940-03-04", "death_date": "2026-06-01",
    "hide_dob": false,
    "home_city": "Marysville", "home_state": "OH"
  },
  "events": [
    { "id": 55, "updated_at": "2026-06-02T14:05:00Z", "title": "Funeral Service",
      "start": "2026-06-05T11:00:00", "end": "2026-06-05T12:00:00",
      "location": "Karrer-Simpson Funeral Home" }
  ],
  "videos": [
    { "id": 9, "updated_at": "2026-06-02T14:05:00Z", "title": "Service",
      "url": "https://vimeo.com/123456789/d8d510c17b", "kind": "embed" }
  ],
  "photos": [
    { "id": 77, "updated_at": "2026-06-02T14:05:00Z", "title": "Jane",
      "url": "https://example.invalid/jane.jpg",
      "is_primary": true, "published_at": "2026-06-02T00:00:00Z" }
  ]
}
```

## Mapping to Plone

| Export | Plone |
|---|---|
| `publication.id` | `Obituary.publication_id` (catalog index `obit_publication_id`) |
| `subject.*` | the Obituary person fields of the same name |
| `headline`, `summary`, `body_html` | title, description, body text |
| `publish_from`, `publish_until` | effective and expiry dates |
| `status` | workflow: `published` publishes, anything else retracts |
| `site` | which Plone site receives the item (one per publication) |
| `events[]` (public only) | `Event` children |
| `videos[]` | `Video` children; `kind` is `embed` or `livestream`; only https Vimeo URLs are accepted (others get a 400) |
| `photos[]` (with `published_at`) | primary becomes the lead image, others become `Image` children |

## Rules

1. `contract_version` only increases. Adding optional fields keeps the version; removing or renaming a field raises it.
2. The worker detects changes by comparing `updated_at` (publication and each child) with its own saved state. Plone stores no sync fields.
3. Idempotent: find the obituary with `@search?obit_publication_id=N`, then create or patch. Re-sending the same document changes nothing.
4. A publication whose `status` is not `published`, or a tombstone `{"id": 101, "deleted": true}`, is retracted from the site (see Removal and unpublishing).
5. Children are matched by their caseman `id`, kept in the worker's own state (Plone ids come from titles).

## Decisions

### Photos
- Send **one large image** per photo: the original, or at most about 2000 px on the long edge. Plone creates every display size itself, so caseman does not need to export thumbnails.
- Caseman serves the file at `url`, and the worker downloads it with an API token. The URL does not need to be public or expiring.
- Each photo has `updated_at`; the worker downloads again only when it changes.

### Site
- `publication.site` is set per publication in caseman (one value, the site's short name).
- Caseman offers a listing per site: all publications whose `site` matches and whose `status` is `published`. That listing is the complete, authoritative set for the site.
- If a publication's `site` changes, it appears in the new site's listing and drops out of the old one, so the old copy is removed by the rule below.

### Removal and unpublishing
An obituary that is removed, unpublished or moved to another site in caseman must disappear from the site. The worker enforces this in two ways:
1. **Per document:** `status` other than `published`, or a tombstone `{"id": 101, "deleted": true}`, retracts the obituary (it goes private and is no longer visible to the public).
2. **Reconciliation sweep (each run):** the worker compares the site's published obituaries in Plone with the caseman listing for that site. Any published obituary whose `publication_id` is not in the listing is retracted. This removes anything a missed tombstone left behind.
- **Children follow the parent.** Plone itself cascades this (package `fhportal.obituaries`): publishing an obituary publishes its videos, events and photos; retracting it retracts them; deleting it deletes them. The worker does not need to handle children separately for removal.
- Retracted items are kept, not deleted, so a mistake can be undone. The worker may delete items retracted for more than N days (N to be chosen).
- Safety: if the listing is empty or fails to load, the sweep does nothing, so an outage in caseman cannot wipe a site.

## Open decisions

- Retention: how many days before retracted obituaries are deleted for good (or never).
