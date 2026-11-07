# Contributing to Ved-AI

## Project authority

- Master Blueprint v1.7 is the normative architecture authority.
- Phase 4 Development Roadmap v1.1 is the milestone authority.
- Do not change a trust boundary, data lifecycle, permission rule, supported platform or MVP scope without an architecture decision record and owner review.

## Development baseline

- Target Windows 11 x64 first; Windows 10 is best effort.
- Use CPython 3.13 x64.
- Use `uv` and commit `uv.lock`.
- Keep runtime dependencies minimal. Do not add a package without documenting its purpose, license, Windows/Python compatibility, provenance and replacement path.
- Keep secrets out of source control, logs and ordinary memory. Never commit `.env` files containing secrets.
- Keep generated databases, local credentials and user data outside the repository.

## Changes

1. Work on a feature branch.
2. Keep changes focused and include tests.
3. Run `uv sync --locked`, `uv run python -m unittest discover -s tests -v`, `uvx --from ruff==0.17.4 ruff check .`, and `uvx --from ruff==0.17.4 ruff format --check .`.
4. Document dependency and architecture decisions.
5. Open a pull request against `main`; do not push implementation changes directly to `main`.

## Security

Report suspected vulnerabilities privately to the repository owner. Do not include credentials, tokens, private user data or exploit payloads in public issues.
