# M0 Repository Governance Record

**Repository:** `Aditya-Rajput522/Ved-AI`  
**Default branch:** `main`  
**Visibility:** Private  
**Record date:** 2026-11-07

## Verified repository state

- The GitHub integration can read and write repository content and reports owner-level repository permissions.
- Pull request #1 is open as a draft and targets `main`.
- GitHub Actions CI run #8 completed successfully.
- The repository is private.
- Reading the classic branch-protection endpoint through the connected GitHub App returned HTTP 403 (resource not accessible by integration).
- Reading repository rulesets returned HTTP 403 stating that GitHub Pro or a public repository is required to enable this feature for this private repository.
- No releases/tags were returned by the repository releases endpoint.

## Governance decision and limitation

Server-enforced branch protection/rulesets are not currently available through the connected integration. GitHub's rulesets endpoint explicitly reports the plan/visibility restriction. Do not claim that `main` is protected.

For a private repository on the current plan, use the documented manual workflow until the owner chooses whether to upgrade the GitHub plan or change repository visibility. Do not make the private repository public without explicit owner approval.

## Required owner action

Choose one:
1. Keep the repository private on the current plan and use feature branches, pull requests, green CI, and explicit owner self-review as the interim control; or
2. Upgrade the GitHub plan to one that supports rulesets/branch protection for private repositories, then configure protection for `main`.

If branch protection becomes available, configure:
- Require a pull request before merging.
- Require the Windows / Python 3.13 baseline CI status check.
- Block force pushes and branch deletion.
- Do not require an approving review from the sole PR author; use owner self-review until another reviewer is available.

## Labels

Recommended label taxonomy is documented in `CONTRIBUTING.md`. Actual label creation/verification remains open because the connected integration does not expose a repository-label administration action.

## Release/tag policy

The semantic version tag and release checklist are documented in `CONTRIBUTING.md`. No release tags currently exist; no release is required for M0.

## M0 status

Governance conventions are documented, but server-enforced branch protection and actual issue-label provisioning are not verified. This record does not mark those controls as completed.
