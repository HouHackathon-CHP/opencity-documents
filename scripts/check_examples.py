# SPDX-FileCopyrightText: 2026 HouHackathon-CHP
# SPDX-License-Identifier: Apache-2.0
"""Check documentation against the pinned Core, without a running stack or secrets."""

import argparse
import copy
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CORE_COMMIT = "6320b96c3c6173ce0817eaa5da9f717f51df894c"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path, submodule_search_locations=[str(path.parent)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core-source", type=Path, default=ROOT.parent / "dxos-core")
    parser.add_argument("--write", action="store_true", help="Regenerate bundled examples and JSON Schemas")
    args = parser.parse_args()
    core = args.core_source.resolve()
    revision = subprocess.check_output(["git", "-C", str(core), "rev-parse", "HEAD"], text=True).strip()
    if revision != CORE_COMMIT:
        raise SystemExit(f"Expected Core {CORE_COMMIT}, got {revision}; review the reference before changing the pin")
    # No production environment is read; runtime imports use only the pinned source.
    sys.path.insert(0, str(core / "packages/dxos-runtime/src"))
    os.environ["DATABASE_URL"] = "sqlite://"
    os.environ["DEFINITIONS_DIR"] = str(core / "workflow/definitions")
    os.environ["INTERNAL_GATEWAY_SECRET"] = "docs-contract-test-only"
    workflow = load("docs_workflow_contract", core / "workflow/app/main.py")
    business = sys.modules["docs_workflow_contract.business"]
    bpmn = sys.modules["docs_workflow_contract.bpmn"]
    connections = load("docs_connection_contract", core / "data/app/connections.py")
    packages = load("docs_package_loader", core / "scripts/packages.py")
    from fastapi import HTTPException
    from fastapi.testclient import TestClient

    def valid_bundle(value):
        return business.validate_bundle(business.Bundle.model_validate(copy.deepcopy(value)), workflow.Definition)

    count = 0

    def rejects(label, call):
        nonlocal count
        try:
            call()
        except (ValueError, HTTPException):
            count += 1
            return
        raise AssertionError(f"Invalid example accepted: {label}")

    bundles = {}
    for name in ("leave-json", "leave-bpmn", "procurement"):
        directory = ROOT / "docs/examples" / name
        value = packages.load_bundle(directory)
        valid_bundle(value)
        bundles[name] = value
        target = directory / "bundle.json"
        if args.write:
            write_json(target, value)
        assert json.loads(target.read_text(encoding="utf-8")) == value, f"Rebuild {target} with --write"
        count += 1
    # Inline reference fragments must also be accepted by the relevant Core model.
    for language in ("", "en/"):
        path = ROOT / f"docs/{language}developers/package-reference.md"
        fragments = re.findall(r"```json\n(.*?)\n```", path.read_text(encoding="utf-8"), re.S)
        business.Form.model_validate(json.loads(fragments[1])["request"])
        workflow.Definition.model_validate(json.loads(fragments[2])["leave"], strict=True)
        count += 2
    for path in (ROOT / "docs/developers").glob("*.md"):
        translated = ROOT / "docs/en/developers" / path.name
        assert translated.exists(), f"Missing English page: {path.name}"
    for path in (ROOT / "docs").glob("**/developers/*.md"):
        for fragment in re.findall(r"```json\n(.*?)\n```", path.read_text(encoding="utf-8"), re.S):
            if not fragment.startswith('--8<--'):
                json.loads(fragment)
    for path in (ROOT / "docs/examples/procurement").iterdir():
        if path.name != "bundle.json":
            original = core / "examples/procureflow/package" / path.name
            assert path.read_text(encoding="utf-8") == original.read_text(encoding="utf-8"), f"ProcureFlow source drift: {path.name}"
    manifest = json.loads((ROOT / "docs/examples/connection/manifest.json").read_text(encoding="utf-8"))
    connections.ConnectionManifest.model_validate(manifest)
    count += 1

    # Structural schemas are generated from Core classes, not a second handwritten grammar.
    schemas = {
        "bizapp.schema.json": business.Bundle,
        "connection.schema.json": connections.ConnectionManifest,
        "bpmn.schema.json": bpmn.BpmnSpec,
        "json-workflow.schema.json": workflow.Definition,
    }
    for name, model in schemas.items():
        expected = {"$schema": "https://json-schema.org/draft/2020-12/schema", **model.model_json_schema()}
        target = ROOT / "docs/schemas" / name
        if args.write:
            write_json(target, expected)
        assert json.loads(target.read_text(encoding="utf-8")) == expected, f"Schema drift: {name}"
        count += 1

    good = bundles["leave-json"]
    bad = copy.deepcopy(good)
    bad["manifest"]["tenant_id"] = "do-not-trust-this"
    rejects("unknown manifest field", lambda: valid_bundle(bad))
    bad = copy.deepcopy(good)
    bad["forms"]["orphan"] = bad["forms"]["request"]
    rejects("orphan form", lambda: valid_bundle(bad))
    bad = copy.deepcopy(good)
    bad["workflows"]["leave"]["transitions"][0]["to_state"] = "missing"
    rejects("unknown target state", lambda: valid_bundle(bad))
    form = business.Form.model_validate(good["forms"]["request"])
    for label, payload in [
        ("missing required field", {"reason": "Holiday"}),
        ("bool is not integer", {"reason": "Holiday", "days": True}),
        ("string is not integer", {"reason": "Holiday", "days": "2"}),
        ("blank required string", {"reason": " ", "days": 2}),
        ("unknown payload key", {"reason": "Holiday", "days": 2, "other": 1}),
    ]:
        rejects(label, lambda payload=payload: business.validate_payload(payload, form))
    optional = business.Form.model_validate({"fields": {"note": {"type": "string", "label": "Note", "required": False}}})
    business.validate_payload({}, optional)
    rejects("optional does not mean nullable", lambda: business.validate_payload({"note": None}, optional))
    rejects("numeric choices", lambda: business.FieldSpec.model_validate({"type": "integer", "label": "Days", "choices": ["1"]}))
    rejects("empty choices", lambda: business.FieldSpec.model_validate({"type": "string", "label": "Choice", "choices": []}))
    rejects("unsupported numeric constraint", lambda: business.FieldSpec.model_validate({"type": "integer", "label": "Days", "minimum": 1}))
    spec = copy.deepcopy(bundles["leave-bpmn"]["workflows"]["leave"])
    spec["xml"] = spec["xml"].replace("decision == 'approve'", "decision == 'approved'")
    rejects("BPMN condition uses action, not outcome", lambda: bpmn.parse_spec(spec))
    spec = copy.deepcopy(bundles["leave-bpmn"]["workflows"]["leave"])
    spec["xml"] = spec["xml"].replace("<userTask", "<serviceTask").replace("</userTask>", "</serviceTask>")
    rejects("service tasks disabled", lambda: bpmn.parse_spec(spec))
    for label, changes in [
        ("reserved id", {"id": "data"}),
        ("data scopes need resource binding", {"record_kinds": []}),
        ("arbitrary upstream URL", {"backend_url": "https://example.invalid"}),
        ("leading slash public path", {"public_get": ["/catalog"]}),
        ("admin delegation", {"delegation_roles": ["admin"], "scopes": ["identity.delegate"]}),
    ]:
        rejects(label, lambda changes=changes: connections.ConnectionManifest.model_validate({**manifest, **changes}))
    # Exercise the documented JSON case flow against the actual service and an ephemeral DB.
    # Internal test headers replace the gateway only in this in-process contract test.
    with tempfile.TemporaryDirectory() as temporary:
        from sqlalchemy import create_engine
        workflow.engine = create_engine("sqlite:///" + (Path(temporary) / "docs.db").as_posix(), connect_args={"check_same_thread": False})
        from fastapi import FastAPI
        from docs_workflow_contract.access import Identity
        from dxos_runtime import audit
        identity = Identity("admin", "docs-test", {"admin"})

        def caller():
            return identity

        app = FastAPI()
        business.register_business_api(app, workflow.engine, caller, workflow.Definition, workflow.permitted_transition)
        app.state.prepare_business_tables()
        audit.Base.metadata.create_all(workflow.engine)
        with TestClient(app) as client:
            assert client.post("/apps/packages/validate", json=good).json()["valid"]
            assert client.post("/apps/packages", json=good).status_code == 201
            identity = Identity("requester", "docs-test", {"citizen"})
            path = "/apps/packages/leave-request/models/request/cases"
            body = json.loads((ROOT / "docs/examples/leave-json/create-case.json").read_text())
            response = client.post(path, json=body, headers={"Idempotency-Key": "docs-leave-001"})
            assert response.status_code == 201, response.text
            case = response.json()["id"]
            assert client.post(path, json=body, headers={"Idempotency-Key": "docs-leave-001"}).json()["id"] == case
            assert client.post(f"/apps/cases/{case}/actions/approve").status_code == 403
            identity = Identity("approver", "docs-test", {"leave_approver"})
            assert client.get(f"/apps/cases/{case}").json()["workflow"]["tasks"][0]["allowed_actions"] == ["approve", "reject"]
            assert client.post(f"/apps/cases/{case}/actions/approve").json()["state"] == "approved"
            identity = Identity("outsider", "other-tenant", {"admin"})
            assert client.get(f"/apps/cases/{case}").status_code == 404
            count += 8
        workflow.engine.dispose()
    print(f"PASS: {count} contract checks; Core {CORE_COMMIT[:12]}; no live services required")


if __name__ == "__main__":
    main()
