# M0 SQLCipher Compatibility Spike

**Technical result:** PASS in GitHub Actions run #8 (2026-11-07)  
**Candidate adoption decision:** NOT APPROVED — provenance and complete license evidence are insufficient  
**Decision owner:** Project owner  
**Scope:** Early compatibility screen only. Full encryption, key lifecycle, recovery, backup/restore, migrations and rekey validation remain M2 work.

## Objective

Verify that a candidate Python binding/native build can be installed and operated on Windows x64 with CPython 3.13 before it is accepted as an implementation dependency.

## Candidate tested

| Field | Evidence |
|---|---|
| Package | `sqlcipher3` |
| Version | `0.6.5` |
| Tested artifact target | CPython 3.13, Windows x86-64 wheel (`cp313-cp313-win_amd64`) |
| Runtime | GitHub Actions `windows-latest`, Python 3.13 |
| SQLCipher runtime | `4.20.0 community` |
| PyPI release | 2026-11-05 |
| PyPI provenance | PyPI reports no provenance for files in this release |
| Installed package license metadata | `License: None`; no License classifiers in wheel metadata |
| Wheel SHA-256 | `C3B5F2AFC45A64D987DDE007C8EF7D21F47014DCF85633C29CCCDD764CDEDEC3` (run #17) |

The `sqlcipher3` upstream repository exposes a Zlib license for its binding project. That fact alone does not establish the complete licensing and notice set for the bundled SQLCipher binary and its integrated components. SQLCipher Community Edition has a separate BSD-style notice and attribution requirement. Review the exact wheel contents and all bundled notices before redistribution.

## Verified technical checks

GitHub Actions run #8 completed successfully on 2026-11-07. Its job log reports:

- CPython 3.13 / Windows runner environment installed successfully.
- `sqlcipher3==0.6.5` installed successfully.
- SQLCipher version reported as `4.20.0 community`.
- Encrypted database create/write/close/reopen: PASS.
- Plaintext SQLite header check: PASS.
- Wrong-key rejection: PASS (expected decryption/HMAC failure was emitted in the test log).
- FTS5 create/query: PASS.
- WAL mode: PASS.

This proves technical compatibility for the tested CI environment and artifact selection. It does not prove wheel provenance, complete licensing, long-term maintenance suitability, or production security.

## Provenance and license review

The PyPI release page reports that no files in version 0.6.5 have provenance attestations. The CI log confirms that the installed distribution metadata contains no `License` field and no license classifiers. The upstream source repository's Zlib license and SQLCipher Community Edition's BSD-style license must be assessed together with all bundled dependencies/notices.

**Decision: NO-GO for accepting `sqlcipher3==0.6.5` as a Ved-AI runtime dependency at this time.** Do not add it to `pyproject.toml` or `uv.lock`.

This is not a finding that the software is necessarily unlawful or technically unsuitable. It means the required artifact provenance and complete redistribution notice evidence have not been established to the project's adoption standard.

## Fallback path

For the next SQLCipher candidate evaluation, prefer a reproducible source-build route using a pinned upstream source revision and verified SQLCipher Community Edition source, with:
- exact source revision and source archive hash recorded;
- reproducible Windows x64 / CPython 3.13 build instructions and CI;
- complete SQLCipher and third-party license/notice inventory;
- generated wheel SHA-256 recorded;
- the same functional probe rerun against the resulting artifact.

Do not silently fall back to standard SQLite because it does not provide the required encryption-at-rest. The source-build fallback is a candidate path, not an approved dependency.

## Required follow-up checklist

- [x] CPython 3.13 Windows x64 CI environment completed.
- [x] Compatible CPython 3.13 Windows x86-64 wheel was selected and installed in CI.
- [x] Import succeeds and SQLCipher version is reported.
- [x] Encrypted database create/write/close/reopen succeeds.
- [x] Database file does not begin with the plaintext SQLite header.
- [x] Wrong key is rejected on first database read.
- [x] FTS5 virtual table creation and query succeed.
- [x] WAL mode is available and reported.
- [x] Exact wheel SHA-256 captured and retained in CI log.
- [ ] Complete bundled license and notice inventory reviewed.
- [ ] Artifact provenance/build origin independently verified or source-build fallback completed.
- [ ] Project owner accepts a candidate for runtime use after evidence review.

## Result record

| Field | Result |
|---|---|
| Test date / operator | 2026-11-07 / GitHub Actions |
| Windows build / architecture | `windows-latest` / x86-64 runner |
| Python version / architecture | CPython 3.13 / x64 |
| Package / version | `sqlcipher3==0.6.5` |
| Wheel filename | `sqlcipher3-0.6.5-cp313-cp313-win_amd64.whl` (selected by pip-compatible resolver) |
| Wheel SHA-256 | `C3B5F2AFC45A64D987DDE007C8EF7D21F47014DCF85633C29CCCDD764CDEDEC3` |
| SQLCipher version | 4.20.0 community |
| License metadata | Missing in installed distribution metadata |
| PyPI provenance | None reported for release files |
| FTS5 / WAL | PASS |
| Encrypted round-trip | PASS |
| Wrong-key rejection | PASS |
| Technical result | PASS |
| Candidate adoption decision | NO-GO pending provenance and license evidence |
| Fallback | Reproducible source-build candidate evaluation |
