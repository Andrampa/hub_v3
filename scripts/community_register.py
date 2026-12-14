"""DIEM Community subscriber register: history import, live inventory, archive.

The register keeps every DIEM Community account ever observed, including deleted
ones, so their name and email are never lost. It holds personal data and lives
outside Git, by default in Andrea's FAO OneDrive (SharePoint) folder.
See docs/community_cleanup.md.

Commands (ArcGIS Pro Python for `inventory`; any Python with pandas otherwise):
    stage-sources FILE...    copy historical files into the register, verify SHA-256
    import-history           import every staged historical file (repeatable)
    inventory                fresh read-only DIEM Community inventory, merged into the register
    summary                  print register counts
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import report_community_logins as rcl  # noqa: E402

DEFAULT_REGISTER_DIR = (Path.home() / "OneDrive - Food and Agriculture Organization"
                        / "Needs Assessments" / "01. DIEM Monitoring" / "08. Data Hub"
                        / "DIEM_Community_register")
EXPECTED_ADMIN = "Andrea.Amparore_hqfaohub"
LEGACY_SCOPE = f"legacy Hub group {rcl.LEGACY_GROUP_ID}"
ORG_SCOPE = f"DIEM Community organization {rcl.COMMUNITY_ORG_ID}"

CURRENT, DELETED, DEPARTED, NOT_OBSERVED, OBSERVED = (
    "current_member", "deleted_confirmed", "departed_confirmed",
    "not_observed_in_later_snapshot", "observed_historically")

SUBSCRIBER_FIELDS = [
    "account_key", "username", "user_id", "org_id", "full_name", "email", "previous_emails",
    "created", "created_tz", "last_login", "last_login_tz", "login_status", "enabled_state",
    "role", "status", "status_date", "status_evidence", "first_observed", "last_observed",
    "sources",
]
EVENT_FIELDS = [
    "event_id", "account_key", "event_type", "evidence_date", "evidence_precision",
    "import_utc", "source", "scope", "previous_value", "new_value", "detail",
]
CONTACT_FIELDS = [
    "contact_id", "email", "username", "full_name", "source", "evidence_date",
    "matched_account_keys", "resolution", "detail",
]
SOURCE_FIELDS = ["file", "original_path", "sha256", "bytes", "staged_utc", "verified"]

# Known historical files. Dates come from the file name: approximate event dates.
HISTORICAL_SOURCES = {
    "DIEM_users_20250925.xlsx": {
        "kind": "legacy_snapshot", "sheet": "all_users", "date": "2025-09-25",
        "deletions": False, "absence": True, "contacts_sheet": "inactive_accounts"},
    "arcgis_users_20251003.xlsx": {
        "kind": "legacy_snapshot", "sheet": "users", "date": "2025-10-03",
        "deletions": True, "absence": True},
    "arcgis_users_20251113.xlsx": {
        "kind": "legacy_snapshot", "sheet": "users", "date": "2025-11-13",
        "deletions": True, "absence": True},
    "arcgis_users_20251113 - Copy.xlsx": {
        "kind": "legacy_snapshot", "sheet": "users", "date": "2025-11-13",
        "deletions": False, "absence": False,
        "note": "dry run of the old script: 'would delete' rows are not deletions"},
    "arcgis_users_20251201.xlsx": {
        "kind": "legacy_snapshot", "sheet": "users", "date": "2025-12-01",
        "deletions": True, "absence": True},
    "arcgis_users_20251209.xlsx": {
        "kind": "legacy_snapshot", "sheet": "users", "date": "2025-12-09",
        "deletions": True, "absence": True},
    "AGOL_revoke_access_to_old_microdata_users_20260513_134449.csv": {
        "kind": "microdata_revocation", "date": "2026-05-13"},
}
ORG_REPORT_PATTERN = re.compile(r"^community_logins_(\d{8})T\d+_\d+Z_users\.csv$")
ROLE_TABLE_PATTERN = re.compile(r"^role_table_(\d{8})\.csv$")


class RegisterError(Exception):
    """Safe diagnostic; the register was not written."""


def ensure_outside_git(path):
    """Personal data never goes into a Git working tree (any parent holding .git)."""
    resolved = Path(path).resolve()
    for folder in (resolved, *resolved.parents):
        if (folder / ".git").exists():
            raise RegisterError(f"{resolved} is inside the Git checkout {folder}. "
                                "The register and its outputs must stay outside Git.")
    return resolved


def utc_now():
    return datetime.now(timezone.utc)


def iso_now():
    return utc_now().isoformat(timespec="seconds")


def fold(value):
    return (value or "").strip().casefold()


def clean(value):
    """Text value from a cell; NaN/None become empty."""
    if value is None:
        return ""
    text = str(value).strip()
    return "" if text.lower() in ("nan", "nat", "none") else text


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_time(text):
    """ISO text (with or without offset) -> aware UTC datetime; None if empty/invalid."""
    text = clean(text)
    if not text:
        return None
    try:
        value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


# --- CSV storage -----------------------------------------------------------------------

def _safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def _unsafe_cell(value):
    if value.startswith("'") and value[1:].lstrip().startswith(("=", "+", "-", "@")):
        return value[1:]
    return value


def read_rows(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return [{k: _unsafe_cell(v or "") for k, v in row.items()} for row in csv.DictReader(handle)]


def write_rows_atomic(path, rows, fields):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows({k: _safe_cell(row.get(k, "")) for k in fields} for row in rows)
    os.replace(tmp, path)


class Register:
    """In-memory register; `save` backs up the previous files and writes atomically."""

    def __init__(self, root):
        self.root = Path(root)
        self.dir = self.root / "register"
        self.subscribers = {}
        self.events = {}
        self.contacts = {}
        self.info = {}
        self.import_utc = iso_now()

    # Paths
    @property
    def files(self):
        return {"subscribers": self.dir / "subscribers.csv",
                "events": self.dir / "subscriber_events.csv",
                "contacts": self.dir / "historical_contacts.csv",
                "info": self.dir / "register_info.json"}

    @classmethod
    def load(cls, root):
        reg = cls(root)
        files = reg.files
        reg.subscribers = {r["account_key"]: r for r in read_rows(files["subscribers"])}
        reg.events = {r["event_id"]: r for r in read_rows(files["events"])}
        reg.contacts = {r["contact_id"]: r for r in read_rows(files["contacts"])}
        if files["info"].exists():
            reg.info = json.loads(files["info"].read_text(encoding="utf-8"))
        return reg

    def save(self):
        ensure_outside_git(self.root)
        self.dir.mkdir(parents=True, exist_ok=True)
        files = self.files
        existing = [p for p in files.values() if p.exists()]
        if existing:
            backup = self.root / "backups" / utc_now().strftime("%Y%m%dT%H%M%S_%fZ")
            backup.mkdir(parents=True, exist_ok=False)
            for path in existing:
                shutil.copy2(path, backup / path.name)
        self.recompute_status()
        write_rows_atomic(files["subscribers"],
                          sorted(self.subscribers.values(), key=lambda r: r["account_key"]),
                          SUBSCRIBER_FIELDS)
        write_rows_atomic(files["events"],
                          sorted(self.events.values(), key=lambda r: (r["evidence_date"], r["event_id"])),
                          EVENT_FIELDS)
        write_rows_atomic(files["contacts"],
                          sorted(self.contacts.values(), key=lambda r: r["contact_id"]),
                          CONTACT_FIELDS)
        self.info["saved_utc"] = iso_now()
        self.info["counts"] = self.counts()
        tmp = files["info"].with_suffix(".json.tmp")
        tmp.write_text(json.dumps(self.info, indent=2), encoding="utf-8")
        os.replace(tmp, files["info"])
        # Read back: a register that cannot be re-read is not archived.
        check = Register.load(self.root)
        if (len(check.subscribers), len(check.events), len(check.contacts)) != (
                len(self.subscribers), len(self.events), len(self.contacts)):
            raise RegisterError("Register read-back does not match what was written.")

    # Accounts
    def find_accounts(self, username):
        key = fold(username)
        return [r for r in self.subscribers.values() if fold(r["username"]) == key]

    def resolve(self, username, created=None, user_id=""):
        """Existing account for this username (and creation time), or a new one.

        Usernames can be reused after deletion, so creation time separates accounts.
        Historical times have unknown timezones, so 36 hours count as the same creation."""
        candidates = self.find_accounts(username)
        if user_id:
            for row in candidates:
                if row["user_id"] == user_id:
                    return row
        created_dt = parse_time(created)
        if user_id:
            candidates = [r for r in candidates if not r["user_id"]]
        if created_dt:
            for row in candidates:
                known = parse_time(row["created"])
                if known and abs(known - created_dt) <= timedelta(hours=36):
                    return row
            for row in candidates:
                if not parse_time(row["created"]) and not row["user_id"]:
                    return row
        elif len(candidates) == 1:
            return candidates[0]
        elif candidates:
            return max(candidates, key=lambda r: r["created"])
        key = f"{fold(username)}|{created_dt.date().isoformat() if created_dt else 'unknown'}"
        while key in self.subscribers:
            key += "+"
        row = {f: "" for f in SUBSCRIBER_FIELDS}
        row.update(account_key=key, username=username, created=clean(created) if created_dt else "")
        self.subscribers[key] = row
        return row

    def add_event(self, account_key, event_type, evidence_date, precision, source,
                  scope="", previous="", new="", detail=""):
        payload = "\x1f".join(str(x) for x in (account_key, event_type, evidence_date, precision,
                                                 source, scope, previous, new, detail))
        event_id = hashlib.sha1(payload.encode("utf-8")).hexdigest()[:20]
        if event_id not in self.events:
            self.events[event_id] = {
                "event_id": event_id, "account_key": account_key, "event_type": event_type,
                "evidence_date": evidence_date, "evidence_precision": precision,
                "import_utc": self.import_utc, "source": source, "scope": scope,
                "previous_value": previous, "new_value": new, "detail": detail}
        return event_id

    def observe(self, username, *, source, scope, evidence_date, precision, created="",
                created_tz="", full_name="", email="", last_login="", last_login_tz="",
                login_status="", user_id="", org_id="", enabled_state="", role=""):
        """Record one sighting of an account; keeps every email and name ever seen."""
        row = self.resolve(username, created, user_id)
        key = row["account_key"]
        newer = evidence_date >= (row["last_observed"] or "")
        self.merge_identity(row, evidence_date, precision, source, scope,
                            email=email, full_name=full_name)
        if user_id and not row["user_id"]:
            row["user_id"] = user_id
        if org_id and (not row["org_id"] or newer):
            row["org_id"] = org_id
        if created and (not row["created"] or not row["created_tz"]
                        or (created_tz == "UTC" and row["created_tz"] != "UTC")):
            row["created"], row["created_tz"] = created, created_tz
        if newer:
            for field, value in (("last_login", last_login), ("last_login_tz", last_login_tz),
                                 ("login_status", login_status), ("enabled_state", enabled_state),
                                 ("role", role)):
                if value or field in ("last_login", "last_login_tz"):
                    row[field] = value
        row["first_observed"] = min(filter(None, [row["first_observed"], evidence_date]))
        row["last_observed"] = max(row["last_observed"], evidence_date)
        sources = {s for s in row["sources"].split(";") if s}
        sources.add(source)
        row["sources"] = ";".join(sorted(sources))
        self.add_event(key, "observed", evidence_date, precision, source, scope)
        return row

    def merge_identity(self, row, evidence_date, precision, source, scope, email="", full_name=""):
        """Current email/name follow the newest evidence; every earlier email is kept."""
        newer = evidence_date >= (row["last_observed"] or "")
        for field, value, kind in (("email", email, "email_changed"),
                                   ("full_name", full_name, "name_changed")):
            value = clean(value)
            if not value or "@" not in value and field == "email":
                continue
            if row[field] and fold(row[field]) != fold(value):
                old, new = (row[field], value) if newer else (value, row[field])
                self.add_event(row["account_key"], kind, evidence_date, precision, source,
                               scope, old, new)
                if field == "email":
                    previous = {e for e in row["previous_emails"].split(";") if e}
                    previous.add(old)
                    previous.discard(new)
                    row["previous_emails"] = ";".join(sorted(previous))
            if not row[field] or newer:
                row[field] = value

    def add_contact(self, email, source, evidence_date, *, username="", full_name="", detail=""):
        email = clean(email)
        matches = [r["account_key"] for r in self.subscribers.values()
                   if email and (fold(r["email"]) == fold(email)
                                 or fold(email) in {fold(e) for e in r["previous_emails"].split(";")})]
        if username:
            by_name = [r["account_key"] for r in self.find_accounts(username)]
            matches = by_name or matches
        resolution = ("unique_match" if len(matches) == 1 else
                      "ambiguous" if matches else "unmatched")
        contact_id = hashlib.sha1("\x1f".join((fold(email), fold(username), source)).encode()).hexdigest()[:20]
        self.contacts[contact_id] = {
            "contact_id": contact_id, "email": email, "username": username,
            "full_name": full_name, "source": source, "evidence_date": evidence_date,
            "matched_account_keys": ";".join(sorted(matches)), "resolution": resolution,
            "detail": detail}
        return matches if len(matches) == 1 else []

    # Status
    def recompute_status(self):
        latest_org = self.info.get("latest_organization_snapshot", "")
        by_account = {}
        for event in self.events.values():
            by_account.setdefault(event["account_key"], []).append(event)
        for key, row in self.subscribers.items():
            events = sorted(by_account.get(key, []), key=lambda e: e["evidence_date"])
            observed = [e for e in events if e["event_type"] == "observed"]
            last_obs = observed[-1]["evidence_date"] if observed else ""
            deleted = [e for e in events if e["event_type"] == "deleted"]
            departed = [e for e in events if e["event_type"] == "departed"
                        and e["evidence_date"] >= last_obs]
            absent = [e for e in events if e["event_type"] == "not_observed"
                      and e["evidence_date"] > last_obs]
            org_obs = [e for e in observed if e["scope"] == ORG_SCOPE]
            if deleted:
                status, evidence = DELETED, deleted[-1]
            elif departed:
                status, evidence = DEPARTED, departed[-1]
            elif absent:
                status, evidence = NOT_OBSERVED, absent[0]
            elif org_obs and latest_org and org_obs[-1]["evidence_date"] >= latest_org:
                status, evidence = CURRENT, org_obs[-1]
            else:
                status, evidence = OBSERVED, observed[-1] if observed else None
            row["status"] = status
            row["status_date"] = evidence["evidence_date"] if evidence else ""
            row["status_evidence"] = (f"{evidence['source']} ({evidence['scope']})"
                                      + (f": {evidence['detail']}" if evidence["detail"] else "")
                                      if evidence else "")

    def counts(self):
        statuses = {}
        for row in self.subscribers.values():
            statuses[row["status"]] = statuses.get(row["status"], 0) + 1
        types = {}
        for event in self.events.values():
            types[event["event_type"]] = types.get(event["event_type"], 0) + 1
        return {"accounts": len(self.subscribers), "events": len(self.events),
                "historical_contacts": len(self.contacts), "status": statuses,
                "event_types": types}

    def archived_email(self, username, email, user_id):
        """True when this exact account (by ArcGIS user ID) and email are in the register."""
        if not user_id:
            return False
        for row in self.find_accounts(username):
            if row["user_id"] != user_id:
                continue
            emails = {fold(row["email"])} | {fold(e) for e in row["previous_emails"].split(";")}
            if email and fold(email) in emails:
                return True
        return False


# --- stage-sources -----------------------------------------------------------------------

def stage_sources(root, paths):
    """Copy files into <root>/sources, verify both hashes, record them. Originals untouched."""
    sources = ensure_outside_git(root) / "sources"
    sources.mkdir(parents=True, exist_ok=True)
    manifest_path = sources / "sources_manifest.csv"
    manifest = {r["file"]: r for r in read_rows(manifest_path)}
    for original in map(Path, paths):
        if not original.is_file():
            raise RegisterError(f"Not a file: {original}")
        name = original.name
        if original.name == "users.csv" and original.parent.name.startswith("community_logins_"):
            name = f"{original.parent.name}_users.csv"
        target = sources / name
        digest = sha256(original)
        if name in manifest and manifest[name]["sha256"] != digest:
            raise RegisterError(f"{name} is already staged with different content; not replaced.")
        if not target.exists():
            shutil.copy2(original, target)
        if sha256(target) != digest:
            raise RegisterError(f"Copy of {name} does not match its original.")
        manifest[name] = {"file": name, "original_path": str(original), "sha256": digest,
                          "bytes": original.stat().st_size,
                          "staged_utc": manifest.get(name, {}).get("staged_utc") or iso_now(),
                          "verified": "yes"}
        print(f"Staged and verified: {name}")
    write_rows_atomic(manifest_path, sorted(manifest.values(), key=lambda r: r["file"]), SOURCE_FIELDS)


def verified_sources(root):
    sources = Path(root) / "sources"
    staged = []
    for row in read_rows(sources / "sources_manifest.csv"):
        path = sources / row["file"]
        if not path.exists() or sha256(path) != row["sha256"]:
            raise RegisterError(f"Staged file {row['file']} is missing or changed; restage it.")
        staged.append(path)
    return staged


# --- import-history ----------------------------------------------------------------------

def _hist_time(value):
    """Historical spreadsheet time: kept as written, timezone unknown."""
    text = clean(value)
    return text.replace("T", " ")[:19] if text else ""


def import_legacy_snapshot(reg, path, spec, sightings):
    import pandas as pd

    frame = pd.read_excel(path, sheet_name=spec["sheet"], dtype=object)
    date, source = spec["date"], path.name
    seen = set()
    deletions = 0
    for record in frame.to_dict("records"):
        username = clean(record.get("username"))
        if not username or fold(username) in seen:
            continue
        seen.add(fold(username))
        row = reg.observe(
            username, source=source, scope=LEGACY_SCOPE, evidence_date=date,
            precision="date_from_filename", created=_hist_time(record.get("created_at")),
            created_tz="unknown", email=record.get("email"),
            last_login=_hist_time(record.get("last_login")), last_login_tz="unknown",
            login_status="" if clean(record.get("last_login")) else "unknown")
        sightings.setdefault(source, set()).add(row["account_key"])
        action = clean(record.get("action"))
        if spec["deletions"] and action.startswith("deleted"):
            reg.add_event(row["account_key"], "deleted", date, "date_from_filename", source,
                          LEGACY_SCOPE, detail=f"old script result: {action}")
            deletions += 1
        if clean(record.get("error")):
            reg.add_event(row["account_key"], "lookup_error", date, "date_from_filename", source,
                          LEGACY_SCOPE, detail=clean(record.get("error")))
    contacts = 0
    if spec.get("contacts_sheet"):
        emails = pd.read_excel(path, sheet_name=spec["contacts_sheet"], header=None, dtype=object)[0]
        for email in emails:
            email = clean(email)
            if not email:
                continue
            contacts += 1
            for key in reg.add_contact(email, f"{source}#{spec['contacts_sheet']}", date,
                                       detail="email-only list, probably the input of a "
                                              "list-based deletion run (no output saved)"):
                reg.add_event(key, "listed_for_inactive_cleanup", date, "date_from_filename",
                              f"{source}#{spec['contacts_sheet']}", LEGACY_SCOPE)
    return {"accounts": len(seen), "deletions": deletions, "contacts": contacts}


def import_org_report(reg, path, date, sightings):
    rows = read_rows(path)
    for record in rows:
        row = reg.observe(
            record["username"], source=path.name, scope=ORG_SCOPE, evidence_date=date,
            precision="exact_utc_snapshot", created=record.get("created_utc", ""), created_tz="UTC",
            full_name=record.get("full_name"), email=record.get("email"),
            last_login=record.get("last_login_utc", ""), last_login_tz="UTC",
            login_status=record.get("login_status", ""), org_id=record.get("org_id", ""),
            enabled_state={"True": "disabled", "False": "enabled"}.get(record.get("disabled", ""), ""),
            role=record.get("role", ""))
        sightings.setdefault(path.name, set()).add(row["account_key"])
    return {"accounts": len(rows)}


def import_role_table(reg, path, date, sightings):
    rows = read_rows(path)
    for record in rows:
        if not clean(record.get("username")):
            continue
        row = reg.observe(record["username"], source=path.name, scope="FAO role table",
                          evidence_date=date, precision="date_from_filename",
                          full_name=record.get("fullName"), email=record.get("email"))
        sightings.setdefault(path.name, set()).add(row["account_key"])
    return {"accounts": len(rows)}


def import_microdata_revocation(reg, path, spec):
    """Access-history evidence only: never a grant decision, never an account sighting."""
    rows = read_rows(path)
    for record in rows:
        detail = (f"microdata group: {clean(record.get('action'))}; member_type "
                  f"{clean(record.get('member_type'))}; joined {clean(record.get('joined_at'))}")
        accounts = reg.find_accounts(record.get("username"))
        if len(accounts) == 1:
            reg.add_event(accounts[0]["account_key"], "microdata_group_revocation_run",
                          spec["date"], "date_from_filename", path.name,
                          "FAO microdata group", detail=detail)
        else:
            reg.add_contact(record.get("email"), path.name, spec["date"],
                            username=clean(record.get("username")),
                            full_name=clean(record.get("full_name")), detail=detail)
    return {"rows": len(rows)}


def import_history(root):
    reg = Register.load(root)
    staged = verified_sources(root)
    if not staged:
        raise RegisterError("No staged sources. Run stage-sources first.")
    sightings, results, snapshots = {}, {}, []
    order = []
    for path in staged:
        spec = HISTORICAL_SOURCES.get(path.name)
        org = ORG_REPORT_PATTERN.match(path.name)
        role = ROLE_TABLE_PATTERN.match(path.name)
        if spec:
            order.append((spec["date"], 0 if spec["kind"] == "legacy_snapshot" else 2, path, spec))
        elif org:
            day = org.group(1)
            order.append((f"{day[:4]}-{day[4:6]}-{day[6:]}", 1, path, {"kind": "org_report"}))
        elif role:
            day = role.group(1)
            order.append((f"{day[:4]}-{day[4:6]}-{day[6:]}", 1, path, {"kind": "role_table"}))
        else:
            print(f"Skipped unrecognised staged file: {path.name}")
    for date, _, path, spec in sorted(order, key=lambda x: (x[0], x[1], x[2].name)):
        if spec["kind"] == "legacy_snapshot":
            results[path.name] = import_legacy_snapshot(reg, path, spec, sightings)
            if spec["absence"]:
                snapshots.append((date, LEGACY_SCOPE, path.name))
        elif spec["kind"] == "org_report":
            results[path.name] = import_org_report(reg, path, date, sightings)
            snapshots.append((date, ORG_SCOPE, path.name))
            reg.info["latest_organization_snapshot"] = max(
                reg.info.get("latest_organization_snapshot", ""), date)
        elif spec["kind"] == "role_table":
            results[path.name] = import_role_table(reg, path, date, sightings)
    # Absence: seen in one snapshot, missing from the next of the same or wider scope.
    absent_total = 0
    for (d1, s1, f1), (d2, s2, f2) in zip(snapshots, snapshots[1:]):
        missing = sightings.get(f1, set()) - sightings.get(f2, set())
        for key in missing:
            reg.add_event(key, "not_observed", d2, "date_from_filename" if s2 == LEGACY_SCOPE
                          else "exact_utc_snapshot", f2, s2,
                          detail=f"seen in {f1}, absent from {f2}")
        absent_total += len(missing)
    # Microdata revocation last, so it can match accounts from every snapshot.
    for date, _, path, spec in order:
        if spec["kind"] == "microdata_revocation":
            results[path.name] = import_microdata_revocation(reg, path, spec)
    reg.info["history_import"] = {"import_utc": reg.import_utc, "results": results,
                                  "not_observed_events_this_import": absent_total}
    reg.save()
    return reg, results


# --- inventory (live, read-only on AGOL) -------------------------------------------------

def profile_fields(user):
    get = user.get if hasattr(user, "get") else lambda k, d=None: getattr(user, k, d)
    return {k: get(k, None) for k in ("id", "username", "fullName", "email", "created",
                                      "lastLogin", "disabled", "role", "orgId", "privileges")}


def connect_verified(stored_credentials=True, expected_admin=EXPECTED_ADMIN):
    """DIEM Community connection as the expected admin, or a stop."""
    gis, auth_mode = rcl.connect(stored_credentials=stored_credentials)
    if gis.properties.get("id") != rcl.COMMUNITY_ORG_ID:
        raise RegisterError("Signed in, but not to the DIEM Community organization. Stopped.")
    me = gis.users.me
    if me is None or fold(me.username) != fold(expected_admin):
        raise RegisterError("The signed-in account is not the expected DIEM Community admin "
                            f"({expected_admin}). Stopped; nothing was changed.")
    if fold(getattr(me, "role", "")) != "org_admin":
        raise RegisterError("The signed-in account is not an organization administrator. Stopped.")
    return gis, auth_mode


def take_inventory(gis, now=None):
    """Every current organization member's profile. Stops on an incomplete directory."""
    now = now or utc_now()
    usernames = rcl.organization_members(gis)
    profiles, failures = {}, []
    for index, username in enumerate(usernames, 1):
        try:
            user = gis.users.get(username)
            if user is None:
                raise LookupError
            profiles[username] = profile_fields(user)
        except Exception:
            failures.append(username)
        if index % 250 == 0:
            print(f"Read {index}/{len(usernames)} profiles")
    return usernames, profiles, failures


def merge_inventory(reg, gis, profiles, failures, now, inventory_dir):
    """Merge a complete live inventory; confirm departures account by account."""
    date = now.isoformat(timespec="seconds")
    source = f"live inventory {inventory_dir.name}"
    reg.recompute_status()
    for username, p in profiles.items():
        state, login = rcl.login_state(p.get("lastLogin"), now)
        created = rcl.timestamp(p.get("created"))
        reg.observe(username, source=source, scope=ORG_SCOPE, evidence_date=date,
                    precision="exact_utc_snapshot", created=rcl.iso(created), created_tz="UTC",
                    full_name=p.get("fullName"), email=p.get("email"),
                    last_login=rcl.iso(login), last_login_tz="UTC", login_status=state,
                    user_id=clean(p.get("id")), org_id=clean(p.get("orgId")),
                    enabled_state="disabled" if p.get("disabled") else "enabled",
                    role=clean(p.get("role")))
    present = {fold(u) for u in profiles} | {fold(u) for u in failures}
    confirmed = unresolved = 0
    for row in list(reg.subscribers.values()):
        if row["status"] in (DELETED, DEPARTED) or fold(row["username"]) in present:
            continue
        try:
            user = gis.users.get(row["username"])
        except Exception:
            user = "error"
        if user is None:
            reg.add_event(row["account_key"], "departed", date, "confirmed_by_lookup", source,
                          ORG_SCOPE, detail="account not found in ArcGIS; departure date unknown "
                                            f"(after last observation {row['last_observed']})")
            confirmed += 1
        else:
            unresolved += 1
    reg.info["latest_organization_snapshot"] = date
    reg.info["last_inventory"] = {"utc": date, "members": len(profiles),
                                  "profile_failures": len(failures),
                                  "departures_confirmed": confirmed,
                                  "absent_but_still_existing": unresolved}
    return confirmed, unresolved


def write_inventory(root, now, profiles, failures):
    out = ensure_outside_git(root) / "inventories" / now.strftime("inventory_%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True, exist_ok=False)
    rows = []
    for username, p in sorted(profiles.items(), key=lambda kv: kv[0].casefold()):
        state, login = rcl.login_state(p.get("lastLogin"), now)
        rows.append({"username": username, "user_id": clean(p.get("id")),
                     "full_name": clean(p.get("fullName")), "email": clean(p.get("email")),
                     "org_id": clean(p.get("orgId")), "role": clean(p.get("role")),
                     "disabled": bool(p.get("disabled")),
                     "created_utc": rcl.iso(rcl.timestamp(p.get("created"))),
                     "last_login_utc": rcl.iso(login), "login_status": state,
                     "lookup_status": "ok"})
    rows += [{"username": u, "lookup_status": "profile unavailable"} for u in failures]
    fields = ["username", "user_id", "full_name", "email", "org_id", "role", "disabled",
              "created_utc", "last_login_utc", "login_status", "lookup_status"]
    write_rows_atomic(out / "users.csv", rows, fields)
    return out


def recent_inventory(root, max_age_hours=24):
    """The latest complete saved inventory, if younger than max_age_hours; else None.

    Same return shape as run_inventory. Only for planning: deletion always rereads
    each account live, so a recent scan is enough to build the list."""
    folders = sorted((Path(root) / "inventories").glob("inventory_*Z"))
    if not folders:
        return None
    folder = folders[-1]
    taken = datetime.strptime(folder.name, "inventory_%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    if (utc_now() - taken).total_seconds() > max_age_hours * 3600:
        return None
    rows = read_rows(folder / "users.csv")
    if not rows or any(r["lookup_status"] != "ok" for r in rows):
        return None

    def ms(text):
        value = parse_time(text)
        return int(value.timestamp() * 1000) if value else None

    profiles = {r["username"]: {
        "id": r["user_id"], "username": r["username"], "fullName": r["full_name"],
        "email": r["email"], "orgId": r["org_id"], "role": r["role"],
        "disabled": r["disabled"] == "True", "privileges": [], "created": ms(r["created_utc"]),
        "lastLogin": -1 if r["login_status"] == "No recorded login" else ms(r["last_login_utc"]),
    } for r in rows}
    print(f"Using inventory {folder.name} ({len(profiles)} members); deletion rechecks each account live.")
    return Register.load(root), profiles, [], taken


def run_inventory(root, gis):
    """Fresh inventory written to disk and merged into the register. Returns (reg, profiles, now)."""
    reg = Register.load(root)
    now = utc_now()
    usernames, profiles, failures = take_inventory(gis, now)
    out = write_inventory(root, now, profiles, failures)
    confirmed, unresolved = merge_inventory(reg, gis, profiles, failures, now, out)
    reg.save()
    print(f"Inventory {out.name}: {len(profiles)} members, {len(failures)} profile failures, "
          f"{confirmed} departures confirmed, {unresolved} absent accounts still existing.")
    return reg, profiles, failures, now


# --- CLI ---------------------------------------------------------------------------------

def print_summary(reg):
    print(json.dumps(reg.counts(), indent=2))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--register-dir", type=Path,
                        default=Path(os.environ.get("DIEM_COMMUNITY_REGISTER", DEFAULT_REGISTER_DIR)))
    sub = parser.add_subparsers(dest="command", required=True)
    stage = sub.add_parser("stage-sources")
    stage.add_argument("files", nargs="+", type=Path)
    sub.add_parser("import-history")
    sub.add_parser("inventory")
    sub.add_parser("summary")
    args = parser.parse_args(argv)
    root = args.register_dir
    if args.command == "stage-sources":
        stage_sources(root, args.files)
    elif args.command == "import-history":
        reg, results = import_history(root)
        print(json.dumps(results, indent=2))
        print_summary(reg)
    elif args.command == "inventory":
        gis, _ = connect_verified()
        reg, *_ = run_inventory(root, gis)
        print_summary(reg)
        print("No accounts were changed.")
    else:
        print_summary(Register.load(root))


if __name__ == "__main__":
    try:
        main()
    except (RegisterError, rcl.ReportError) as error:
        print(f"Stopped: {error}")
        raise SystemExit(1)
