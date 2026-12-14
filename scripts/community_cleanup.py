"""DIEM Community inactive-account cleanup: scan, plan, review, delete the approved list.

    scan   fresh inventory of the whole Community -> how many accounts each threshold would remove
    plan   fresh inventory -> register updated -> every candidate -> manifest, review.xlsx,
           approval SHA-256
    apply  deletes only accounts in the approved plan, at most `per_run` per run; no pause between
           runs (Andrea, 2026-12-14); the operator confirms each next run

Every scan, plan, deletion intent and result is logged (thresholds and counts only, no
personal data) in diem-survey-operations/community_cleanup/events.jsonl.

Deletion is irreversible. The register (community_register.py) keeps every deleted
account's username, name, email and dates. See docs/community_cleanup.md.
Run with ArcGIS Pro Python. Never prints or stores credentials.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import community_register as cr  # noqa: E402
import report_community_logins as rcl  # noqa: E402

DEFAULT_OPERATIONS_REPO = Path(r"C:\git\diem-survey-operations")
DEFAULT_GRANTS_LOG = DEFAULT_OPERATIONS_REPO / "data_sharing" / "grants_log.md"
OPERATIONS_FOLDER = "community_cleanup"
DEFAULT_SCAN_LOGIN_MONTHS = (12, 24, 36, 48)
DEFAULT_SCAN_NEVER_MONTHS = (6, 12, 24)
# The community notebook stops when more than 100 AND more than 10% of its table leave at
# once, and runs every 15 minutes. A run stays at or under 100 or 9% of members. No pause is
# enforced between runs (Andrea, 2026-12-14).
MAX_PER_RUN = 250
DEFAULT_PER_RUN = 200
MIN_MINUTES_BETWEEN_RUNS = 0


def per_run_limit(members):
    return min(MAX_PER_RUN, max(100, int(members * 0.09)))
MANIFEST_FIELDS = ["username", "user_id", "full_name", "email", "created_utc",
                   "last_login_utc", "login_status", "owns", "rule", "reason"]
EXCLUDED_FIELDS = MANIFEST_FIELDS + ["excluded_because"]


class CleanupError(Exception):
    """Safe diagnostic; nothing further was deleted."""


# --- rules (pure) ------------------------------------------------------------------------

def eligibility(profile, now, login_months, never_months):
    """(rule, reason) when the account meets a deletion rule, else (None, why not).

    Only fresh AGOL values decide. Unknown dates are never eligible."""
    state, login = rcl.login_state(profile.get("lastLogin"), now)
    created = rcl.timestamp(profile.get("created"))
    if state == "Recorded login":
        cutoff = rcl.months_ago(now, login_months)
        if login < cutoff:
            return "inactive", f"last sign-in {rcl.iso(login)} before {rcl.iso(cutoff)} ({login_months} months)"
        return None, "signed in within the period"
    if state == "No recorded login":
        if created is None:
            return None, "never signed in, creation date unknown"
        cutoff = rcl.months_ago(now, never_months)
        if created < cutoff:
            return "never_signed_in", f"never signed in; created {rcl.iso(created)} before {rcl.iso(cutoff)} ({never_months} months)"
        return None, "never signed in, account too recent"
    return None, "last sign-in unknown: review"


def load_keep_list(root):
    path = Path(root) / "keep_list.csv"
    if not path.exists():
        raise CleanupError(f"Keep list missing: {path}. Create it (columns: account, reason).")
    return {cr.fold(r["account"]): r.get("reason", "") for r in cr.read_rows(path) if r.get("account")}


GRANTS_HEADER = "# Restricted microdata grants log"


def _git(repo, *args):
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise CleanupError(f"git {' '.join(args)} failed in the operations repository. "
                           "Stopped: grants cannot be checked.")
    return result.stdout.strip()


def load_grants_text(path, pull=True):
    """Every recipient ever named in the microdata grants log is protected (free-text log).

    The log must be the pushed, unmodified file of the private operations repository,
    with its header and at least one entry; otherwise planning and deletion stop."""
    path = Path(path)
    if pull:
        repo = _git(path.parent, "rev-parse", "--show-toplevel")
        _git(repo, "pull", "--ff-only", "-q")
        if _git(repo, "status", "--porcelain", "--", str(path)):
            raise CleanupError("The grants log has local, unpushed edits. Stopped: grants cannot be checked.")
        if _git(repo, "rev-list", "--count", "@{u}..HEAD") != "0":
            raise CleanupError("The operations repository has unpushed commits. Stopped: grants cannot be checked.")
    if not path.exists():
        raise CleanupError(f"Microdata grants log not found: {path}. Stopped: grants cannot be checked.")
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    log = text.split("\n## Log\n", 1)
    if (not text.startswith(GRANTS_HEADER) or len(log) != 2
            or not any(line.startswith("- ") for line in log[1].splitlines())):
        raise CleanupError("The grants log is empty or not in its expected format. "
                           "Stopped: grants cannot be checked.")
    return cr.fold(text), cr.sha256(path)


def static_exclusion(profile, signed_in, keep, grants_text, reg):
    """Reason to keep this account, or None. Ownership is checked separately (needs AGOL)."""
    username, email = cr.clean(profile.get("username")), cr.clean(profile.get("email"))
    name = cr.clean(profile.get("fullName"))
    if cr.fold(username) == cr.fold(signed_in):
        return "signed-in administrator"
    if cr.fold(profile.get("role")) == "org_admin" or any(
            str(p).startswith("portal:admin:") for p in (profile.get("privileges") or [])):
        return "administrator"
    if cr.fold(username) in keep or (email and cr.fold(email) in keep):
        return f"keep list: {keep.get(cr.fold(username)) or keep.get(cr.fold(email)) or 'listed'}"
    if (cr.fold(username) in grants_text or (email and cr.fold(email) in grants_text)
            or (len(name) >= 6 and cr.fold(name) in grants_text)):
        return "named in the microdata grants log"
    if not email or "@" not in email:
        return "no email to archive"
    if not cr.clean(profile.get("id")):
        return "no stable account ID"
    if not reg.archived_email(username, email, cr.clean(profile.get("id"))):
        return "email not archived in the register"
    return None


def _rest(gis, path, params):
    """One sharing REST call; an error response raises."""
    result = gis._con.get(f"{gis.url.rstrip('/')}/sharing/rest/{path}", dict(params, f="json"))
    if not isinstance(result, dict) or "error" in result:
        raise LookupError(path)
    return result


def ownership(gis, username):
    """"" | "content" | "group" | "content and group". Raises if it cannot be determined.

    Owning content does not protect an account: at deletion its items and groups are
    deleted permanently (Andrea, 2026-12-14). Uses the REST endpoints: arcgis 2.4
    `User.items()` returns a generator, which is always truthy."""
    root = _rest(gis, f"content/users/{username}", {"num": 1})
    content = bool(root.get("items") or root.get("total"))
    for folder in root.get("folders") or []:
        if content:
            break
        inside = _rest(gis, f"content/users/{username}/{folder['id']}", {"num": 1})
        content = bool(inside.get("items") or inside.get("total"))
    groups = _rest(gis, "community/groups", {"q": f'owner:"{username}"', "num": 1})
    if "total" not in groups:
        raise LookupError("groups")
    group = bool(groups["total"])
    return " and ".join(k for k, v in (("content", content), ("group", group)) if v)


def _paged_ids(gis, path, key, params):
    ids, start = [], 1
    while True:
        page = _rest(gis, path, dict(params, num=100, start=start))
        ids += [entry["id"] for entry in page.get(key) or []]
        start = page.get("nextStart", -1)
        if start in (-1, None) or start <= 1 or not page.get(key):
            return ids, page


DELETE_ATTEMPTS = 4
DELETE_PAUSE_SECONDS = 15   # AGOL may still see just-deleted groups or items for a moment
_pause = time.sleep


def delete_owned(gis, username):
    """Permanently delete every item (all folders) and group the user owns.

    Returns (item_ids, group_ids). Raises on the first failure; what was already
    deleted is returned in the exception's args for the run log."""
    items, root = _paged_ids(gis, f"content/users/{username}", "items", {})
    for folder in root.get("folders") or []:
        items += _paged_ids(gis, f"content/users/{username}/{folder['id']}", "items", {})[0]
    groups, _ = _paged_ids(gis, "community/groups", "results", {"q": f'owner:"{username}"'})
    done_items, done_groups = [], []
    try:
        for item_id in items:
            item = gis.content.get(item_id)
            if item is None:
                continue
            if getattr(item, "protected", False):
                item.protect(enable=False)
            if item.delete(permanent=True) is False:
                raise RuntimeError(f"item {item_id} not deleted")
            done_items.append(item_id)
        for group_id in groups:
            group = gis.groups.get(group_id)
            if group is not None and group.delete() is False:
                raise RuntimeError(f"group {group_id} not deleted")
            done_groups.append(group_id)
    except Exception as error:
        raise RuntimeError(str(error), done_items, done_groups) from None
    return done_items, done_groups


def manifest_row(profile, now, rule, reason):
    state, login = rcl.login_state(profile.get("lastLogin"), now)
    return {"username": cr.clean(profile.get("username")), "user_id": cr.clean(profile.get("id")),
            "full_name": cr.clean(profile.get("fullName")), "email": cr.clean(profile.get("email")),
            "created_utc": rcl.iso(rcl.timestamp(profile.get("created"))),
            "last_login_utc": rcl.iso(login), "login_status": state, "rule": rule, "reason": reason}


# --- operations log (diem-survey-operations) -----------------------------------------------

def _no_personal_data(value):
    """Operations entries carry thresholds, counts and run names only."""
    if isinstance(value, dict):
        return all(_no_personal_data(v) for v in value.values())
    if isinstance(value, (list, tuple)):
        return all(_no_personal_data(v) for v in value)
    if isinstance(value, str):
        return "@" not in value and ":\\" not in value and not value.startswith("/")
    return True


class OperationsLog:
    """Append-only community_cleanup/events.jsonl in the private operations repository.

    Pull fast-forward only, append once (identical entries are not repeated), commit only
    that file, push. Any failure raises, so callers stop before touching accounts."""

    def __init__(self, repo=DEFAULT_OPERATIONS_REPO):
        self.repo = Path(repo)
        self.path = self.repo / OPERATIONS_FOLDER / "events.jsonl"

    def append(self, action, details):
        if not _no_personal_data(details):
            raise CleanupError("Operations entry would contain personal data or a local path; not recorded.")
        _git(self.repo, "pull", "--ff-only", "-q")
        operator = _git(self.repo, "config", "user.name") or "unknown"
        lines = self.path.read_text(encoding="utf-8").splitlines() if self.path.exists() else []
        if any((e.get("action"), e.get("details")) == (action, details) for e in map(json.loads, lines)):
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        entry = {"action": action, "details": details, "operator": operator,
                 "timestamp_utc": cr.iso_now()}
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(entry, sort_keys=True) + "\n")
        relative = f"{OPERATIONS_FOLDER}/events.jsonl"
        _git(self.repo, "add", "--", relative)
        _git(self.repo, "commit", "-q", "-m", f"ops: {action} {details.get('run', '')}".strip(),
             "--", relative)
        _git(self.repo, "push", "-q")


# --- approval ----------------------------------------------------------------------------

POLICY_KEYS = ("organization", "signed_in", "login_months", "never_months", "per_run",
               "owned_content")
OWNED_CONTENT = "delete permanently"   # Andrea, 2026-12-14: owners' items and groups are not kept


def approval_digest(manifest_path, info):
    """SHA-256 over the deletion policy and the exact manifest bytes."""
    policy = json.dumps({k: info[k] for k in POLICY_KEYS}, sort_keys=True)
    digest = hashlib.sha256(policy.encode("utf-8") + b"\n")
    digest.update(Path(manifest_path).read_bytes())
    return digest.hexdigest()


# --- evaluation (pure) ------------------------------------------------------------------

def evaluate(profiles, now, login_months, never_months, signed_in, keep, grants_text, reg):
    """(candidates, excluded, not_eligible). Ownership is checked later, at plan time."""
    candidates, excluded, not_eligible = [], [], 0
    for username, profile in profiles.items():
        profile = dict(profile, username=username)
        rule, reason = eligibility(profile, now, login_months, never_months)
        if rule is None:
            if "unknown" in reason:
                excluded.append(dict(manifest_row(profile, now, "", reason), excluded_because=reason))
            not_eligible += 1
            continue
        why = static_exclusion(profile, signed_in, keep, grants_text, reg)
        row = manifest_row(profile, now, rule, reason)
        if why:
            excluded.append(dict(row, excluded_because=why))
        else:
            candidates.append(row)
    candidates.sort(key=lambda r: (r["last_login_utc"] or r["created_utc"], r["username"].casefold()))
    return candidates, excluded, not_eligible


def _reason_group(reason):
    return reason.split(":", 1)[0]


def _prepare(root, gis, grants_log, pull, inventory):
    cr.ensure_outside_git(root)
    signed_in = gis.users.me.username
    keep = load_keep_list(root)
    grants_text, grants_sha = load_grants_text(grants_log, pull)
    reg, profiles, failures, now = inventory(root, gis)
    if failures:
        raise CleanupError(f"{len(failures)} profiles could not be read; rerun the scan.")
    return signed_in, keep, grants_text, grants_sha, reg, profiles, now


# --- scan --------------------------------------------------------------------------------

STATISTICS_FIELDS = ["login_months", "never_months", "inactive", "never_signed_in",
                     "removable_before_ownership_check", "protected", "protected_by_reason",
                     "unknown_dates", "members"]


def scan(root, gis, login_list, never_list, grants_log, *, ops, pull=True,
         inventory=cr.run_inventory):
    """Read the whole Community once and count what each threshold pair would remove."""
    if not login_list or not never_list or min(*login_list, *never_list) < 1:
        raise CleanupError("Thresholds must be at least 1 month.")
    signed_in, keep, grants_text, _, reg, profiles, now = _prepare(
        root, gis, grants_log, pull, inventory)
    rows = []
    for login_months in sorted(set(login_list)):
        for never_months in sorted(set(never_list)):
            candidates, excluded, _ = evaluate(profiles, now, login_months, never_months,
                                               signed_in, keep, grants_text, reg)
            protected = Counter(_reason_group(e["excluded_because"]) for e in excluded if e["rule"])
            rows.append({
                "login_months": login_months, "never_months": never_months,
                "inactive": sum(c["rule"] == "inactive" for c in candidates),
                "never_signed_in": sum(c["rule"] == "never_signed_in" for c in candidates),
                "removable_before_ownership_check": len(candidates),
                "protected": sum(protected.values()),
                "protected_by_reason": dict(sorted(protected.items())),
                "unknown_dates": sum(1 for e in excluded if not e["rule"]),
                "members": len(profiles)})
    out = cr.ensure_outside_git(root) / "scans" / now.strftime("scan_%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True, exist_ok=False)
    cr.write_rows_atomic(out / "statistics.csv",
                         [dict(r, protected_by_reason=json.dumps(r["protected_by_reason"])) for r in rows],
                         STATISTICS_FIELDS)
    info = {"run": out.name, "as_of_utc": rcl.iso(now), "organization": rcl.COMMUNITY_ORG_ID,
            "members": len(profiles), "statistics": rows}
    (out / "scan_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    ops.append("community_scan", info)
    return out, info


# --- plan --------------------------------------------------------------------------------

def is_fao_email(email):
    """fao.org or any of its subdomains."""
    domain = cr.clean(email).rsplit("@", 1)[-1].casefold() if "@" in cr.clean(email) else ""
    return domain == "fao.org" or domain.endswith(".fao.org")


def write_review(out, info, manifest, excluded):
    """review.xlsx for the operator: summary, every account to delete, protected accounts."""
    try:
        from openpyxl import Workbook
        from openpyxl.utils import get_column_letter
    except ImportError:
        return None
    safe = cr._safe_cell
    book = Workbook()
    summary = book.active
    summary.title = "Summary"
    for key, label in (("created_utc", "Plan made (UTC)"), ("members", "Community members"),
                       ("login_months", "Last sign-in older than (months)"),
                       ("never_months", "Never signed in, created more than (months) ago"),
                       ("accounts", "Accounts to delete"), ("per_run", "Deleted per run (max)"),
                       ("runs", "Runs needed (each confirmed by the operator)"), ("owned_content", "Owned items and groups"),
                       ("excluded", "Protected / excluded"),
                       ("approval_sha256", "Approval SHA-256")):
        summary.append([label, info[key]])
    for rule, count in info["by_rule"].items():
        summary.append([f"  of which {rule.replace('_', ' ')}", count])
    summary.append(["  of which with an FAO email", sum(is_fao_email(r.get("email")) for r in manifest)])
    summary.append(["  of which owning content or groups (deleted permanently with the account)",
                    sum(bool(r.get("owns")) for r in manifest)])
    summary.column_dimensions["A"].width, summary.column_dimensions["B"].width = 48, 70
    for title, rows, fields in (("To delete", manifest, MANIFEST_FIELDS),
                                ("Protected", excluded, EXCLUDED_FIELDS)):
        sheet = book.create_sheet(title)
        sheet.append(["#", "fao_email"] + fields)
        for number, row in enumerate(rows, 1):
            sheet.append([number, "yes" if is_fao_email(row.get("email")) else "no"]
                         + [safe(row.get(f, "")) for f in fields])
        sheet.freeze_panes = "B2"
        sheet.auto_filter.ref = sheet.dimensions
        for index, field in enumerate(["#", "fao_email"] + fields, 1):
            sheet.column_dimensions[get_column_letter(index)].width = (
                6 if field == "#" else 11 if field == "fao_email" else 60 if field in ("reason", "excluded_because") else 28)
    path = out / "review.xlsx"
    book.save(path)
    return path


def plan(root, gis, login_months, never_months, per_run, grants_log, *, ops, pull=True,
         inventory=cr.run_inventory):
    """Every eligible, unprotected account in one manifest, for one review and one approval."""
    if login_months < 1 or never_months < 1:
        raise CleanupError("Thresholds must be at least 1 month.")
    if not 1 <= per_run <= MAX_PER_RUN:
        raise CleanupError(f"Deletions per run must be 1-{MAX_PER_RUN}.")
    signed_in, keep, grants_text, grants_sha, reg, profiles, now = _prepare(
        root, gis, grants_log, pull, inventory)
    per_run = min(per_run, per_run_limit(len(profiles)))
    candidates, excluded, kept = evaluate(profiles, now, login_months, never_months,
                                          signed_in, keep, grants_text, reg)
    manifest = []
    for row in candidates:
        try:
            if gis.users.get(row["username"]) is None:
                excluded.append(dict(row, excluded_because="account no longer exists"))
                continue
            row["owns"] = ownership(gis, row["username"])
        except Exception:
            excluded.append(dict(row, excluded_because="ownership check failed"))
            continue
        manifest.append(row)
    out = cr.ensure_outside_git(root) / "cleanup_runs" / cr.utc_now().strftime("cleanup_%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True, exist_ok=False)
    cr.write_rows_atomic(out / "manifest.csv", manifest, MANIFEST_FIELDS)
    cr.write_rows_atomic(out / "excluded.csv", excluded, EXCLUDED_FIELDS)
    info = {"created_utc": rcl.iso(now), "signed_in": signed_in,
            "organization": rcl.COMMUNITY_ORG_ID, "login_months": login_months,
            "never_months": never_months, "per_run": per_run, "owned_content": OWNED_CONTENT,
            "members": len(profiles), "accounts": len(manifest),
            "runs": -(-len(manifest) // per_run) if manifest else 0,
            "excluded": len(excluded), "not_eligible": kept,
            "by_rule": {r: sum(c["rule"] == r for c in manifest) for r in ("inactive", "never_signed_in")},
            "manifest_sha256": cr.sha256(out / "manifest.csv"), "grants_log_sha256": grants_sha,
            "register_saved_utc": reg.info.get("saved_utc")}
    info["approval_sha256"] = approval_digest(out / "manifest.csv", info)
    (out / "plan_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    info["review"] = str(write_review(out, info, manifest, excluded) or out / "manifest.csv")
    ops.append("community_cleanup_plan", {
        "run": out.name, "login_months": login_months, "never_months": never_months,
        "per_run": per_run, "members": len(profiles), "accounts": len(manifest),
        "by_rule": info["by_rule"],
        "excluded_by_reason": dict(sorted(Counter(_reason_group(e["excluded_because"])
                                                  for e in excluded).items())),
        "approval_sha256": info["approval_sha256"]})
    return out, info


# --- apply -------------------------------------------------------------------------------

def _append_result(path, record):
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def _results(path):
    if not path.exists():
        return {}
    latest = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            latest[cr.fold(record["username"])] = record
    return latest


def _lookup(gis, username):
    """User, None (gone) or 'error'."""
    try:
        return gis.users.get(username)
    except Exception:
        return "error"


def apply(run_dir, approved_sha256, gis, grants_log, *, ops, pull=True, now=None, register_root=None,
          min_wait_minutes=MIN_MINUTES_BETWEEN_RUNS):
    run_dir = cr.ensure_outside_git(run_dir)
    root = run_dir.parent.parent
    if run_dir.parent.name != "cleanup_runs" or (
            register_root and root != Path(register_root).resolve()):
        raise CleanupError("The run folder is not a cleanup run of this register. Nothing was deleted.")
    info = json.loads((run_dir / "plan_info.json").read_text(encoding="utf-8"))
    try:
        actual = approval_digest(run_dir / "manifest.csv", info)
    except KeyError:
        raise CleanupError("plan_info.json is incomplete. Nothing was deleted.") from None
    if not (approved_sha256 and approved_sha256.lower() == actual == info.get("approval_sha256")):
        raise CleanupError("The plan (thresholds, account or manifest) does not match the approved "
                           "SHA-256. Nothing was deleted.")
    if (info["organization"] != rcl.COMMUNITY_ORG_ID or info["login_months"] < 1
            or info["never_months"] < 1 or not 1 <= info["per_run"] <= MAX_PER_RUN
            or info.get("owned_content") != OWNED_CONTENT):
        raise CleanupError("The approved plan has an invalid organization or policy. Nothing was deleted.")
    signed_in = gis.users.me.username
    if cr.fold(signed_in) != cr.fold(info["signed_in"]):
        raise CleanupError("Signed-in account differs from the one that made the plan. Nothing was deleted.")
    manifest = cr.read_rows(run_dir / "manifest.csv")
    keep = load_keep_list(root)
    grants_text, _ = load_grants_text(grants_log, pull)
    reg = cr.Register.load(root)
    log = run_dir / "results.jsonl"
    done = _results(log)
    now = now or cr.utc_now()
    counts = {"deleted": 0, "skipped": 0, "failed": 0}

    # Resolve an interrupted earlier attempt before anything new.
    for key, record in done.items():
        if record["outcome"] == "failed" and _lookup(gis, record["username"]) is None:
            record = dict(record, outcome="deleted",
                          detail=f"verified gone after an earlier failed attempt ({cr.iso_now()})")
            _append_result(log, record)
            done[key] = record
        elif record["outcome"] == "intent":
            user = _lookup(gis, record["username"])
            if user is None:
                record = dict(record, outcome="deleted", detail="verified gone after interrupted run")
                _append_result(log, record)
                done[key] = record
            else:
                raise CleanupError(f"An earlier attempt for {record['username']} has no verified "
                                   "outcome and the account still exists or cannot be read. "
                                   "Review before rerunning.")

    pending = [r for r in manifest if not (done.get(cr.fold(r["username"])) or {}).get("outcome")
               in ("deleted", "skipped", "failed")]
    this_run = pending[:info["per_run"]]
    deleted_times = [cr.parse_time(r.get("utc")) for r in done.values() if r["outcome"] == "deleted"]
    deleted_times = [t for t in deleted_times if t]
    if this_run and deleted_times:
        waited = (cr.utc_now() - max(deleted_times)).total_seconds() / 60
        if waited < min_wait_minutes:
            raise CleanupError(f"The previous run deleted accounts {waited:.0f} minutes ago. Wait "
                               f"{min_wait_minutes - waited:.0f} more minutes so the community "
                               "notebook can catch up. Nothing was deleted.")
    if this_run:  # pushed before any account is touched; a failure stops here
        ops.append("community_cleanup_intent", {
            "run": run_dir.name, "approval_sha256": info["approval_sha256"],
            "login_months": info["login_months"], "never_months": info["never_months"],
            "accounts": len(manifest), "pending": len(pending), "this_run": len(this_run)})

    for row in this_run:
        username = row["username"]
        previous = done.get(cr.fold(username))
        if previous and previous["outcome"] in ("deleted", "skipped", "failed"):
            continue
        user = _lookup(gis, username)
        if user == "error":
            raise CleanupError(f"Could not read {username}; stopped.")
        skip, owns = None, ""
        if user is None:
            skip = "account no longer exists"
        else:
            profile = dict(cr.profile_fields(user), username=username)
            rule, reason = eligibility(profile, now, info["login_months"], info["never_months"])
            created = rcl.iso(rcl.timestamp(profile.get("created")))
            if not row["user_id"] or cr.clean(profile.get("id")) != row["user_id"]:
                skip = "account ID missing or changed since the plan"
            elif created != row["created_utc"]:
                skip = "account creation time changed since the plan"
            elif rule is None:
                skip = f"no longer eligible: {reason}"
            else:
                skip = static_exclusion(profile, signed_in, keep, grants_text, reg)
                if not skip:
                    try:
                        owns = ownership(gis, username)
                    except Exception:
                        skip = "ownership check failed"
        if skip:
            _append_result(log, {"username": username, "outcome": "skipped", "detail": skip,
                                 "utc": cr.iso_now()})
            counts["skipped"] += 1
            continue
        _append_result(log, {"username": username, "outcome": "intent", "utc": cr.iso_now(),
                             "owns": owns})
        deleted_items, deleted_groups = [], []
        if owns:  # owned items and groups are deleted permanently first
            try:
                deleted_items, deleted_groups = delete_owned(gis, username)
            except RuntimeError as error:
                _, deleted_items, deleted_groups = (list(error.args) + [[], []])[:3]
                _append_result(log, {"username": username, "outcome": "failed", "utc": cr.iso_now(),
                                     "detail": f"content deletion failed: {error.args[0]}",
                                     "deleted_items": deleted_items, "deleted_groups": deleted_groups})
                counts["failed"] += 1
                continue
        for attempt in range(DELETE_ATTEMPTS):
            try:
                user.delete()
            except Exception:
                pass  # the lookup below decides what happened
            after = _lookup(gis, username)
            if after is None or after == "error" or attempt == DELETE_ATTEMPTS - 1:
                break
            _pause(DELETE_PAUSE_SECONDS)
        if after is None:
            _append_result(log, {"username": username, "outcome": "deleted", "utc": cr.iso_now(),
                                 "rule": row["rule"], "detail": row["reason"], "owns": owns,
                                 "deleted_items": deleted_items, "deleted_groups": deleted_groups})
            counts["deleted"] += 1
            done[cr.fold(username)] = {"outcome": "deleted"}
        elif after == "error":
            raise CleanupError(f"Deletion of {username} could not be verified; stopped. "
                               "Rerun apply to resolve it.")
        else:
            _append_result(log, {"username": username, "outcome": "failed", "utc": cr.iso_now(),
                                 "detail": "account still exists after delete", "owns": owns,
                                 "deleted_items": deleted_items, "deleted_groups": deleted_groups})
            counts["failed"] += 1

    # Register: one deleted event per verified deletion (idempotent).
    results = _results(log)
    for row in manifest:
        record = results.get(cr.fold(row["username"]))
        if record and record["outcome"] == "deleted":
            account = reg.resolve(row["username"], row["created_utc"], row["user_id"])
            reg.add_event(account["account_key"], "deleted", record["utc"], "exact_utc",
                          f"cleanup {run_dir.name}", cr.ORG_SCOPE,
                          previous=row["email"],
                          detail=f"{row['rule']}: {row['reason']}"
                                 + (f"; owned {record['owns']}: {len(record.get('deleted_items', []))} items "
                                    f"and {len(record.get('deleted_groups', []))} groups deleted"
                                    if record.get("owns") else ""))
    reg.save()
    outcomes = [r for r in results.values() if r["outcome"] != "intent"]
    if this_run:
        ops.append("community_cleanup_result", {
            "run": run_dir.name, "approval_sha256": info["approval_sha256"],
            "deleted": sum(r["outcome"] == "deleted" for r in outcomes),
            "skipped": sum(r["outcome"] == "skipped" for r in outcomes),
            "failed": sum(r["outcome"] == "failed" for r in outcomes),
            "owners_deleted": sum(1 for r in outcomes if r["outcome"] == "deleted" and r.get("owns")),
            "items_deleted": sum(len(r.get("deleted_items") or []) for r in outcomes),
            "groups_deleted": sum(len(r.get("deleted_groups") or []) for r in outcomes),
            "remaining": len(manifest) - len(outcomes),
            "skipped_by_reason": dict(sorted(Counter(
                _reason_group(r.get("detail", "")) for r in outcomes
                if r["outcome"] == "skipped").items()))})
    counts["remaining"] = len(manifest) - len(outcomes)
    cr.write_rows_atomic(run_dir / "results.csv",
                         [dict(username=k, **{f: v.get(f, "") for f in ("outcome", "detail", "utc")})
                          for k, v in results.items()], ["username", "outcome", "detail", "utc"])
    return counts


# --- CLI ---------------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--register-dir", type=Path,
                        default=Path(os.environ.get("DIEM_COMMUNITY_REGISTER", cr.DEFAULT_REGISTER_DIR)))
    parser.add_argument("--grants-log", type=Path, default=DEFAULT_GRANTS_LOG)
    parser.add_argument("--operations-repo", type=Path, default=DEFAULT_OPERATIONS_REPO)
    sub = parser.add_subparsers(dest="command", required=True)
    sc = sub.add_parser("scan")
    sc.add_argument("--login-months", type=int, nargs="+", default=list(DEFAULT_SCAN_LOGIN_MONTHS))
    sc.add_argument("--never-months", type=int, nargs="+", default=list(DEFAULT_SCAN_NEVER_MONTHS))
    p = sub.add_parser("plan")
    p.add_argument("--login-months", type=int, required=True,
                   help="Delete accounts whose last sign-in is older than this.")
    p.add_argument("--never-months", type=int, required=True,
                   help="Delete never-signed-in accounts created longer ago than this.")
    p.add_argument("--fresh", action="store_true",
                   help="Read the whole Community again instead of reusing a scan from the last 24 hours.")
    p.add_argument("--per-run", type=int, default=DEFAULT_PER_RUN,
                   help="Most deletions per apply run (capped by community size).")
    a = sub.add_parser("apply")
    a.add_argument("--run-dir", type=Path, required=True)
    a.add_argument("--approved-sha256", required=True)
    args = parser.parse_args(argv)
    gis, _ = cr.connect_verified()
    ops = OperationsLog(args.operations_repo)
    if args.command == "scan":
        out, info = scan(args.register_dir, gis, args.login_months, args.never_months,
                         args.grants_log, ops=ops)
        print(f"Members: {info['members']} (as of {info['as_of_utc']})")
        rcl.print_table(info["statistics"], [
            ("login_months", "Last sign-in older than (months)"),
            ("never_months", "Never signed in, older than (months)"),
            ("inactive", "Inactive"), ("never_signed_in", "Never signed in"),
            ("removable_before_ownership_check", "Removable"), ("protected", "Protected"),
            ("unknown_dates", "Unknown dates")])
        print(f"\nScan folder: {out}\nContent and group owners are found at plan time. "
              "No accounts were changed.")
    elif args.command == "plan":
        def inventory(root, gis):
            return (None if args.fresh else cr.recent_inventory(root)) or cr.run_inventory(root, gis)
        out, info = plan(args.register_dir, gis, args.login_months, args.never_months,
                         args.per_run, args.grants_log, ops=ops, inventory=inventory)
        print(json.dumps(info, indent=2))
        print(f"\nReview table: {info['review']}\nApproval SHA-256: {info['approval_sha256']}\n"
              "No accounts were changed.")
    else:
        counts = apply(args.run_dir, args.approved_sha256, gis, args.grants_log, ops=ops,
                       register_root=args.register_dir)
        print(json.dumps(counts))
        print(f"Results: {args.run_dir / 'results.csv'}")


if __name__ == "__main__":
    try:
        main()
    except (CleanupError, cr.RegisterError, rcl.ReportError) as error:
        print(f"Stopped: {error}")
        raise SystemExit(1)
