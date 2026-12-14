---
name: diem-community-cleanup
description: Scan the whole DIEM Community (hqfao-hub AGOL), report how many inactive or never-signed-in accounts given thresholds would remove, and, after the operator reviews the list and says yes, delete those accounts while keeping every subscriber's name and email in the private register on the Data Hub SharePoint. Use when Andrea asks to clean up, count, list or delete inactive Community users, to look up a deleted or former subscriber, or to refresh the subscriber register.
---

# DIEM Community cleanup

Full reference: `C:\git\hub_v3\docs\community_cleanup.md`. Sign-in statistics
without deletion belong to `diem-access-stats`. Never change the community
management notebook from this skill.

## Fixed facts

- Portal `https://hqfao-hub.maps.arcgis.com`, organization `D5aXW6TZFpeM2wke`.
  Only Andrea's DIEM account `Andrea.Amparore_hqfaohub` (org admin) runs this.
  Never use ArcGIS Pro's FAO sign-in.
- Credentials come from Windows Credential Manager (`diem-access-stats` setup).
  Never ask for, read, print or store a password.
- Register (personal data):
  `C:\Users\Amparore\OneDrive - Food and Agriculture Organization\Needs Assessments\01. DIEM Monitoring\08. Data Hub\DIEM_Community_register`.
  Never copy its rows, usernames or emails into Git or chat beyond what Andrea asks.
- Operations log: `C:\git\diem-survey-operations\community_cleanup\events.jsonl`,
  written by the script itself (pull, append, commit that file, push). It holds
  thresholds, counts and run names only. If the push fails the script stops;
  before an apply that means nothing is deleted.
- Python: `& 'C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe' -B 'C:\git\hub_v3\scripts\community_cleanup.py'`.

## 1. Scan first (always)

```powershell
& '<pro-python>' -B 'C:\git\hub_v3\scripts\community_cleanup.py' scan
```

Reads every member once (read-only; a few minutes), updates the register, and
prints a table for each pair of thresholds (defaults: last sign-in older than
12/24/36/48 months x never signed in and created more than 6/12/24 months ago;
change with `--login-months ... --never-months ...`). Report it to Andrea as a
compact table: members, removable by rule, protected, unknown dates. Say that
content and group owners are flagged at plan time (not protected; their content
is deleted with them); the final number can be slightly lower. Andrea's chosen default (2026-12-14): 36 / 12 months.

## Rule: agree thresholds -> review table -> operator's yes -> agent proceeds

Never plan before the operator has agreed the two thresholds after seeing the
scan, and never delete before the operator has reviewed the table and said yes.

### 2. Plan the full list (after thresholds are agreed)

```powershell
& '<pro-python>' -B 'C:\git\hub_v3\scripts\community_cleanup.py' plan --login-months N --never-months X
```

Reuses the scan if it is under 24 hours old (`--fresh` forces a new full read;
deletion rechecks each account live anyway), then checks content and group
ownership (flagged, not protected) and puts every eligible unprotected account in one
`manifest.csv`, and `review.xlsx` in the plan folder (sheets Summary, To delete,
Protected). Give the operator the clickable path of `review.xlsx` and a short
summary: accounts to delete by rule, protected by reason, runs needed. Show the
list in chat only if asked.

### 3. Operator's yes, then the agent proceeds

Ask: "Delete the N accounts listed in review.xlsx (N / X months; approval
SHA-256 `<first 12 chars>…`)? Accounts cannot be restored; names and emails
stay in the register." The yes approves the list and the first batch only; a
new plan needs a new yes. Then run one batch:

```powershell
& '<pro-python>' -B 'C:\git\hub_v3\scripts\community_cleanup.py' apply --run-dir '<plan folder>' --approved-sha256 <approval_sha256>
```

Each run deletes at most `per_run` accounts (default 200, capped at 9% of
members so the community notebook keeps working). There is no pause between
runs (Andrea, 2026-12-14): never wait, sleep or schedule before a run.

**Rule: confirm every next batch (Andrea, 2026-12-14).** After each batch,
report deleted / skipped / failed / remaining (and owners' items and groups
deleted), then stop and ask: "Proceed with batch K of R (up to N accounts)?"
Run the next batch only after a new explicit yes in chat; never schedule or
start it unasked. On the yes, run it at once. Each run logs its intent
before touching accounts, rechecks every account (same ID and creation time,
still eligible, not protected, email archived), permanently deletes owned
items and groups first (item and group IDs go to `results.csv`), verifies each
deletion and logs the result. Give a final total after the last batch. If a run stops on an unverifiable result,
rerun the same command. Never edit the manifest or plan.

Decision (Andrea, 2026-12-14): sign-ins through the Hub and Data Lab do not
update AGOL `lastLogin` (tested that day); accepted. Accounts are free and a
deleted user can create a new one; what matters is that every deleted account
stays in the register.

## Protected (never deleted)

Signed-in admin; organization administrators; `keep_list.csv` in the register
folder (Andrea edits it); anyone named in the microdata grants log (stop if it
is missing, empty, malformed, locally edited or unpushed); accounts without an
ArcGIS user ID or archived email; unknown dates.

Content or group owners are NOT protected and their content is NOT kept
(Andrea, 2026-12-14): `review.xlsx` flags them in the `owns` column, and at
deletion their items (all folders, protection removed) and groups are deleted
permanently, then the account. The approval SHA covers this choice. Mention the
count when asking for approval. FAO emails are flagged in `fao_email`; the
operator decides whether to add any to `keep_list.csv` (columns `account`,
`reason`; username or email) and then re-plan.

## Register requests

- Counts: `community_register.py summary`. Refresh: `community_register.py inventory`.
- Former subscriber: look up `register\subscribers.csv` (statuses
  `current_member`, `deleted_confirmed`, `departed_confirmed`,
  `not_observed_in_later_snapshot`; `previous_emails`) and `subscriber_events.csv`.
- New historical file: `community_register.py stage-sources <file>` then `import-history`.
