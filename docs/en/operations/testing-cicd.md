<!--
  Copyright 2026 HouHackathon-CHP

  Licensed under the Apache License, Version 2.0 (the "License");
  you may not use this file except in compliance with the License.
  You may obtain a copy of the License at

      http://www.apache.org/licenses/LICENSE-2.0

  Unless required by applicable law or agreed to in writing, software
  distributed under the License is distributed on an "AS IS" BASIS,
  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
  See the License for the specific language governing permissions and
  limitations under the License.
-->

# Testing, Licenses & CI/CD

Every repository in the **OpenCity & DX-OS** ecosystem is configured with automated tests, open-source license audits, and automated changelog generation.

---

## 1. Automated Testing

=== "DX-OS Core (`dxos-core`)"

    ```bash
    cd dxos-core
    python -m pytest -q                       # Unit tests for Gateway, Data, Workflow, Insight
    python scripts/check_direct_licenses.py   # Audit Python package licenses
    python scripts/smoke.py                   # End-to-end smoke test with Keycloak, PostgreSQL & S3
    ```

=== "OpenCity Backend (`opencity-backend`)"

    ```bash
    cd opencity-backend
    python -m pytest -q                       # Unit & contract tests for domain routes
    python scripts/check_direct_licenses.py   # Audit Python package licenses
    python scripts/smoke_app.py               # Provision 17 roles & test domain workflows
    ```

=== "OpenCity AI (`opencity-ai`)"

    ```bash
    cd opencity-ai
    python -m pytest -q                       # Test /health, /analyze & ASR endpoints
    python scripts/check_direct_licenses.py   # Ensure all models & packages comply with Apache-2.0 / BSD / MIT
    ```

=== "OpenCity Web (`opencity-frontend`)"

    ```bash
    cd opencity-frontend
    npm run check:catalog                     # Validate services/catalog.json schema
    npm run check:licenses                    # Audit npm dependency licenses
    npm run build                             # TypeScript check + Vite production build
    ```

---

## 2. GitHub Actions CI/CD Workflows

Each repository integrates workflows under `.github/workflows/`:
- **CI (`.github/workflows/ci.yml`)**: Runs automatically on push or Pull Request to `dev` / `main` to verify unit tests, license audits, Docker Compose validation, and builds.
- **Automated `CHANGELOG.md` (`.github/workflows/changelog.yml`)**: Uses `orhun/git-cliff-action@v4` with `cliff.toml`. On merge to `main` or new version tags (`1.0.0`, `1.0.1`...), it regenerates `CHANGELOG.md` with commit links and authors.
- **Docs Deployment (`.github/workflows/docs.yml`)**: Automatically builds `mkdocs` and publishes documentation to GitHub Pages.

---

## 3. Commit Convention (`Conventional Commits`)

So `git-cliff` categorizes changes accurately into `CHANGELOG.md`, commits follow this format:

| Prefix | `CHANGELOG.md` Group | Example |
| --- | --- | --- |
| `feat:` / `feat(scope):` | Added | `feat(reports): add overdue SLA filter` |
| `fix:` / `fix(scope):` | Fixed | `fix(gateway): normalize demo tenant fallback` |
| `docs:` | Documentation | `docs: update Local Stack setup guide` |
| `refactor:` | Changed | `refactor(ai): split schemas and services layers` |
| `perf:` | Performance | `perf(bus): optimize OSM route search index` |
| `test:` | Testing | `test(gateway): add JWT azp validation tests` |
| `ci:` / `chore:` | CI/CD / Maintenance | `ci: add automated CHANGELOG workflow` |
