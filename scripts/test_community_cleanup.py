"""Offline tests for community_register.py and community_cleanup.py (no AGOL, no credentials).

Run:  python -m unittest discover -s scripts -p test_community_cleanup.py
"""

import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import community_cleanup as cc
cc._pause = lambda seconds: None  # noqa: E402
import community_register as cr  # noqa: E402

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
GRANTS_LOG = "# Restricted microdata grants log\n\nIntro.\n\n## Log\n\n- `granted_user`, V3 test grant.\n"


def ms(year, month, day):
    return int(datetime(year, month, day, tzinfo=timezone.utc).timestamp() * 1000)


class FakeUser(dict):
    def __init__(self, store, owns=False, delete_ok=True, **fields):
        super().__init__(fields)
        self._store, self._owns, self._delete_ok = store, owns, delete_ok
        self.username = fields["username"]
        self.role = fields.get("role", "org_user")
        self.folders = []

    def items(self, folder=None, max_items=1):
        return (i for i in [])  # like arcgis 2.4: a generator, always truthy; must not be used

    def delete(self, reassign_to=None):
        owns_group = self.username in self._gis.groups.owners
        if (self._owns or owns_group) and reassign_to is None:
            raise RuntimeError("must not own items")  # like ArcGIS
        if self._delete_ok:
            self.reassigned_to = reassign_to
            self._store.pop(self.username.casefold(), None)
            return True
        raise RuntimeError("refused")


class FakeUsers:
    def __init__(self, store, me):
        self.store, self.me, self.lookups = store, me, 0

    def get(self, username):
        self.lookups += 1
        return self.store.get(username.casefold())


class FakeGroups:
    def __init__(self, owners=()):
        self.owners = set(owners)
        self.deleted = []

    def get(self, group_id):
        groups = self

        class Group:
            def delete(self):
                owner = group_id.split("-", 1)[1]
                groups.owners.discard(owner)
                groups.deleted.append(group_id)
                return True
        return Group()

    def search(self, query, max_groups=1):
        return ["g"] if query.split(":", 1)[1] in self.owners else []


class FakeConnection:
    """Answers the sharing REST calls used by ownership_exclusion."""

    def __init__(self, gis):
        self.gis = gis

    def get(self, url, params):
        path = url.split("/sharing/rest/", 1)[1]
        if path.startswith("content/users/"):
            parts = path.split("/")
            user = self.gis.store.get(parts[2].casefold())
            owns = bool(user and user._owns)
            if len(parts) == 3:  # root: content in a folder, like a real account
                return {"items": [], "total": 0, "nextStart": -1,
                        "folders": [{"id": "f1", "title": "Data"}] if owns else []}
            return {"items": [{"id": f"item-{parts[2]}"}] if owns else [], "total": int(owns),
                    "nextStart": -1}
        if path == "community/groups":
            owner = params["q"].split(":", 1)[1].strip('"')
            owned = owner in self.gis.groups.owners
            return {"total": int(owned), "results": [{"id": f"group-{owner}"}] if owned else [],
                    "nextStart": -1}
        return {"error": {"code": 400}}


class FakeGis:
    url = "https://hqfao-hub.maps.arcgis.com"

    def __init__(self, users, me="Andrea.Amparore_hqfaohub", group_owners=()):
        self.store = {}
        for fields in users:
            fields = dict(fields)
            owns = fields.pop("_owns", False)
            self.store[fields["username"].casefold()] = FakeUser(self.store, owns=owns, **fields)
        me_user = self.store.get(me.casefold()) or FakeUser({}, username=me, role="org_admin")
        self.users = FakeUsers(self.store, me_user)
        self.groups = FakeGroups(group_owners)
        self._con = FakeConnection(self)
        self.deleted_items = []
        for user in self.store.values():
            user._gis = self
        gis = self

        class Content:
            def get(self, item_id):
                owner = gis.store.get(item_id.split("-", 1)[1].casefold())

                class Item:
                    protected = True

                    def protect(self, enable=True):
                        self.protected = enable

                    def delete(self, permanent=False):
                        assert permanent and not self.protected
                        owner._owns = False
                        gis.deleted_items.append(item_id)
                        return True
                return Item() if owner else None
        self.content = Content()
        self.properties = {"id": "D5aXW6TZFpeM2wke"}


def profile(username, last_login, created=ms(2020, 1, 1), email=None, **extra):
    return dict(id=f"id-{username}", username=username, fullName=f"Name {username}",
                email=email if email is not None else f"{username}@example.org",
                created=created, lastLogin=last_login, disabled=False, role="org_user",
                orgId="D5aXW6TZFpeM2wke", privileges=[], **extra)


class FakeOps:
    """Records operations entries and how many accounts existed when each was written."""

    def __init__(self, gis=None, fail=False):
        self.entries, self.gis, self.fail = [], gis, fail

    def append(self, action, details):
        if self.fail:
            raise cc.CleanupError("push rejected")
        assert cc._no_personal_data(details), details
        size = len(self.gis.store) if self.gis else None
        self.entries.append((action, details, size))


class Workspace:
    """Temporary register folder with a keep list and a grants log."""

    def __init__(self, keep=("keepme",), grants_text=None):
        grants_text = grants_text or GRANTS_LOG
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "keep_list.csv").write_text(
            "account,reason\n" + "".join(f"{k},test\n" for k in keep), encoding="utf-8")
        self.ops = FakeOps()
        self.grants = self.root / "grants_log.md"
        self.grants.write_text(grants_text, encoding="utf-8")

    def inventory_stub(self, profiles):
        def run(root, gis, departed_archive=""):
            reg = cr.Register.load(root)
            out = Path(root) / "inventories" / "test"
            out.mkdir(parents=True, exist_ok=True)
            cr.merge_inventory(reg, gis, profiles, [], NOW, out)
            reg.save()
            return reg, profiles, [], NOW
        return run


class EligibilityTests(unittest.TestCase):
    def test_recorded_login_cutoff_is_exclusive(self):
        cutoff = cc.rcl.months_ago(NOW, 24)
        at_cutoff = profile("a", int(cutoff.timestamp() * 1000))
        before = profile("b", int(cutoff.timestamp() * 1000) - 1000)
        self.assertIsNone(cc.eligibility(at_cutoff, NOW, 24, 6)[0])
        self.assertEqual(cc.eligibility(before, NOW, 24, 6)[0], "inactive")

    def test_never_signed_in_uses_creation_age(self):
        self.assertEqual(cc.eligibility(profile("n", -1, ms(2026, 1, 1)), NOW, 24, 6)[0],
                         "never_signed_in")
        self.assertIsNone(cc.eligibility(profile("n", -1, ms(2026, 11, 1)), NOW, 24, 6)[0])

    def test_unknown_and_missing_dates_are_never_eligible(self):
        for value in (None, 0, "garbage", ms(2030, 1, 1)):
            rule, reason = cc.eligibility(profile("u", value), NOW, 1, 1)
            self.assertIsNone(rule)
            self.assertIn("unknown", reason)
        self.assertIsNone(cc.eligibility(profile("u", -1, created=None), NOW, 1, 1)[0])


class RegisterTests(unittest.TestCase):
    def test_email_change_keeps_previous_address(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = cr.Register(tmp)
            common = dict(source="s", scope=cr.ORG_SCOPE, precision="exact", created="2024-01-01T00:00:00+00:00",
                          created_tz="UTC")
            reg.observe("Ann", evidence_date="2025-01-01", email="old@x.org", **common)
            reg.observe("ann", evidence_date="2026-01-01", email="new@x.org", **common)
            reg.save()
            row = cr.Register.load(tmp).find_accounts("ANN")[0]
            self.assertEqual(row["email"], "new@x.org")
            self.assertEqual(row["previous_emails"], "old@x.org")
            changes = [e for e in reg.events.values() if e["event_type"] == "email_changed"]
            self.assertEqual((changes[0]["previous_value"], changes[0]["new_value"]),
                             ("old@x.org", "new@x.org"))
            self.assertFalse(reg.archived_email("ann", "OLD@x.org", ""))  # no ID: never archived
            reg.observe("ann", evidence_date="2026-02-01", user_id="id-ann", **common)
            self.assertTrue(reg.archived_email("ann", "OLD@x.org", "id-ann"))
            self.assertFalse(reg.archived_email("ann", "OLD@x.org", "id-other"))

    def test_reused_username_is_a_different_account(self):
        reg = cr.Register("unused")
        a = reg.resolve("reuse", "2021-01-01T00:00:00")
        b = reg.resolve("reuse", "2025-06-01T00:00:00+00:00")
        same = reg.resolve("reuse", "2021-01-01T20:00:00+00:00")  # unknown-timezone tolerance
        self.assertNotEqual(a["account_key"], b["account_key"])
        self.assertIs(same, a)

    def test_live_inventory_confirms_departures_by_lookup(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = cr.Register(tmp)
            reg.observe("leaver", source="old", scope=cr.LEGACY_SCOPE, evidence_date="2025-10-03",
                        precision="date_from_filename", email="l@x.org")
            reg.observe("stillthere", source="old", scope=cr.LEGACY_SCOPE, evidence_date="2025-10-03",
                        precision="date_from_filename", email="s@x.org")
            reg.recompute_status()
            gis = FakeGis([profile("stillthere", ms(2026, 1, 1)), profile("elsewhere", 1)])
            profiles = {"stillthere": dict(gis.store["stillthere"])}
            reg.observe("elsewhere", source="old", scope=cr.LEGACY_SCOPE, evidence_date="2025-10-03",
                        precision="date_from_filename", email="e@x.org")
            confirmed, unresolved = cr.merge_inventory(reg, gis, profiles, [], NOW, Path(tmp) / "inv")
            reg.recompute_status()
            self.assertEqual((confirmed, unresolved), (1, 1))
            self.assertEqual(reg.find_accounts("leaver")[0]["status"], cr.DEPARTED)
            self.assertEqual(reg.find_accounts("leaver")[0]["email"], "l@x.org")
            self.assertEqual(reg.find_accounts("stillthere")[0]["status"], cr.CURRENT)

    def test_history_import_is_repeatable(self):
        try:
            import pandas as pd
        except ImportError:
            self.skipTest("pandas not available")
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            src.mkdir()
            cols = ["username", "email", "created_at", "last_login", "inactive_candidate", "action", "error"]
            first = pd.DataFrame([["a", "a@x.org", "2022-01-01 10:00:00", "2022-02-01", True, "kept", None],
                                  ["b", "b@x.org", "2022-01-01 10:00:00", "2022-02-01", True,
                                   "deleted (last activity before 2023-01-01)", None]], columns=cols)
            second = pd.DataFrame([["a", "a@x.org", "2022-01-01 10:00:00", "2022-02-01", False, "kept", None]],
                                  columns=cols)
            first.to_excel(src / "arcgis_users_20251003.xlsx", sheet_name="users", index=False)
            second.to_excel(src / "arcgis_users_20251113.xlsx", sheet_name="users", index=False)
            root = Path(tmp) / "reg"
            cr.stage_sources(root, sorted(src.iterdir()))
            reg1, _ = cr.import_history(root)
            reg2, _ = cr.import_history(root)
            self.assertEqual(len(reg1.events), len(reg2.events))
            self.assertEqual(reg2.find_accounts("b")[0]["status"], cr.DELETED)
            self.assertEqual(reg2.find_accounts("b")[0]["email"], "b@x.org")
            self.assertEqual(reg2.find_accounts("a")[0]["status"], cr.OBSERVED)
            # A changed staged file is refused, never silently re-imported.
            (root / "sources" / "arcgis_users_20251003.xlsx").write_bytes(b"changed")
            with self.assertRaises(cr.RegisterError):
                cr.import_history(root)


class PlanApplyTests(unittest.TestCase):
    def setUp(self):
        self.ws = Workspace()
        self.users = [
            profile("old1", ms(2022, 1, 1)),
            profile("old2", ms(2022, 6, 1)),
            profile("recent", ms(2026, 11, 1)),
            profile("never_old", -1, ms(2025, 1, 1)),
            profile("never_new", -1, ms(2026, 12, 1)),
            profile("unknown", None),
            profile("keepme", ms(2021, 1, 1)),
            profile("granted_user", ms(2021, 1, 1)),
            dict(profile("owner", ms(2021, 1, 1)), _owns=True),
            profile("groupowner", ms(2021, 1, 1)),
            dict(profile("admin", ms(2021, 1, 1)), role="org_admin"),
            profile("noemail", ms(2021, 1, 1), email=""),
            profile("Andrea.Amparore_hqfaohub", ms(2021, 1, 1)),
        ]
        self.gis = FakeGis(self.users, group_owners=["groupowner"])

    def tearDown(self):
        self.ws.tmp.cleanup()

    def make_plan(self, batch=50):
        profiles = {u["username"]: {k: v for k, v in u.items() if k != "_owns"} for u in self.users}
        return cc.plan(self.ws.root, self.gis, 24, 6, batch, self.ws.grants, pull=False, ops=self.ws.ops,
                       inventory=self.ws.inventory_stub(profiles))

    def test_plan_selects_only_eligible_unprotected_accounts(self):
        out, info = self.make_plan()
        manifest = {r["username"] for r in cr.read_rows(out / "manifest.csv")}
        self.assertEqual(manifest, {"old1", "old2", "never_old", "owner", "groupowner"})
        owns = {r["username"]: r["owns"] for r in cr.read_rows(out / "manifest.csv")}
        self.assertEqual((owns["owner"], owns["groupowner"], owns["old1"]), ("content", "group", ""))
        excluded = {r["username"]: r["excluded_because"] for r in cr.read_rows(out / "excluded.csv")}
        self.assertEqual(excluded["keepme"], "keep list: test")
        self.assertEqual(excluded["granted_user"], "named in the microdata grants log")
        self.assertNotIn("owner", excluded)  # owning content is flagged, not protected
        self.assertEqual(excluded["admin"], "administrator")
        self.assertEqual(excluded["noemail"], "no email to archive")
        self.assertEqual(excluded["Andrea.Amparore_hqfaohub"], "signed-in administrator")
        self.assertIn("unknown", excluded["unknown"])
        self.assertEqual(info["manifest_sha256"], cr.sha256(out / "manifest.csv"))
        self.assertEqual(info["approval_sha256"], cc.approval_digest(out / "manifest.csv", info))

    def test_one_plan_runs_in_chunks(self):
        out, info = self.make_plan(batch=1)
        self.assertEqual((info["accounts"], info["per_run"], info["runs"]), (5, 1, 5))
        first = cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False,
                         ops=self.ws.ops, now=NOW)
        self.assertEqual((first["deleted"], first["remaining"]), (1, 4))
        second = cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False,
                          ops=self.ws.ops, now=NOW)  # no pause between runs
        self.assertEqual((second["deleted"], second["remaining"]), (1, 3))
        with self.assertRaises(cc.CleanupError):
            self.make_plan(batch=cc.MAX_PER_RUN + 1)

    def test_per_run_is_capped_by_community_size(self):
        self.assertEqual(cc.per_run_limit(500), 100)
        self.assertEqual(cc.per_run_limit(2654), 238)
        self.assertEqual(cc.per_run_limit(10000), cc.MAX_PER_RUN)

    def test_review_table_lists_accounts_and_protected(self):
        try:
            from openpyxl import load_workbook
        except ImportError:
            self.skipTest("openpyxl not available")
        out, info = self.make_plan()
        book = load_workbook(out / "review.xlsx")
        self.assertEqual(book.sheetnames, ["Summary", "To delete", "Protected"])
        rows = list(book["To delete"].iter_rows(values_only=True))
        self.assertEqual(rows[0][:3], ("#", "fao_email", "username"))
        self.assertEqual(sorted(r[2] for r in rows[1:]), ["groupowner", "never_old", "old1", "old2", "owner"])
        self.assertEqual({r[1] for r in rows[1:]}, {"no"})
        self.assertTrue(cc.is_fao_email("A.B@FAO.org"))
        self.assertTrue(cc.is_fao_email("x@field.fao.org"))
        self.assertFalse(cc.is_fao_email("x@notfao.org"))
        self.assertFalse(cc.is_fao_email("fao.org@gmail.com"))
        self.assertEqual(book["Protected"].max_row - 1, info["excluded"])

    def test_missing_grants_log_or_keep_list_stops(self):
        self.ws.grants.unlink()
        with self.assertRaises(cc.CleanupError):
            self.make_plan()
        self.ws.grants.write_text("x", encoding="utf-8")
        (self.ws.root / "keep_list.csv").unlink()
        with self.assertRaises(cc.CleanupError):
            self.make_plan()

    def test_apply_deletes_and_records_in_register(self):
        out, info = self.make_plan()
        owner, groupowner = self.gis.store["owner"], self.gis.store["groupowner"]
        counts = cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)
        self.assertEqual(counts, {"deleted": 5, "skipped": 0, "failed": 0, "remaining": 0})
        self.assertIsNone(owner.reassigned_to)       # content not kept
        self.assertEqual(self.gis.deleted_items, ["item-owner"])
        self.assertEqual(self.gis.groups.deleted, ["group-groupowner"])
        events = [e for e in cr.Register.load(self.ws.root).events.values()
                  if e["event_type"] == "deleted" and "deleted" in e["detail"] and "items" in e["detail"]]
        self.assertEqual(len(events), 2)
        reg = cr.Register.load(self.ws.root)
        row = reg.find_accounts("old1")[0]
        self.assertEqual(row["status"], cr.DELETED)
        self.assertEqual(row["email"], "old1@example.org")
        # Rerun is a no-op.
        again = cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)
        self.assertEqual(again, {"deleted": 0, "skipped": 0, "failed": 0, "remaining": 0})

    def test_apply_refuses_altered_manifest(self):
        out, info = self.make_plan()
        with (out / "manifest.csv").open("a", encoding="utf-8") as handle:
            handle.write("recent,id-recent,x,recent@example.org,,,,inactive,added\n")
        with self.assertRaises(cc.CleanupError):
            cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)
        self.assertIn("recent", self.gis.store)

    def test_apply_refuses_other_identity(self):
        out, info = self.make_plan()
        other = FakeGis(self.users, me="someone_else")
        with self.assertRaises(cc.CleanupError):
            cc.apply(out, info["approval_sha256"], other, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)

    def test_apply_skips_account_that_signed_in_since_plan(self):
        out, info = self.make_plan()
        self.gis.store["old1"]["lastLogin"] = ms(2026, 12, 13)
        counts = cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)
        self.assertEqual(counts["skipped"], 1)
        self.assertIn("old1", self.gis.store)

    def test_interrupted_run_is_resolved_by_lookup(self):
        out, info = self.make_plan()
        log = out / "results.jsonl"
        log.write_text(json.dumps({"username": "old1", "outcome": "intent", "utc": "x"}) + "\n",
                       encoding="utf-8")
        # old1 still exists: ambiguous, stop.
        with self.assertRaises(cc.CleanupError):
            cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)
        # old1 is gone: recorded as deleted, run continues.
        self.gis.store.pop("old1")
        counts = cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)
        self.assertEqual(counts["deleted"], 4)
        self.assertEqual(cr.Register.load(self.ws.root).find_accounts("old1")[0]["status"], cr.DELETED)

    def test_failed_delete_is_recorded_not_hidden(self):
        out, info = self.make_plan()
        self.gis.store["old2"]._delete_ok = False
        counts = cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)
        self.assertEqual(counts["failed"], 1)
        self.assertNotEqual(cr.Register.load(self.ws.root).find_accounts("old2")[0]["status"], cr.DELETED)
        # Later gone (e.g. deleted once AGOL caught up): the next run records it as deleted.
        self.gis.store.pop("old2")
        counts = cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False,
                          ops=self.ws.ops, now=NOW, min_wait_minutes=0)
        self.assertEqual(cr.Register.load(self.ws.root).find_accounts("old2")[0]["status"], cr.DELETED)

    def test_delete_is_retried_until_agol_catches_up(self):
        out, info = self.make_plan()
        user = self.gis.store["old2"]
        calls = []
        real = type(user).delete

        def flaky(self_, reassign_to=None):
            calls.append(1)
            if len(calls) < 3:
                return False
            return real(self_, reassign_to)
        user.delete = flaky.__get__(user)
        counts = cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)
        self.assertEqual(counts["failed"], 0)
        self.assertEqual(len(calls), 3)


class ReviewFindingTests(unittest.TestCase):
    """Reproductions of the 2026-12-14 Codex review findings."""

    def setUp(self):
        self.ws = Workspace()
        self.users = [profile("old1", ms(2022, 1, 1)), profile("mid", ms(2026, 6, 1)),
                      dict(profile("noid", ms(2022, 1, 1)), id="")]
        self.gis = FakeGis(self.users)

    def tearDown(self):
        self.ws.tmp.cleanup()

    def make_plan(self):
        profiles = {u["username"]: dict(u) for u in self.users}
        return cc.plan(self.ws.root, self.gis, 24, 6, 50, self.ws.grants, pull=False, ops=self.ws.ops,
                       inventory=self.ws.inventory_stub(profiles))

    def apply(self, out, digest):
        return cc.apply(out, digest, self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW)

    def test_1_changed_thresholds_invalidate_the_approval(self):
        out, info = self.make_plan()
        tampered = dict(info, login_months=1)
        (out / "plan_info.json").write_text(json.dumps(tampered), encoding="utf-8")
        with self.assertRaises(cc.CleanupError):
            self.apply(out, info["approval_sha256"])
        self.assertIn("mid", self.gis.store)
        self.assertIn("old1", self.gis.store)

    def test_2_missing_id_is_never_planned(self):
        out, _ = self.make_plan()
        excluded = {r["username"]: r["excluded_because"] for r in cr.read_rows(out / "excluded.csv")}
        self.assertEqual(excluded["noid"], "no stable account ID")

    def test_2_replacement_account_is_not_deleted(self):
        out, info = self.make_plan()
        self.gis.store["old1"]["created"] = ms(2026, 1, 1)   # same username, new incarnation
        self.gis.store["old1"]["lastLogin"] = -1
        counts = self.apply(out, info["approval_sha256"])
        self.assertEqual(counts["deleted"], 0)
        self.assertIn("old1", self.gis.store)

    def test_2_changed_id_is_not_deleted(self):
        out, info = self.make_plan()
        self.gis.store["old1"]["id"] = "id-new"
        self.assertEqual(self.apply(out, info["approval_sha256"])["deleted"], 0)

    def test_3_empty_or_malformed_grants_log_stops(self):
        for text in ("", "# Restricted microdata grants log\n\n## Log\n\n", "random notes\n- `x`\n"):
            self.ws.grants.write_text(text, encoding="utf-8")
            with self.assertRaises(cc.CleanupError):
                self.make_plan()
        self.assertIn("old1", self.gis.store)

    def test_5_outputs_inside_git_are_refused(self):
        git_root = self.ws.root / "repo"
        (git_root / ".git").mkdir(parents=True)
        inside = git_root / "register"
        with self.assertRaises(cr.RegisterError):
            cr.Register(inside).save()
        with self.assertRaises(cr.RegisterError):
            cr.stage_sources(inside, [self.ws.grants])
        (inside).mkdir()
        (inside / "keep_list.csv").write_text("account,reason\n", encoding="utf-8")
        with self.assertRaises(cr.RegisterError):
            cc.plan(inside, self.gis, 24, 6, 50, self.ws.grants, pull=False, ops=self.ws.ops,
                    inventory=self.ws.inventory_stub({}))
        self.assertEqual(list(inside.iterdir()), [inside / "keep_list.csv"])

    def test_5_run_folder_must_belong_to_the_register(self):
        out, info = self.make_plan()
        elsewhere = self.ws.root / "elsewhere"
        elsewhere.mkdir()
        for name in ("manifest.csv", "plan_info.json"):
            (elsewhere / name).write_bytes((out / name).read_bytes())
        with self.assertRaises(cc.CleanupError):
            self.apply(elsewhere, info["approval_sha256"])
        with self.assertRaises(cc.CleanupError):
            cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, pull=False, ops=self.ws.ops, now=NOW,
                     register_root=self.ws.root / "other")


class ScanAndOperationsLogTests(unittest.TestCase):
    def setUp(self):
        self.ws = Workspace()
        self.users = [profile("y1", ms(2025, 6, 1)), profile("y3", ms(2023, 6, 1)),
                      profile("y5", ms(2021, 6, 1)), profile("never_old", -1, ms(2024, 1, 1)),
                      profile("never_new", -1, ms(2026, 9, 1)), profile("keepme", ms(2020, 1, 1)),
                      profile("unknown", None)]
        self.gis = FakeGis(self.users)
        self.ws.ops.gis = self.gis
        self.profiles = {u["username"]: dict(u) for u in self.users}

    def tearDown(self):
        self.ws.tmp.cleanup()

    def test_scan_counts_each_threshold_pair_and_logs_counts_only(self):
        out, info = cc.scan(self.ws.root, self.gis, [12, 36], [6, 12], self.ws.grants,
                            ops=self.ws.ops, pull=False, inventory=self.ws.inventory_stub(self.profiles))
        stats = {(r["login_months"], r["never_months"]): r for r in info["statistics"]}
        self.assertEqual(stats[(12, 6)]["inactive"], 3)          # y1, y3, y5
        self.assertEqual(stats[(36, 6)]["inactive"], 2)          # y3 (2023-06), y5
        self.assertEqual(stats[(12, 6)]["never_signed_in"], 1)   # never_old (created 2024-01)
        self.assertEqual(stats[(12, 12)]["never_signed_in"], 1)
        self.assertEqual(stats[(12, 6)]["protected_by_reason"], {"keep list": 1})
        self.assertEqual(stats[(12, 6)]["unknown_dates"], 1)
        self.assertEqual(len(cr.read_rows(out / "statistics.csv")), 4)
        self.assertEqual([e[0] for e in self.ws.ops.entries], ["community_scan"])
        self.assertIn("y5", self.gis.store)  # a scan never deletes
        self.assertNotIn("@", json.dumps(self.ws.ops.entries))

    def test_intent_is_logged_before_any_deletion_and_result_after(self):
        out, info = cc.plan(self.ws.root, self.gis, 36, 12, 50, self.ws.grants, ops=self.ws.ops,
                            pull=False, inventory=self.ws.inventory_stub(self.profiles))
        before = len(self.gis.store)
        cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, ops=self.ws.ops,
                 pull=False, now=NOW)
        actions = [(a, size) for a, _, size in self.ws.ops.entries]
        self.assertEqual([a for a, _ in actions],
                         ["community_cleanup_plan", "community_cleanup_intent", "community_cleanup_result"])
        self.assertEqual(actions[1][1], before)          # nothing deleted when intent was logged
        result = self.ws.ops.entries[2][1]
        self.assertEqual((result["deleted"], result["skipped"], result["failed"]), (3, 0, 0))  # y3, y5, never_old
        self.assertEqual(self.ws.ops.entries[0][1]["login_months"], 36)

    def test_failed_operations_log_stops_before_deleting(self):
        out, info = cc.plan(self.ws.root, self.gis, 36, 12, 50, self.ws.grants, ops=self.ws.ops,
                            pull=False, inventory=self.ws.inventory_stub(self.profiles))
        with self.assertRaises(cc.CleanupError):
            cc.apply(out, info["approval_sha256"], self.gis, self.ws.grants, ops=FakeOps(fail=True),
                     pull=False, now=NOW)
        self.assertIn("y5", self.gis.store)
        self.assertIn("never_old", self.gis.store)

    def test_operations_log_refuses_personal_data(self):
        log = cc.OperationsLog(self.ws.root / "nowhere")
        for details in ({"run": "x", "who": "a@b.org"}, {"run": "C:\\Users\\x"}, {"run": "/home/x"}):
            with self.assertRaises(cc.CleanupError):
                log.append("community_scan", details)

    def test_operations_log_commits_and_pushes_one_file(self):
        import subprocess
        base = self.ws.root / "git"
        remote, clone = base / "remote.git", base / "clone"
        run = lambda *a, cwd=None: subprocess.run(a, cwd=cwd, check=True, capture_output=True)
        base.mkdir()
        run("git", "init", "--bare", "-q", str(remote))
        run("git", "clone", "-q", str(remote), str(clone))
        run("git", "-C", str(clone), "config", "user.name", "Tester")
        run("git", "-C", str(clone), "config", "user.email", "tester@example.invalid")
        (clone / "README.md").write_text("ops\n", encoding="utf-8")
        (clone / "unrelated.txt").write_text("leave me\n", encoding="utf-8")
        run("git", "-C", str(clone), "add", "README.md")
        run("git", "-C", str(clone), "commit", "-q", "-m", "init")
        run("git", "-C", str(clone), "push", "-q", "-u", "origin", "HEAD")
        log = cc.OperationsLog(clone)
        log.append("community_scan", {"run": "scan_1", "members": 3})
        log.append("community_scan", {"run": "scan_1", "members": 3})  # identical: not repeated
        pushed = subprocess.run(["git", "-C", str(remote), "show", "HEAD:community_cleanup/events.jsonl"],
                                capture_output=True, text=True, check=True).stdout.splitlines()
        self.assertEqual(len(pushed), 1)
        entry = json.loads(pushed[0])
        self.assertEqual((entry["action"], entry["operator"]), ("community_scan", "Tester"))
        status = subprocess.run(["git", "-C", str(clone), "status", "--porcelain"],
                                capture_output=True, text=True).stdout
        self.assertIn("unrelated.txt", status)  # other files are never committed


class RecentInventoryTests(unittest.TestCase):
    def test_recent_inventory_round_trips_and_expires(self):
        with tempfile.TemporaryDirectory() as tmp:
            now = cr.utc_now()
            profiles = {"a": profile("a", ms(2022, 1, 1)), "n": profile("n", -1, ms(2024, 1, 1))}
            cr.write_inventory(tmp, now, profiles, [])
            reg, loaded, failures, taken = cr.recent_inventory(tmp)
            self.assertEqual(failures, [])
            self.assertEqual(loaded["a"]["lastLogin"], ms(2022, 1, 1))
            self.assertEqual(loaded["n"]["lastLogin"], -1)
            self.assertEqual(loaded["a"]["id"], "id-a")
            self.assertEqual(cc.eligibility(loaded["a"], taken, 24, 6)[0], "inactive")
            self.assertIsNone(cr.recent_inventory(tmp, max_age_hours=0))


if __name__ == "__main__":
    unittest.main()
