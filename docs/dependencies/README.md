# Dependency and License Register

No application runtime dependencies have been accepted yet. Keep the initial runtime dependency set empty until a dependency has passed the M0 compatibility and license review.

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
| Python 3.13 x64 | Runtime baseline | Pinned baseline | Exact patch supplied by environment; compatibility range is 3.13.x |
| uv | Environment and lock management | Tooling selected | Pin the installer/tool version in CI and document local version |
| Ruff | Formatting and linting | Tooling selected | CI invokes exact version 0.17.4; MIT; not an application runtime dependency |
| SQLCipher Python binding | Encrypted SQLite adapter | Under M0 evaluation | Do not add to runtime dependencies until the Windows spike passes |
| PySide6 | Desktop UI | Deferred to M1 | LGPL/GPL and distribution compliance review required before adoption |
| Playwright | Browser adapter | Deferred to relevant milestone | Runtime/browser installation and license review required before adoption |

## SBOM plan

Generate a machine-readable SBOM from the locked environment before release (CycloneDX or SPDX). Include direct and transitive components, exact versions, package URLs, license identifiers and artifact hashes where available. Store the generated SBOM as a CI artifact and attach it to release candidates. This is a plan, not an SBOM.
