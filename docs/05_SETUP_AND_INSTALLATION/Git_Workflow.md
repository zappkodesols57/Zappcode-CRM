# Git Workflow (code repo)

| Item | Rule |
| :--- | :--- |
| Main branch | `main` — always deployable; protected |
| Integration branch | `develop` — staging deploys from here |
| Feature branch | `feature/<p1-id>-<short-desc>` e.g. `feature/p1-12-transition-executor` |
| Bug branch | `bugfix/<short-desc>` |
| Commit message | one short line: `feat(scope): <what> (DD/MM/YYYY)` / `fix(scope): <what> (DD/MM/YYYY) (<ticket>)` |
| Pull request | 1 sub-module or less per PR; other dev reviews; CI (ruff + pytest + coverage) must pass |
| Merge | squash merge into `develop`; `develop` → `main` at release |
| Releases | tag `v1.0.0` style; changelog in PR description |
| Never | force-push shared branches, commit `.env`/secrets, commit real patient data |

**Weekly rhythm (2 devs):** Monday plan from [Roadmap](../01_PROJECT_OVERVIEW/Roadmap.md) · daily 10-minute sync · Friday demo on staging + update hours in the Timeline sheet's Status column.
