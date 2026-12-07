<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->

<!-- REUSE-IgnoreStart -->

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

# Contributing, Security & Contact

The **OpenCity & DX-OS** ecosystem is developed as open-source software (**Apache License 2.0**) and warmly welcomes community contributions.

---

## 1. Official Contact Channels

| Channel | Address |
| --- | --- |
| **Official Web Portal** | [https://opencity.id.vn/](https://opencity.id.vn/) |
| **Support & Contact Email** | [hotro@opencity.id.vn](mailto:hotro@opencity.id.vn) |
| **GitHub Organization** | [https://github.com/HouHackathon-CHP](https://github.com/HouHackathon-CHP) |

---

## 2. Contributing Workflow

1. **Fork & Branch from `dev`**:
   - `dev` is the main integration branch for new features and fixes; `main` remains stable for releases.
   - Use clear branch names: `feature/feature-name` or `fix/issue-description`.
2. **Code & License Standards**:
   - Add `# SPDX-License-Identifier: Apache-2.0` (or `// SPDX-License-Identifier: Apache-2.0` for Kotlin/TypeScript) at the top of new source files.
   - Do not introduce dependencies with licenses incompatible with Apache-2.0 (run the license check script before opening a PR).
3. **Test & Submit Pull Request**:
   - Ensure all local tests pass.
   - Write Conventional Commits and target your PR to the `dev` branch.

---

## 3. Security Policy

We maintain and patch security issues for official releases (`1.0.x`).

If you discover a security vulnerability (e.g., `X-Internal-Secret` exposure, JWT/RBAC/tenant isolation bypass, file upload vulnerability, or dependency vulnerability), please **do not** open a public Issue. Report it directly via:

- **Email**: [hotro@opencity.id.vn](mailto:hotro@opencity.id.vn)

**Response commitments:**
1. Acknowledge receipt of the report within **48 hours**.
2. Assess severity within **7 days**.
3. Release a patch for confirmed vulnerabilities within **14 days** (or sooner depending on severity).

---

## 4. Code of Conduct

This project follows **Contributor Covenant v2.0**: all members and contributors must maintain respectful, constructive communication and zero harassment of any kind. Violations may be reported to [hotro@opencity.id.vn](mailto:hotro@opencity.id.vn).

---

## 5. Engineering Team (HouHackathon-CHP)

| Member | Role / GitHub |
| --- | --- |
| **Trương Ngọc Hiểu** | [@hieutnago](https://github.com/hieutnago) |
| **Trần Trọng Chiến** | [@blueMonkey23](https://github.com/blueMonkey23) |
| **Nguyễn Hà Phương** | [@ourstorycomic](https://github.com/ourstorycomic) |

<!-- REUSE-IgnoreEnd -->
