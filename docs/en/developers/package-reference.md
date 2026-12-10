<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# dxos.bizapp.v1 reference

This is the contract enforced by [`workflow/app/business.py`](https://github.com/HouHackathon-CHP/dxos-core/blob/6320b96c3c6173ce0817eaa5da9f717f51df894c/workflow/app/business.py). See the [working tutorial](quickstart.md), [machine schema](../../schemas/bizapp.schema.json) and [limitations](troubleshooting.md).

## Primitive types

| Name | Constraint |
| --- | --- |
| `Identifier` | String matching `^[a-z][a-z0-9_-]{0,63}$`: 1–64 characters, lowercase letter first |
| `Role` | String matching `^[A-Za-z0-9_-]{1,64}$`; must match the role in the token |
| `Version` | String matching `^[0-9]+\.[0-9]+\.[0-9]+$`, at most 64 characters; no `v` prefix or prerelease suffix |
| Map | JSON object keyed by identifiers, not an array |

Package versions currently allow leading zeroes; prefer conventional `1.0.0`. Connection versions have stricter rules. See [runtime](runtime-api.md) for upgrade behavior.

## 1. API bundle

```json
{
  "manifest": { "...": "contents of manifest.json" },
  "forms": { "...": "contents of forms.json" },
  "workflows": { "...": "workflows with embedded XML" }
}
```

This illustrates the envelope, **not an installable package**. Download a [real bundle](../../examples/leave-json/bundle.json).

| Property | Type | Required | Meaning |
| --- | --- | --- | --- |
| `manifest` | Manifest | Yes | Package identity and models |
| `forms` | Map `Identifier → Form` | Yes | Exactly one form for every model |
| `workflows` | Map `Identifier → Workflow` | Yes | Exactly the workflows referenced by models |

No `package`, `files`, `tenant_id` wrapper or extra properties are accepted. Each workflow chooses JSON or Flowable grammar; do not mix their properties.

## 2. manifest.json

| Property | Type / constraint | Required / default |
| --- | --- | --- |
| `format` | Literal `"dxos.bizapp.v1"` | Required |
| `id` | `Identifier` | Required; package identity within a tenant |
| `version` | `Version` | Required |
| `name` | String, length 1–200 | Required; display name |
| `models` | Map `Identifier → ModelSpec`, 1–50 entries | Required |

### ModelSpec: `manifest.models.<model>`

| Property | Type / constraint | Required / default | Purpose |
| --- | --- | --- | --- |
| `name` | String, length 1–200 | Required | Model label |
| `workflow` | `Identifier` | Required | Key in `workflows` |
| `create_roles` | Array of `Role`, at least 1 | Required | May create cases |
| `read_roles` | Array of `Role` | Optional; `[]` | May read other users' cases in the tenant |
| `edit_roles` | Array of `Role` | Optional; `[]` | May replace payload when already able to read the case |

Roles within a list are **OR** conditions. Owners can read their own cases. `admin` in the same tenant can read/create/edit. A create role does not grant access to every case; an edit role does not independently grant read access. Workflow policy checks still apply to actions, including actions by `admin`.

## 3. forms.json

Form keys must **exactly equal** `manifest.models` keys, with no missing or orphan forms. Models can share a workflow but still require individual forms.

| Location | Type | Rule |
| --- | --- | --- |
| `forms.<model>` | Form | Contains only `fields` |
| `fields` | Map `Identifier → FieldSpec` | Required, 1–100 entries |

### FieldSpec: `forms.<model>.fields.<field>`

| Property | Type / constraint | Required / default | Meaning |
| --- | --- | --- | --- |
| `type` | `string`, `integer`, `number`, `boolean` | Required | JSON value type |
| `label` | String, length 1–200 | Required | Display label |
| `required` | Boolean | Optional; `true` | Key must be present |
| `choices` | String array or `null` | Optional; `null` | An array must be nonempty and is only allowed for string fields |
| `max_length` | Integer 1–20000 | Optional; `2000` | Maximum string length, not a numeric upper bound |

```json
{
  "request": {
    "fields": {
      "subject": {"type":"string","label":"Subject","max_length":200},
      "priority": {"type":"string","label":"Priority","choices":["normal","urgent"]},
      "quantity": {"type":"integer","label":"Quantity"},
      "estimated_cost": {"type":"number","label":"Estimated cost"},
      "confirmed": {"type":"boolean","label":"Confirmed"},
      "note": {"type":"string","label":"Note","required":false}
    }
  }
}
```

### Case values

| Declaration | Accepted | Rejected |
| --- | --- | --- |
| `integer` | `2`, `0`, `-1` | `"2"`, `2.5`, `true`, `null` |
| `number` | Finite `2`, `2.5`, `-1.2` | `"2.5"`, `true`, NaN/Infinity |
| `boolean` | `true`, `false` | `1`, `"true"`, `null` |
| Required string | Nonblank string within limit | Empty, whitespace-only or too long |
| Optional string | Omitted key, empty string, string within limit | `null`, wrong type, too long |
| `choices` | A string present in the list | Any other value; case-sensitive |

No coercion, automatic trimming or unknown payload keys. Optional means omittable, not nullable. Required booleans may be `false`. Negative/zero numbers are not rejected by a numeric range rule. V1 does not offer `minimum`, `maximum`, `pattern`, dates, arrays, objects, relations or upload fields. Adding those properties will not enable validation.

## 4. workflows.json: JSON engine

Workflow keys must exactly equal the set of referenced `manifest.models.*.workflow` values.

| Property | Type / constraint | Required |
| --- | --- | --- |
| `key` | Nonempty string equal to the map key | Yes |
| `name` | String | Yes |
| `initial_state` | `Identifier` present in `states` | Yes |
| `states` | Array of unique `Identifier`, at least 1 | Yes |
| `transitions` | Array of Transition; may be empty | Yes |

Do not set `engine:"json"`: JSON is the grammar without an `engine` property. Only the Flowable branch accepts `engine:"flowable"`.

### Transition

| Property | Type / rule | Required / default |
| --- | --- | --- |
| `action` | `Identifier` | Required |
| `from_state` | `Identifier` in `states` | Required |
| `to_state` | `Identifier` in `states` | Required |
| `roles` | Array of `Role`, at least 1 | Required |
| `different_from_starter` | Boolean | Optional; `false` |

Each `(from_state, action)` pair must be unique. The same action may occur in different states. States without outgoing transitions are completed. The validator does not prove reachability or absence of cycles; test the business graph yourself.

```json
{
  "leave": {
    "key":"leave", "name":"Leave approval", "initial_state":"submitted",
    "states":["submitted","approved","rejected"],
    "transitions":[
      {"action":"approve","from_state":"submitted","to_state":"approved","roles":["leave_approver"],"different_from_starter":true},
      {"action":"reject","from_state":"submitted","to_state":"rejected","roles":["leave_approver"],"different_from_starter":true}
    ]
  }
}
```

## 5. Flowable and persistence

For BPMN use `engine`, `xml`, `tasks` from the [BPMN reference](bpmn-reference.md). Files on disk may use `xml_file`, resolved by the loader before API submission. A package can contain multiple workflows with different engines.

Models declare payload schemas and policies, not ORM migrations. Core stores cases in `biz_cases`, revisions in `biz_revisions`, installations in `biz_installations` and events in `biz_events`; it does not create a SQL table named `request`. Use a [connected backend](connections.md) when constraints, calculations or transactions exceed the v1 grammar.
