# Agent notes — cedwyn-forensic

## SOP for Forensic work

Agreed through the Muse messenger on 1 January 2027. Follow it unless the owner gives an express instruction to bypass it.

- **One path for changes: a pull request.** Open a PR for any change. If a PR is already pending, update that same PR. Do not open a parallel PR.
- **Records travel with the change.** A PR includes its own `CHANGELOG.md`, `README.md` (or `APP-README.md`) and `agent.md` updates.
- **Preview before deploy.** Show a Cloudflare preview to the owner before any deploy. A local Browser-panel preview is evidence only; it does not replace that gate.
- **SemVer.** PR #22 already stages 1.6.0. Do not add another bump unless the scope changes. After this release, each release bumps the patch number (+0.0.1).
- **Auto-merge.** Allowed only after 4 hours with no activity. Any new commit, comment or review resets the timer.
- **Rollback stated in the PR.** For PR #22: revert its merge commit, or close the PR before merge. That restores the `ico` slug, slot 39 of 59, the old `fa.js` paths and version 1.5.0.
- **Cross-repo blockers are relayed, not fixed here.** Do not open parallel PRs in this repo for them. See below.
- **Muse Chats API.** It is unpublished and has no endpoint yet. When it is published, adopt it and add a WebMCP manifest in the Muse Chats API space. Muse is the messenger for now.
- **Language and limits.** Suspected, not alleged. Parcel A and Parcel B stay distinct. Never use Proton or Tab.

## Cross-repo blockers (outside this repo)

1. **Apex router 301.** `https://bucklerfamily.estate/forensic/ico/` returns 301 to `/ico/` (the separate ICO complaints webapp) from the parent site router (`x-apex-router: 1.3.466`, repo `unclehowell/bucklerfamily-estate`). PR #22 removes the colliding slug; it cannot add the old-path redirect. Owner or parent site: add 301 `/forensic/ico/` → `/forensic/information-commissioners-office/`, then rerun the parent build.
2. **Apex shared chrome and slot text.** The apex header/footer slot text (38 of 71) is injected by the parent site build. Rerun that build after merge so deep pages pick up the new footer and parcel links.
3. **Mirror shared scripts.** `/_cedwyn/ghf/ghf-lang.js`, `/_cedwyn/parcel-modal.js` and `/_cedwyn/ghf/ghf-boot.js` return 404 on github.io because they belong to the parent site. `fa.js` does not need them. Left unchanged here.

## Local preview (evidence only, not deployed)

Server: `preview-server.py 3006` serving this checkout under both bases.

- https://pv-4f971a5dc16d-agent37-a585e2d6-70d5-4d46-bdb6-aaa8e14af2e4.freebuff.site/forensic/
- https://pv-4f971a5dc16d-agent37-a585e2d6-70d5-4d46-bdb6-aaa8e14af2e4.freebuff.site/cedwyn-forensic/

This is a local Browser-panel preview. It is not the Cloudflare preview gate and nothing is deployed. Live apex and mirror rendering after deploy are not checked.
