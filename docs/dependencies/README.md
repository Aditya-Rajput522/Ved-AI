# Dependency and License Register

The M0 baseline had no accepted application runtime dependencies. Local recovery
restored an existing PySide6/Ollama application; the technical verification below
does not establish completion of the M0 compatibility, provenance and license review.

## Recovery dependency record (2026-11-09)

| Dependency | Existing purpose / owner | Local metadata and verification | Replacement path / decision |
|---|---|---|---|
| Ollama Python SDK 0.6.3 | Direct import in application TaskRunner | Installed metadata reports MIT; imports and mocked calls pass on Windows x64 / CPython 3.13.17 | Call is localized in session_manager.py; recovered dependency, no new provider abstraction added |
| PySide6 6.12.0 | Existing desktop UI and QThread worker | Installed metadata reports LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only; imports, offscreen UI, and QThread tests pass | UI/application separation retained; distribution compliance review remains open |

Both are direct dependencies in `pyproject.toml`; exact versions, PyPI artifact
URLs, and SHA-256 hashes are in `uv.lock`. Existing cached artifacts were used
for a separate verification environment with 18 installed distributions and no
dependency conflicts. Publisher provenance and current vulnerability status were
not independently assessed in this recovery task; neither is claimed approved.
Transitive packages remain enumerated in the lockfile. See the
[recovery audit](../RECOVERY_AUDIT.md) for original environment conflicts.

The restored manifest declared `langchain-ollama`, although recovered application
code imports `ollama` directly. The manifest now declares that SDK directly;
unused LangChain dependencies were pruned from the lockfile. No packages were
removed from the original environment. Browser experiments remain stashed.

For every proposed dependency, record:

| Field | Required evidence |
|---|---|
| Name / exact version | Locked package identity |
| Purpose | Specific architecture component it supports |
| Direct or transitive | Dependency path |
| Owner | Module owner |
| License | SPDX identifier and applicable notices |
| Compatibility | CPython 3.13, Windows x64 and wheel/build status |
| Provenance | Source, artifact hash and publisher evidence |
| Security | Known vulnerability review at adoption |
| Replacement path | Adapter or migration strategy |
| Decision | Proposed / accepted / rejected / deferred |

## Initial decisions

| Dependency | Purpose | Status | Notes |
|---|---|---|---|
| Python 3.13 x64 | Runtime baseline | Selected | Project requires Python 3.13.x |
| uv | Environment and lock management | Selected | CI pins uv 0.10.0; commit `uv.lock` |
| Ruff | Formatting and linting | Selected tooling | CI invokes exact version 0.17.4; MIT; not an application runtime dependency |
| sqlcipher3 0.6.5 | Encrypted SQLite adapter candidate | NO-GO / not adopted | Technical probe passed on Windows CPython 3.13; PyPI reports no release provenance; installed metadata has no License field/classifiers; exact wheel SHA-256 not captured; full bundled notice inventory remains open. See `docs/M0/sqlcipher-compatibility-spike.md`. |
| SQLCipher Community Edition 4.20.0 | Encryption engine bundled in tested wheel | Candidate only | SQLCipher CE uses a BSD-style license with user-accessible attribution/notice obligations. Exact bundled license files still need verification before redistribution. |
| PySide6 | Desktop UI | Deferred to M1 | Qt for Python is offered under LGPLv3/GPLv3 or commercial terms. Select a distribution/compliance path before adoption. |
| Playwright | Browser adapter | Deferred to relevant milestone | Runtime/browser installation and license review required before adoption |

## Licensing notes

- The upstream `sqlcipher3` binding repository publishes a Zlib license. This does not by itself prove the complete license set for a wheel bundling SQLCipher and other native components.
- SQLCipher Community Edition is available for open-source and closed-source commercial use subject to its BSD-style license and required copyright/license notices. Preserve the required notices in a user-accessible application/documentation location.
- PySide6 is available under LGPLv3/GPLv3 and commercial licensing. The intended proprietary/commercial distribution must be assessed against the LGPL conditions or a commercial license; do not assume that installing from PyPI resolves the product's compliance obligations.
- These are engineering inventory notes, not legal advice or a final legal opinion.

## SBOM plan

Generate a machine-readable SBOM from the locked environment before release (CycloneDX or SPDX). Include direct and transitive components, exact versions, package URLs, license identifiers and artifact hashes where available. Store the generated SBOM as a CI artifact and attach it to release candidates. This is a plan, not an SBOM.
