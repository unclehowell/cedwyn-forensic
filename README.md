# cedwyn-forensic

Forensic Assessments webapp, served at https://bucklerfamily.estate/forensic/ with a fallback mirror at https://unclehowell.github.io/cedwyn-forensic/ . See APP-README.md, FLYWHEEL.md and agent.md.

## Change rules (SOP)

- Changes go through a pull request. Update a pending PR; do not open a parallel one.
- A PR carries its own CHANGELOG.md, README.md/APP-README.md and agent.md updates, and states its rollback.
- Show a Cloudflare preview to the owner before deploy. A local preview is evidence only, not that gate.
- SemVer: PR #22 stages 1.6.0; after that, releases bump the patch number (+0.0.1).
- Auto-merge only after 4 hours idle; any activity resets the timer.
- Cross-repo blockers (apex 301, apex shared chrome, mirror `/_cedwyn/*` scripts) are relayed to the owner and parent site. Do not fix them with parallel PRs here.

See agent.md for the full SOP, blockers and rollback.
