<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# First package: leave approval

A user with `citizen` creates a request; a different user with `leave_approver` approves it. Core stores the payload and history. This tutorial starts with JSON workflows, without XML.

## 1. Prerequisites

Start Core using [local setup](../getting-started/local-setup.md). Defaults: Gateway `http://localhost:8000`, Keycloak realm `http://localhost:8081/realms/dxos`. Run the following **PowerShell** commands from `opencity-documents`, with `dxos-core` in the sibling directory.

Provision three accounts in the **same tenant**: installer with realm role `admin`, requester with `citizen`, approver with `leave_approver`. Configure the `tenant_id` claim in Identity first. Packages do not provision these roles/accounts. A `master` realm administrator is not a substitute for a user in realm `dxos`.

## 2. Write three files

```text
leave-json/
├── manifest.json     # Identity, model and access roles
├── forms.json        # Payload field schema
└── workflows.json    # States and actions
```

### manifest.json

```json
--8<-- "examples/leave-json/manifest.json"
```

### forms.json

```json
--8<-- "examples/leave-json/forms.json"
```

### workflows.json

```json
--8<-- "examples/leave-json/workflows.json"
```

`request` matches `manifest.models` to `forms`. `leave` matches the model's `workflow` property to `workflows.leave.key`. `different_from_starter` prevents self-approval even when the creator holds both roles.

Download [manifest](../../examples/leave-json/manifest.json), [form](../../examples/leave-json/forms.json), [workflow](../../examples/leave-json/workflows.json), or the [assembled bundle](../../examples/leave-json/bundle.json).

## 3. Obtain the installer's access token

Web/mobile uses Authorization Code + PKCE. The local sample enables Direct Access Grant for `dxos-cli` to support terminal tests. If your environment disables it, obtain an **access token** using the OIDC flow permitted by your administrator. An ID token, refresh token or password is not a Bearer access token.

```powershell
$Gateway = 'http://localhost:8000'
$Realm = 'http://localhost:8081/realms/dxos'
function Get-DemoToken {
    param([string]$Username)
    $credentials = Get-Credential -UserName $Username -Message 'Demo account in realm dxos'
    (Invoke-RestMethod -Method Post -Uri "$Realm/protocol/openid-connect/token" -Body @{
        grant_type = 'password'
        client_id = 'dxos-cli'
        username = $credentials.UserName
        password = $credentials.GetNetworkCredential().Password
    }).access_token
}
$env:DXOS_TOKEN = Get-DemoToken -Username 'YOUR_TENANT_ADMIN'
```

Never commit tokens; obtain a new token when it expires. For hosted deployments, replace both URLs with the correct HTTPS endpoints.

## 4. Validate and install

```powershell
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" validate docs/examples/leave-json
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" install docs/examples/leave-json
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" list
```

Validation returns `{"valid":true,"id":"leave-request","version":"1.0.0"}`. Installation returns HTTP **201** with `enabled:true`. Validation does not persist the installation or demonstrate engine availability. The package CLI uses Python's standard library; the offline checker below has separate dependencies.

Alternatively submit the bundle directly:

```powershell
$AdminHeaders = @{ Authorization = "Bearer $env:DXOS_TOKEN" }
$Bundle = Get-Content docs/examples/leave-json/bundle.json -Raw
Invoke-RestMethod -Method Post -Uri "$Gateway/api/apps/packages/validate" -Headers $AdminHeaders -ContentType 'application/json' -Body $Bundle
Invoke-RestMethod -Method Post -Uri "$Gateway/api/apps/packages" -Headers $AdminHeaders -ContentType 'application/json' -Body $Bundle
```

## 5. Create a case as the requester

```powershell
$RequesterToken = Get-DemoToken -Username 'YOUR_REQUESTER'
$RequesterHeaders = @{ Authorization = "Bearer $RequesterToken" }
Invoke-RestMethod -Uri "$Gateway/api/apps/packages/leave-request/models/request/form" -Headers $RequesterHeaders
$CreateHeaders = @{ Authorization = "Bearer $RequesterToken"; 'Idempotency-Key' = 'leave-demo-001' }
$Body = Get-Content docs/examples/leave-json/create-case.json -Raw
$Case = Invoke-RestMethod -Method Post -Uri "$Gateway/api/apps/packages/leave-request/models/request/cases" -Headers $CreateHeaders -ContentType 'application/json' -Body $Body
$CaseId = $Case.id
$Case
```

Request body:

```json
--8<-- "examples/leave-json/create-case.json"
```

HTTP **201** returns `id`, `package`, `version`, `model`, `owner`, `payload`, `state:"submitted"`, `created_at`. Keep the returned case ID; do not assign one in the payload. Repeating the same key/payload returns the same case. Different payload with the same key returns **409**.

## 6. Approve and inspect history

```powershell
$ApproverToken = Get-DemoToken -Username 'YOUR_APPROVER'
$ApproverHeaders = @{ Authorization = "Bearer $ApproverToken" }
$Detail = Invoke-RestMethod -Uri "$Gateway/api/apps/cases/$CaseId" -Headers $ApproverHeaders
$Detail.workflow.tasks
Invoke-RestMethod -Method Post -Uri "$Gateway/api/apps/cases/$CaseId/actions/approve" -Headers $ApproverHeaders
(Invoke-RestMethod -Uri "$Gateway/api/apps/cases/$CaseId" -Headers $RequesterHeaders).history
```

The approver sees `allowed_actions:["approve","reject"]`. After approval the state is `approved`. A requester attempting approval receives **403**; another tenant reading the case receives **404**. Use a fresh key for a new request.

## 7. Disable, re-enable and change a package

```powershell
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" disable leave-request
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" install docs/examples/leave-json
```

Disable blocks new cases and preserves old ones. Reinstalling the same content/version enables the package. Increment the version when changing forms, policies or workflows. Existing cases remain pinned to their original revision; no automatic migration occurs. See [lifecycle](runtime-api.md).

## 8. Check examples without live services

Use a Core checkout at the commit pinned on the [handbook index](index.md):

```powershell
python -m pip install -r requirements-contract.txt
python scripts/check_examples.py --core-source ../dxos-core
```

The checker uses Core's actual validators and a temporary database, without server access or `.env` reads. Steps 3–7 still need to be tested on your stack. Continue with the [field reference](package-reference.md) or [BPMN](bpmn-reference.md).
