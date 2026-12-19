# Persistent approved locator memory

The SQLite registry is opt-in, local, and independent of run report folders.
It is a durable store of **human-enrolled approvals and element-validation
outcomes**, not online model training. No Claude/OpenAI request is needed.

## Normal QA usage

Review a runtime draft, preview the selected candidate with expected identity
and screen, approve the preview and prepare the automatic-recovery bundle
following the existing approval workflow. Inspect the original locator, the
independent screen anchor and candidate; enrollment is the explicit decision to
reuse this entire bundle on future runs. Use absolute artifact paths in the
bundle. Then register it:

```bash
python -m ai.recovery_memory register --app cashify --environment qa --bundle /absolute/path/to/bundle.json
python -m ai.recovery_memory list
```

The returned ID identifies the entry. A normal entry cannot be registered from
a bundle labeled as a diagnostic review. The database contains snapshots of
the draft, preview and review, plus the action and anchor; these are hash-
checked and the original approval chain is revalidated. Keep the database and
approval artifacts private and restrict filesystem write access: local
approvals and hashes are **not** authenticated reviewer signatures.

Enable reuse only on approved test runs:

```bash
unset AI_AUTO_RECOVERY_BUNDLE
AI_AUTO_RECOVERY_ENABLED=true AI_RECOVERY_MEMORY_ENABLED=true pytest --app=cashify --provider=local --suite=smoke
```

Both flags default to disabled. An explicit bundle takes precedence; it
never silently falls back to memory if invalid or for a different locator.
Memory is only used by the existing pre-click timeout path, never for send
keys, presence checks, assertions, or retrying a dispatched click.

The exact scope is application profile, environment, package, resolved live
activity, click action, original strategy and original locator. For shared
activities, the independent unique visible anchor must also match. Memory
requires the old locator to be absent. The selected candidate must still be
unique, displayed, enabled and have the approved identity. Missing scope,
missing anchor, or an existing original locator are misses. Candidate validation
rejections are counted, and three consecutive rejections quarantine an entry.
A successful validation resets the consecutive count. Infrastructure exceptions
do not count as candidate rejections. The original timeout is preserved if
recovery cannot proceed.

The default database is `.ai-memory/locator_memory.sqlite3` at the project root
(excluded from Git). Set `AI_RECOVERY_MEMORY_DB` or use the CLI's global `--db`
to select another private database. Multiple processes on one host use SQLite
transactions with a busy timeout. Do not place the database on an unsupported
network filesystem.

```bash
python -m ai.recovery_memory history ENTRY_ID
python -m ai.recovery_memory revoke ENTRY_ID
```

There can be only one active approval for an exact scope. Revoke an outdated
entry or let repeated rejections quarantine it, then explicitly enroll a new
approved bundle. No automatic approval, code rewrite, or confidence-based
bypass is implemented. The stored counts and history are evidence of element
validation only, not a probability of correctness, proof of click dispatch or
a passed business assertion. Keep normal post-action checks in the test.
Review/revocation should be done between test runs; no guarantee is made
against a concurrent revocation after the last pre-click check.

## Offline and live validation

```bash
python -m unittest diagnostics.test_ai_recovery_memory -v
```

Use an unlocked Cashify device and a running local Appium server. Run these
commands in the same shell. The dedicated, freshly created temporary directory
isolates synthetic diagnostic approvals from normal memory. Seed validates the
approved click and destination before enrollment. Reuse starts a new pytest
and Appium session with no explicit bundle; it verifies the same remembered
entry and the resulting model screen.

```bash
export AI_RECOVERY_MEMORY_DB="$(mktemp -d)/diagnostic.sqlite3"
AI_LIVE_MEMORY_PHASE=seed pytest diagnostics/test_ai_live_memory.py --app=cashify --provider=local --device-selection=manual --device=R58N6602SQD -s -q
AI_LIVE_MEMORY_PHASE=reuse pytest diagnostics/test_ai_live_memory.py --app=cashify --provider=local --device-selection=manual --device=R58N6602SQD -s -q
python -m ai.recovery_memory list
unset AI_RECOVERY_MEMORY_DB
```

Run reuse only after seed passes. Diagnostic entries cannot be used by normal
memory lookup; the explicit live phase opts into diagnostic lookup. Never
transfer the demo database to a production run.
