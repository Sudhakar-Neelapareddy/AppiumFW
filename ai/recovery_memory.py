"""Local, explicitly enrolled approval memory; never creates a new approval."""

import argparse
import base64
import hashlib
import json
import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from ai.application_context import application_name
from ai.approved_recovery import _load
from ai.automatic_recovery import recover_bundle, validate_bundle
from ai.provider import AIError

DEFAULT_DB = Path(__file__).resolve().parents[1] / ".ai-memory" / "locator_memory.sqlite3"
ARTIFACTS = ("draft", "preview", "review")
FAILURE_LIMIT = 3
SCHEMA = """
CREATE TABLE IF NOT EXISTS approvals (
    id TEXT PRIMARY KEY,
    scope TEXT NOT NULL,
    payload BLOB NOT NULL,
    digest TEXT NOT NULL,
    state TEXT NOT NULL DEFAULT 'active',
    validations INTEGER NOT NULL DEFAULT 0,
    rejections INTEGER NOT NULL DEFAULT 0,
    consecutive_rejections INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX IF NOT EXISTS active_scope ON approvals(scope) WHERE state = 'active';
CREATE TABLE IF NOT EXISTS events (
    sequence INTEGER PRIMARY KEY,
    approval_id TEXT NOT NULL REFERENCES approvals(id),
    event TEXT NOT NULL,
    run_id TEXT,
    occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def database_path():
    return Path(os.getenv("AI_RECOVERY_MEMORY_DB") or DEFAULT_DB)


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _locator(value):
    if (
        not isinstance(value, (list, tuple))
        or len(value) != 2
        or value[0] not in ("id", "accessibility id")
        or not isinstance(value[1], str)
        or not value[1].strip()
    ):
        raise AIError("Memory supports only nonempty ID or accessibility ID locators")
    return list(value)


def _scope(application, environment, package, activity, locator):
    application_name(application)
    if environment not in ("qa", "staging"):
        raise AIError("Invalid memory environment")
    if not all(isinstance(v, str) and v.strip() for v in (package, activity)):
        raise AIError("Explicit package and activity required")
    return _json([application, environment, package, activity, "click", *_locator(locator)])


def _read_artifact(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(2_000_001)
    if len(raw) > 2_000_000:
        raise AIError("Approval artifact too large")
    return base64.b64encode(raw).decode("ascii")


@contextmanager
def _materialized(snapshot):
    """Use private ephemeral copies; registry does not rely on old report paths."""
    with TemporaryDirectory(prefix="appiumfw-memory-") as temporary:
        paths = []
        for name in ARTIFACTS:
            raw = base64.b64decode(snapshot["artifacts"][name], validate=True)
            if len(raw) > 2_000_000:
                raise AIError("Approval artifact too large")
            path = Path(temporary) / (name + ".json")
            path.write_bytes(raw)
            paths.append(path)
        yield paths


class RecoveryMemory:
    def __init__(self, path):
        self.path = Path(path)

    @contextmanager
    def _connect(self):
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        # SQLite's normal creation mode depends on umask; make new DBs private.
        try:
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys = ON")
            db.executescript(SCHEMA)
            with db:
                yield db

    def register(self, bundle_path, *, application, environment, package, diagnostic=False):
        """Explicitly enroll a trusted local approval bundle, with immutable snapshots."""
        bundle, _ = _load(bundle_path)
        locator = _locator(bundle.get("locator"))
        snapshot = {
            "bundle": {
                "action": bundle.get("action"),
                "locator": locator,
                "screen_anchor": bundle.get("screen_anchor"),
            },
            "artifacts": {name: _read_artifact(bundle[name]) for name in ARTIFACTS},
            "diagnostic": diagnostic,
        }
        with _materialized(snapshot) as paths:
            plan, _ = validate_bundle(snapshot["bundle"], paths, locator)
            approval, _ = _load(paths[2])
            if not isinstance(approval.get("reviewer"), str) or not approval["reviewer"].strip():
                raise AIError("Reviewer required")
            if not diagnostic and "diagnostic" in approval["reviewer"].lower():
                raise AIError("Diagnostic approvals must not enter normal memory")
        if plan["package"] != package:
            raise AIError("Approval package does not match application profile")
        scope = _scope(application, environment, package, plan["activity"], locator)
        snapshot["scope"] = scope
        payload = _json(snapshot).encode("utf-8")
        entry = uuid4().hex
        try:
            with self._connect() as db:
                db.execute(
                    "INSERT INTO approvals(id, scope, payload, digest) VALUES (?, ?, ?, ?)",
                    (entry, scope, payload, _sha(payload)),
                )
                self._event(db, entry, "registered")
        except sqlite3.IntegrityError as error:
            raise AIError("Active approval already exists; review and revoke it first") from error
        return entry

    @staticmethod
    def _event(db, entry, event, run_id=None):
        db.execute(
            "INSERT INTO events(approval_id, event, run_id) VALUES (?, ?, ?)",
            (entry, event, run_id),
        )

    def lookup(self, scope, *, diagnostic=False):
        if not self.path.is_file():
            return None
        with self._connect() as db:
            row = db.execute(
                "SELECT id, payload, digest FROM approvals WHERE scope=? AND state='active'",
                (scope,),
            ).fetchone()
        if row is None:
            return None
        if _sha(row["payload"]) != row["digest"]:
            raise AIError("Memory snapshot integrity mismatch")
        snapshot = json.loads(row["payload"])
        if snapshot.get("scope") != scope:
            raise AIError("Memory scope mismatch")
        if snapshot.get("diagnostic") is not diagnostic:
            return None
        return row["id"], snapshot

    def record(self, entry, *, validated, run_id=None):
        """Record element validation, not click dispatch or test success."""
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT consecutive_rejections FROM approvals WHERE id=? AND state='active'",
                (entry,),
            ).fetchone()
            if row is None:
                return False
            if validated:
                db.execute(
                    "UPDATE approvals SET validations=validations+1, consecutive_rejections=0 "
                    "WHERE id=?",
                    (entry,),
                )
                self._event(db, entry, "element_validated", run_id)
                return True
            failures = row["consecutive_rejections"] + 1
            state = "quarantined" if failures >= FAILURE_LIMIT else "active"
            db.execute(
                "UPDATE approvals SET rejections=rejections+1, consecutive_rejections=?, "
                "state=? WHERE id=?",
                (failures, state, entry),
            )
            self._event(db, entry, "validation_rejected", run_id)
            if state == "quarantined":
                self._event(db, entry, "quarantined", run_id)
            return state == "active"

    def revoke(self, entry):
        with self._connect() as db:
            result = db.execute(
                "UPDATE approvals SET state='revoked' WHERE id=? AND state!='revoked'",
                (entry,),
            )
            if result.rowcount != 1:
                raise AIError("Approval not found or already revoked")
            self._event(db, entry, "revoked")

    def entries(self):
        with self._connect() as db:
            rows = [
                dict(row)
                for row in db.execute(
                    "SELECT id, scope, state, validations, rejections, consecutive_rejections, "
                    "created_at FROM approvals ORDER BY created_at, id"
                )
            ]
        for row in rows:
            row["scope"] = json.loads(row["scope"])
            attempts = row["validations"] + row["rejections"]
            row["element_validation_rate"] = row["validations"] / attempts if attempts else None
        return rows

    def events(self, entry):
        with self._connect() as db:
            return [
                dict(row)
                for row in db.execute(
                    "SELECT event, run_id, occurred_at FROM events WHERE approval_id=? ORDER BY sequence",
                    (entry,),
                )
            ]


def recover_from_memory(driver, locator, output):
    from config.config_reader import config

    _locator(locator)
    application = config.get("framework", "application")
    environment = config.get("framework", "environment")
    run_id = config.config.get("framework", "run_id", fallback=None)
    package = config.get("android", "app_package")
    if driver.current_package != package:
        return None
    activity = driver.current_activity
    scope = _scope(application, environment, package, activity, locator)
    diagnostic = os.getenv("AI_LIVE_MEMORY_PHASE") in ("seed", "reuse")
    memory = RecoveryMemory(database_path())
    match = memory.lookup(scope, diagnostic=diagnostic)
    if match is None:
        return None
    entry, snapshot = match
    bundle = snapshot["bundle"]
    # A shared activity can contain several screens. A missing anchor is a miss,
    # not evidence that the approved locator has gone stale.
    anchors = driver.find_elements(*bundle["screen_anchor"])
    if len(anchors) != 1 or not anchors[0].is_displayed():
        return None
    # Memory is intentionally stricter than explicit-bundle recovery.
    if driver.find_elements(*locator):
        return None
    try:
        with _materialized(snapshot) as paths:
            element = recover_bundle(driver, locator, output, bundle, paths, memory_id=entry)
    except AIError:
        memory.record(entry, validated=False, run_id=run_id)
        raise
    if not memory.record(entry, validated=True, run_id=run_id):
        raise AIError("Memory approval revoked or quarantined during validation")
    return element


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=database_path())
    commands = parser.add_subparsers(dest="command", required=True)
    register = commands.add_parser("register")
    register.add_argument("--bundle", type=Path, required=True)
    register.add_argument("--app", required=True)
    register.add_argument("--environment", choices=("qa", "staging"), required=True)
    commands.add_parser("list")
    for command in ("revoke", "history"):
        commands.add_parser(command).add_argument("id")
    args = parser.parse_args()
    memory = RecoveryMemory(args.db)
    try:
        if args.command == "register":
            from config.config_reader import ConfigReader

            profile = ConfigReader()
            profile.load_configuration(application=args.app, environment=args.environment)
            result = memory.register(
                args.bundle,
                application=args.app,
                environment=args.environment,
                package=profile.get("android", "app_package"),
            )
        elif args.command == "list":
            result = memory.entries()
        elif args.command == "history":
            result = memory.events(args.id)
        else:
            memory.revoke(args.id)
            result = {"revoked": args.id}
        print(json.dumps(result, indent=2))
    except (AIError, OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
