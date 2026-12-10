<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Errors and v1 limitations

## Diagnose by layer

| Status / symptom | Likely cause | Resolution |
| --- | --- | --- |
| 401 / Bearer token required | Missing, expired, wrong token type/realm/issuer | Obtain an access token for the correct environment/client |
| 403 Tenant admin required | Missing realm role `admin`, possibly only `tenant_admin` | Use the authorized package administrator in the same tenant |
| 403 Use an application API for this client | Web JWT calls raw `/api/data` or `/api/workflow` | Use `/api/apps`, a domain API or a scoped backend credential |
| 404 Case not found | Wrong ID, different tenant or missing read access | Check tenant claim and policy; 404 deliberately hides inaccessible records |
| 409 Package disabled | Retrieving active form/creating while disabled | Admin reinstalls to enable; old cases remain |
| 409 Package version is immutable | Content changed without changing version | Increment version and rebuild |
| 409 Idempotency key already used | Reusing key with different payload | Keep identical body/key for retry; new key for a new request |
| 409 Action invalid / Select one active task | State changed or several tasks share an action | Reload detail, inspect allowed actions and select `task_id` |
| 403 Starter cannot perform this action | Self-approval blocked | Use a different authorized processor |
| 422 extra_forbidden / unsupported attributes | Unknown property or mixed formats | Follow the [property reference](package-reference.md) |
| 422 Each model must have exactly one form | Missing/orphan form key | Match forms to manifest.models exactly |
| 422 Workflow definitions must match model references | Missing/orphan workflow | Match the referenced workflow key set |
| 422 Invalid type for days | String/boolean sent for integer | Send numeric JSON `2`, not `"2"` |
| 422 Invalid length / Missing field | Blank required string or missing key | Submit the complete pinned form; PATCH is replacement |
| 422 Unsupported BPMN element | Extensions, service task or BPMNDI | Use the [allowlist](bpmn-reference.md) |
| 422 decision condition | Outcome used in condition or unsupported expression | Reference a declared action, e.g. `${decision == 'approve'}` |
| 503 Flowable unavailable | Missing engine configuration, startup or timeout | Check service; retain case ID/key and reconcile/retry |
| Connection 409 resource conflict | Resource bound to another application | Use the correct resource namespace |
| Connection 410 disabled | Registry entry found but disabled | Enable it; legacy fallback must not bypass disable |
| Validation succeeds but backend route returns 503 | Container/DNS/port unavailable | Check `{id}-backend:{backend_port}` from the Gateway network |

Errors usually use `{"detail":...}`. Pydantic validation returns an array containing `loc`, `msg`, `type`; semantic errors may use a string; BPMN start failures may use an object with `case_id` and `message`. Clients should not assume every error detail is a string.

## Deliberately invalid examples

```json
{"type":"integer","label":"Days","minimum":1}
```

`minimum` is not supported in FieldSpec. Removing it does not create a positive-number validation rule; implement that business validation elsewhere or use string choices for a finite allowed set.

```json
{"payload":{"reason":"Leave","days":"2"}}
```

The tutorial requires an integer: send `2`. Omit optional keys rather than setting `null`.

```json
{"leave":{"engine":"flowable","xml_file":"leave.bpmn","tasks":{}}}
```

Not a valid API workflow: `xml_file` is a disk-loader convenience, `xml` is missing and tasks cannot be empty. Use the loader or assembled bundle rather than uploading a local path.

## Release checks

1. Check format/version/references with the offline checker and validation API.
2. Install in a test tenant; verify actual Flowable deployment for BPMN.
3. Exercise success/rejection paths and any timers/parallel branches.
4. Test missing roles, self-approval, same-tenant and cross-tenant access.
5. Test idempotency, complete payload replacement and revision pinning.
6. Disable/reinstall and confirm records/history remain.
7. For connections test scopes, resources, public GET, revoke/disable and backend secret checks.

Core does not infer every business constraint from a field's name. If the declaration grammar cannot represent the requirements, use a [connected backend](connections.md).
