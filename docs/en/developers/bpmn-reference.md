<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Supported BPMN reference

Core executes a **restricted BPMN subset** through Flowable. Modeler exports may include unsupported extensions, diagram elements or service tasks. This describes [`workflow/app/bpmn.py`](https://github.com/HouHackathon-CHP/dxos-core/blob/6320b96c3c6173ce0817eaa5da9f717f51df894c/workflow/app/bpmn.py), not all of BPMN 2.0.

## Required files

```text
leave-bpmn/
├── manifest.json
├── forms.json
├── workflows.json
└── leave.bpmn
```

The CLI requires the three fixed JSON filenames. BPMN filenames are yours to choose; several workflows may reference several files. The disk workflow declaration is:

```json
--8<-- "examples/leave-bpmn/workflows.json"
```

The loader resolves `xml_file` to a UTF-8 `.bpmn` resource **inside the package directory**, removes `xml_file` and embeds its contents in `xml`. The API cannot read your computer's disk and does not accept `xml_file`. Download the [embedded bundle](../../examples/leave-bpmn/bundle.json).

## API workflow object

| Property | Type / constraint | Required |
| --- | --- | --- |
| `engine` | String exactly `flowable` | Yes |
| `xml` | String, length 1–200000 | Yes; CRLF/CR normalized to LF |
| `tasks` | Map `task ID → TaskPolicy`, 1–100 entries | Yes |

Do not add JSON workflow properties such as `key`, `states`, `transitions`. See the [schema](../../schemas/bpmn.schema.json).

### TaskPolicy

| Property | Type / rule | Required / default |
| --- | --- | --- |
| `state` | Identifier `^[a-z][a-z0-9_-]{0,63}$` | Required; state while this task is active |
| `roles` | Array of role strings matching `^[A-Za-z0-9_-]{1,64}$`, at least 1 | Required |
| `actions` | Map `action → outcome`, at least 1; both are Identifiers | Required |
| `different_from_starter` | Boolean | Optional; `false` |

Task policy keys must exactly match IDs of all direct `<userTask>` children of the process. Reading the case and the task assignee are also checked at runtime.

With `"actions":{"approve":"approved"}`, call `/actions/approve`. Core sets `decision="approve"`, `dxos_state="approved"`. XML conditions use the **action**, not its outcome.

## Complete XML example

```xml
--8<-- "examples/leave-bpmn/leave.bpmn"
```

Download [XML](../../examples/leave-bpmn/leave.bpmn), [manifest](../../examples/leave-bpmn/manifest.json) and [form](../../examples/leave-bpmn/forms.json). Follow the [tutorial CLI](quickstart.md) with `docs/examples/leave-bpmn` and package ID `leave-request-bpmn`.

## XML grammar

Required namespace: `http://www.omg.org/spec/BPMN/20100524/MODEL`. Root must be `definitions` with exactly one direct process, one direct start event and at least one direct end event.

| Group | Allowed elements |
| --- | --- |
| Envelope | `definitions`, `process`, `documentation` |
| Flow | `startEvent`, `endEvent`, `userTask`, `sequenceFlow`, `incoming`, `outgoing` |
| Gateways | `exclusiveGateway`, `parallelGateway` |
| Waiting / time | `boundaryEvent`, `intermediateCatchEvent`, `timerEventDefinition`, `timeDuration`, `timeDate` |
| Conditions | `conditionExpression` |

Allowed attributes: `id`, `name`, `targetNamespace`, `isExecutable`, `sourceRef`, `targetRef`, `default`, `attachedToRef`, `cancelActivity`, `gatewayDirection`, `type`. Namespaced attributes are rejected except `xsi:type`. `${...}` and `#{...}` in attribute values are rejected.

Present IDs must be globally unique Identifiers. Sequence flow references must identify declared nodes; boundary events must attach to a user task. Use `isExecutable="true"` for an executable process.

### Conditions

Only this expression shape is accepted:

```xml
<conditionExpression>${decision == 'approve'}</conditionExpression>
```

The quoted name must be a declared task action. No comparisons such as `>=`, `&&`, `${payload.amount > 100}`, JavaScript or arbitrary expressions. Case payloads are not automatically exposed as BPMN variables. An exclusive gateway can use `default="sequence_flow_id"`; keep the policy and XML aligned.

### Timers

```xml
<boundaryEvent id="late" attachedToRef="approval" cancelActivity="true">
  <timerEventDefinition><timeDuration>PT48H</timeDuration></timerEventDefinition>
</boundaryEvent>
```

`timeDuration` accepts constant ISO-8601 durations with positive integer days/hours/minutes/seconds: `P1D`, `PT48H`, `PT30M`, `P1DT2H`. It rejects `PT0S`, empty `P`/`PT`, fractions, months and years. `timeDate` has an expression exception for `${dxos_due}`, but the generic package API currently has no field for callers to set that variable. Use a constant duration or an absolute date accepted by Flowable and test deployment on the actual engine.

### Parallel tasks and state

With one active task the case state is its policy state; with several it is `parallel`; with none before process completion it is `waiting`. On completion the snapshot uses `dxos_state`, falling back to `completed` when that variable is absent. It does not derive the final state from an end event's ID. Clients should inspect `bpmn.tasks` and `bpmn.completed`.

When several active tasks accept the action, pass `/actions/{action}?task_id={runtime-task-id}`. The ID is returned by the runtime, not the XML key such as `approval`.

## Unsupported features and verification limits

- DTDs, entities, foreign namespaces, `extensionElements`, `flowable:*`, listeners, scripts/services, subprocesses, call activities and BPMNDI are rejected.
- Validation checks the allowlist and selected references. It does not prove freedom from deadlocks, termination or complete engine-level semantic validity.
- `/packages/validate` does not deploy. `/packages` requires an available Flowable engine, which may reject XML that passed the allowlist.
- External service calls and arbitrary calculations belong in a [connected backend](connections.md), not scripts embedded in the XML.
