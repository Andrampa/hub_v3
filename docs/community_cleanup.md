# DIEM Community subscriber register and inactive-account cleanup

Agents: skill `skills/diem-community-cleanup`. Read-only statistics:
`docs/community_login_report.md`.

## Contract

- **Scope.** DIEM Community organization only (`hqfao-hub`, org
  `D5aXW6TZFpeM2wke`), signed in as `Andrea.Amparore_hqfaohub` (org admin) from
  Windows Credential Manager. Any other identity, organization or a non-admin
  role stops the run.
- **Register first.** Every account ever observed is kept in the subscriber
  register, deleted accounts included, with every email it ever had. An account
  is deleted only if its email is already in the saved register.
- **Personal data stays out of Git.** The register, its sources, inventories,
  keep list and cleanup runs live in the Data Hub SharePoint folder
  `%USERPROFILE%\OneDrive - Food and Agriculture Organization\Needs Assessments\01. DIEM Monitoring\08. Data Hub\DIEM_Community_register`
  (override `DIEM_COMMUNITY_REGISTER`). The scripts refuse any output folder
  inside a Git checkout. Repositories hold code, tests and docs only.
- **Scan first.** `scan` reads the whole Community once and reports, for each
  pair of thresholds, how many accounts would be removed by each rule, how many
  are protected (by reason) and how many have unknown dates. Content and group
  ownership is checked only at plan time. Andrea's default: 36 / 12 months.
- **Logged in the operations repository.** Every scan, plan, deletion intent and
  result is pushed to `diem-survey-operations/community_cleanup/events.jsonl`
  (thresholds and counts only).
- **Two rules, fresh AGOL data only.** Last recorded sign-in older than N
  calendar months; or `lastLogin = -1` (never signed in) and created more than X
  months ago. Missing, invalid or future dates are never eligible. Historical
  dates never decide eligibility.
- **One approved plan.** `plan` writes `manifest.csv` and `approval_sha256`,
  a hash of the manifest bytes plus organization, signed-in account, both
  thresholds and deletions per run. `apply` refuses any change to them, a run folder
  outside this register's `cleanup_runs`, or another identity; never adds
  accounts; deletes only the same account (same ArcGIS user ID, never empty, and
  creation time) after rechecking it, records intent
  before and the verified outcome after, and stops on an unverifiable result.
- **One review, one approval, deletion in chunks.** `plan` reuses a scan younger
  than 24 hours (`--fresh` forces a full read) and puts every eligible,
  unprotected account in one manifest and writes `review.xlsx` (Summary, To
  delete, Protected) for the operator. After the operator's yes, `apply` runs
  repeatedly: each run deletes at most `per_run` accounts (default 200, capped at
  9% of members, never more than 250); there is no pause between runs (Andrea,
  2026-12-14), and the operator confirms each next run. The chunk size keeps under the community notebook's
  mass-removal stop (more than 100 and more than 10% at once); the notebook
  itself is not changed by this work.
- **Content owners are deleted too, with their content.** `review.xlsx` flags
  them (`owns`); at deletion their items (all folders, delete protection
  removed) and groups are deleted permanently, then the account. Deleted item
  and group IDs go to `results.csv`. `owned_content` is part of the approval
  digest. `fao_email` flags FAO addresses for review.
- **Every next batch needs a new yes.** The approval covers the list and the
  first batch; the agent reports each batch and asks before the next one.
- **Hub sign-ins are not in `lastLogin`** (tested 2026-12-14). Andrea accepted
  this: accounts are free and can be recreated; every deleted account stays in
  the register.
- **Protected:** the signed-in admin, organization administrators, `keep_list.csv`,
  anyone named in the microdata grants log (stop if it is missing, empty,
  malformed, locally edited or has unpushed commits),
  accounts without an ArcGIS user ID or without an email archived for that
  exact account.
- **Deletion cannot be undone.** The register keeps contact and history only.

## Register folder

```
DIEM_Community_register\
  keep_list.csv                 account,reason (usernames or emails never deleted)
  sources\                      verified copies of historical files + sources_manifest.csv (SHA-256)
  register\subscribers.csv      one row per account
  register\subscriber_events.csv  append-only history
  register\historical_contacts.csv email-only or unmatched historical contacts
  register\register_info.json   counts, last inventory, last import
  backups\<utc>\                previous register files, written before every save
  inventories\<utc>\users.csv   each live inventory
  scans\scan_<utc>\             statistics.csv, scan_info.json
  cleanup_runs\cleanup_<utc>\   review.xlsx, manifest.csv, plan_info.json, excluded.csv,
                                results.jsonl, results.csv
```

Check who can open the `08. Data Hub` SharePoint folder: the register holds
every subscriber's email.

### subscribers.csv

`account_key` is `username|creation date`: ArcGIS usernames can be reused after
deletion, so creation time separates accounts (historical times within 36 hours
match, because their timezone is unknown). `user_id` is filled from live
inventories. Other fields: current `full_name`, `email`, `previous_emails`,
`created`/`created_tz`, `last_login`/`last_login_tz`, `login_status`,
`enabled_state`, `role`, first/last observed dates, `sources`, and:

| status | meaning |
|---|---|
| `current_member` | in the latest complete organization read |
| `deleted_confirmed` | a recorded deletion result (old script output or a cleanup run) |
| `departed_confirmed` | a live lookup found no such account; departure date unknown, after `last_observed` |
| `not_observed_in_later_snapshot` | absent from a later snapshot (scope in `status_evidence`); not proof of departure |
| `observed_historically` | seen only in old files, no later evidence |

### subscriber_events.csv

Event IDs are content hashes, so re-importing adds nothing. Types: `observed`,
`email_changed`/`name_changed` (previous and new values), `deleted`,
`departed`, `left_hub_group`, `not_observed`, `lookup_error`,
`listed_for_inactive_cleanup`, `microdata_group_revocation_run`. Each has an
`evidence_date` with its precision (`date_from_filename`, `exact_utc_snapshot`,
`confirmed_by_lookup`, `exact_utc`) and an `import_utc`.

## Historical import (done 2026-12-14)

Staged from `C:\git\AGOL_mgmt\scripts\` and `~/DIEM_login_reports\`:

| File | Read as |
|---|---|
| `DIEM_users_20250925.xlsx` `all_users` | legacy-group snapshot; 24 rows with `[Errno 22]` have unknown dates |
| same, `inactive_accounts` | email-only list without header; historical contacts, likely the input of an unlogged list-based deletion |
| `arcgis_users_20251003/1113/1201/1209.xlsx` | legacy-group snapshots; `deleted (...)` rows are deletion events dated by filename |
| `arcgis_users_20251113 - Copy.xlsx` | dry run: sightings only, no deletions |
| `AGOL_revoke_access_to_old_microdata_users_20260513_134449.csv` | microdata-group access history only; never a grant decision |
| `community_logins_20261020…_users.csv` | complete organization snapshot |

Result: 2,706 accounts (2,565 current members, 72 recorded deletions, 69 not
observed later), 440 historical contacts (434 matched to one account, 1
ambiguous, 5 unmatched microdata rows). The 69 are the 68 unexplained legacy
departures plus one reused username (account created 2022, absent from
September 2025; a new account with that username was created in August 2026).
The first live inventory turns confirmed absences into `departed_confirmed`.

Not recoverable: accounts that joined and left between 9 December 2025 and 20
October 2026 without appearing in any source. A role-table CSV export
(`role_table_YYYYMMDD.csv`) can still be staged to recover some.

## Commands

ArcGIS Pro Python (`C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe -B`):

```powershell
python scripts\community_register.py stage-sources <files>   # copy + verify, originals untouched
python scripts\community_register.py import-history           # repeatable
python scripts\community_register.py inventory
python scripts\community_register.py summary
python scripts\community_cleanup.py scan [--login-months 12 24 36 48] [--never-months 6 12 24]
python scripts\community_cleanup.py plan --login-months N --never-months X [--per-run 200]
python scripts\community_cleanup.py apply --run-dir <plan folder> --approved-sha256 <approval_sha256>
```

## Operations log

`C:\git\diem-survey-operations\community_cleanup\events.jsonl` (private operations
repository, whitelisted there) records every `community_scan` (statistics per
threshold pair), `community_cleanup_plan` (thresholds, accounts, counts by rule and
exclusion reason, `approval_sha256`), `community_cleanup_intent` (pushed before
any account is deleted) and `community_cleanup_result` (deleted, skipped, failed,
skip reasons). Entries carry thresholds, counts and run-folder names only; the
script refuses anything containing `@` or a local path. It pulls fast-forward,
appends once, commits only that file and pushes; a failure stops the command,
and before `apply` that means no account is touched.

The community management notebook is not changed by this work. Accounts that
other admins delete through the AGOL pages are caught by the next scan or
inventory (a lookup confirms them as `departed_confirmed`), but only if they
were seen in an earlier scan.

## Verification

```powershell
& '<pro-python>' -m unittest discover -s scripts -p test_community_cleanup.py
```

Offline tests (41) cover scan statistics, the operations log (intent before any
deletion, a failed push stops deletion, no personal data, real commit and push to
a temporary repository), the 2026-12-14 Codex review reproductions (changed
thresholds, missing or changed IDs, replacement accounts, empty or malformed
grants log, outputs inside Git), cutoffs, unknown dates, never-signed-in age, every
exclusion, missing grants log or keep list, chunked runs, review.xlsx, altered manifest,
identity mismatch, sign-in after planning, interrupted and failed deletions,
email history, username reuse, departure confirmation and repeatable import.

Before deleting: run `scan`, agree thresholds, review `review.xlsx`.