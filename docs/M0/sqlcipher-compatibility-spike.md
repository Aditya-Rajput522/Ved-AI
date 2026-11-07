# M0 SQLCipher Compatibility Spike

**Status:** NOT RUN — requires a native Windows x64 + CPython 3.13 environment  
**Decision owner:** Project owner  
**Scope:** Early compatibility screen only. Full encryption, key lifecycle, recovery, backup/restore, migrations and rekey validation remain M2 work.

## Objective

Verify that a candidate Python binding/native build can be installed and operated on Windows x64 with CPython 3.13 before it is accepted as an implementation dependency.

## Candidate evaluation

The first candidate to evaluate is the maintained `sqlcipher3` Python binding distribution. Do not assume that a published wheel is compatible until the exact CPython 3.13 / Windows x86-64 artifact is verified.

Candidate is **not approved** by this document. Record the exact package name/version, wheel filename, SHA-256, source URL, publisher/provenance evidence, SQLCipher version and license before deciding.

## Windows test procedure

From the repository root in PowerShell:

```powershell
uv python install 3.13
uv venv
uv pip install --python .venv\Scripts\python.exe sqlcipher3
uv run --no-sync python tools/sqlcipher_probe.py
```

For a reproducible test, replace the unpinned candidate install with the exact version and wheel/hash recorded in the decision register. Do not add the candidate to project dependencies until the review passes.

## Required checks

- [ ] CPython 3.13 x64 on Windows 11 confirmed.
- [ ] A compatible wheel is available; no undocumented local compiler or DLL workaround.
- [ ] Wheel filename, SHA-256, source and publisher/provenance recorded.
- [ ] Package and bundled SQLCipher license terms reviewed and recorded.
- [ ] Import succeeds and SQLCipher version is reported.
- [ ] Encrypted database create/write/close/reopen succeeds.
- [ ] Database file does not begin with the plaintext SQLite header.
- [ ] Wrong key is rejected on first database read.
- [ ] FTS5 virtual table creation and query succeed.
- [ ] WAL mode is available and reported.
- [ ] Result is reproducible from a clean Windows environment.

## Go / no-go rule

**GO to M2 candidate selection** only if all checks pass and the license/provenance review is acceptable.

**NO-GO** if the wheel is missing/incompatible, requires undocumented native setup, lacks acceptable licensing/provenance, or any functional check fails. Record the evidence and evaluate a documented alternative; do not silently fall back to standard SQLite because it does not provide the required encryption-at-rest.

## Result record

| Field | Result |
|---|---|
| Test date / operator | Pending |
| Windows build / architecture | Pending |
| Python version / architecture | Pending |
| Package / version | Pending |
| Wheel filename / SHA-256 | Pending |
| SQLCipher version | Pending |
| License review | Pending |
| FTS5 / WAL | Pending |
| Encrypted round-trip | Pending |
| Wrong-key rejection | Pending |
| Decision | NOT RUN |
