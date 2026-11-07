# M0 Repository Governance Record

**Repository:** `Aditya-Rajput522/Ved-AI`  
**Default branch:** `main`  
**Visibility:** Private — owner decision confirmed 2026-11-07  
**Record date:** 2026-11-07

## Verified repository state

- The GitHub integration can read and write repository content and reports owner-level repository permissions.
- Pull request #1 is open as a draft and targets `main`.
- Windows CI run #17 completed successfully for commit `fe6aaec`.
- The repository remains private.
- Reading the classic branch-protection endpoint through the connected GitHub App returned HTTP 403 (resource not accessible by integration).
- Reading repository rulesets returned HTTP 403 stating that GitHub Pro or a public repository is required to enable this feature for this private repository.
- No releases/tags were returned by the repository releases endpoint.

## Owner decision — interim governance

The owner explicitly chose to **keep Ved-AI private on the current GitHub plan**. Do not change repository visibility or upgrade the plan without a new explicit owner decision.

Until server-enforced branch protection is available, apply these manual controls:

1. All implementation work goes through a feature branch and pull request targeting `main`.
2. CI must pass on the exact PR head commit before merge.
3. The repository owner performs and records a self-review of the complete diff, architecture/security implications, test evidence and dependency/license changes.
4. Do not push implementation changes directly to `main`.
5. Do not merge a draft PR or any PR with failing/pending required checks.
6. Keep force-pushes and branch deletion off-limits as an operating rule; this is a documented manual rule, not a server-enforced setting.
7. Revisit enforced rulesets only if the plan changes or GitHub enables them for this repository.

## Issue labels

The label taxonomy is documented in `CONTRIBUTING.md`. The connected GitHub integration does not expose a repository-label creation/list action, so actual label provisioning cannot be completed or verified from this workflow. This is an administrative convenience, not a blocker for the M0 source baseline; use consistent labels when available.

## Release/tag policy

The semantic version tag and release checklist are documented in `CONTRIBUTING.md`. No release tags currently exist; no release is required for M0.

## M0 governance status

<ins>Interim governance decision recorded and accepted.</ins> Server-enforced branch protection is unavailable on the current private-repository plan; manual PR, green CI and owner self-review controls are the approved interim approach. Actual issue-label provisioning remains unverified and non-blocking.
