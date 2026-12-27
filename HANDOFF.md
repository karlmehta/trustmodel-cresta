# trustmodel-cresta — Handoff & Status

**Last updated:** 2026-12-26
**Branch:** main @ 3bfa32079aff7d58a74dfb60f9a4fe781ea738d2

## Current Status
Initial release shipped. The library covers all three integration paths (MCP Tool, OTel Bridge, Temporal Activity) with a public README. A cleanup commit removed named customer references from the "Who uses this" section, replacing them with role-based descriptions (BPO operators, healthcare payers, mortgage servicers, insurance carriers).

## Open Work
- Open PRs: 0
- Check live: `gh pr list --repo karlmehta/trustmodel-cresta`

## Known Issues
- Check GitHub Issues: `gh issue list --repo karlmehta/trustmodel-cresta --state open`
- No test suite confirmed yet — verify `pytest` coverage exists before shipping new features

## Deployment
This is a library package — no server deployment. Distribution is via:
- PyPI: `pip install trustmodel-cresta` (publish via `twine upload dist/*` from a clean `python -m build`)
- npm: `npm publish` for `@trustmodel/cresta`

Publishing requires credentials stored outside the repo (PyPI token, npm token).

## Next Steps
- Add `pytest` test suite with synthetic conversation fixtures (no real PHI)
- Add `CONTRIBUTING.md` (referenced in README but not yet present)
- Wire CI (GitHub Actions) for `pytest` on PRs
- Consider publishing to PyPI if not already live
- Add compliance framework mapping tests (HIPAA, FCRA, ECOA) with synthetic data

## Environment Variables Required
```
TRUSTMODEL_API_KEY          # TrustModel API key (tm-...)
TRUSTMODEL_COMPLIANCE_FRAMEWORKS  # Comma-separated: HIPAA,FCRA,ECOA
```
