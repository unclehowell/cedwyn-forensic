# Forensic Assessments — webapp 39 of 59

This repository is the source of truth for the webapp served at `/forensic/` (slot 39 of 59). The retired `section/forensic` branch in `unclehowell/cedwyn` is not the editing source.

## What is here

The directory contains 64 published institutional assessments and 17 further institutional records with correspondence but no completed assessment. Each assessed institution has its own page. Published assessments remain intact; later correspondence is recorded in dated “Since last assessment” sections and the activity journal.

The index is a dashboard: one compact gauge/bar card per institutional record (short name and visual meter only), plus compact measure tiles for the published snapshot (64 assessed, 206 new emails logged, 20 status changes, 17 not yet assessed and the indicator reading split). Selecting a card or measure opens a modal with the full record text, findings, summary and links (full page permalink, catalogue record, activity journal); the modal closes on Esc, the close button or a backdrop click. Every record remains a normal link in the DOM for accessibility and search, and without JavaScript the cards navigate to the institution pages as before.

## Cedwyn integration

- The shared Cedwyn header supplies navigation, the day/night choice and the Garden City Cymru store banner. Do not add local duplicates.
- The webapp remains **39 of 59**, between That Old Chestnut (38) and Mr Wolf (40).
- The common agent footer and guestbook script provide the page change-history table and agent guestbook.
- The build creates a compact, read-only SQLite slice at `/forensic/_db/` from the central catalogue. The central catalogue remains authoritative; this app does not maintain a second master evidence database.
- Detail pages retain their assessment, correspondence and source references. Index edits do not rewrite those findings.

## Editing

Edit this repository's `main` branch. Keep public changes evidence-attributed, neutral and explicit about limitations. Do not expose private correspondence or CRM identifiers.

Version: 1.5.0. See `CHANGELOG.md`.
