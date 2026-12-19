# Release validation status — 1.0.0-rc.1

Status as of 2026-12-20. This record summarizes developer-reported and supplied
execution evidence. It is not independent production certification.

| Gate | Status / evidence |
|---|---|
| Offline preflight and framework diagnostics | Earlier preflight passed; rerun offline checks on the final revision |
| Cashify smoke | Jenkins build #26: 3 passed, 26 deselected, 0 failures (physical Android device) |
| Local Amazon smoke | Passed in supplied execution log |
| Cashify sanity / regression | 5 / 14 selected respectively on the earlier collection check; final full runs pending |
| Cashify navigation / tablet | Targeted category fixes validated in separate runs; TC_004 subsequently passed |
| Cashify authentication-dependent valuation | TC_013 live authentication gate recognized and reported skipped, as confirmed by the developer; TC_014, TC_022 and TC_023 still require validation |
| Controlled automatic locator recovery | Reported live diagnostic passed; scoped to approved actions and identity validation, not unrestricted healing |
| Persistent recovery memory | Live SQLite entry demonstrated (active, one validation); memory is application/environment/action scoped, not model retraining |
| Claude execution agent | Approved Amazon smoke plan executed; one selected case passed, pytest exit status 0; agent is bounded to existing tests and approved plans |
| Multi-app orchestration | Concurrent Cashify / Amazon launch and successful Amazon completion observed; full simultaneous success not confirmed owing to emulator instability |
| Same-app parallel execution | Pending live validation |
| LambdaTest / hybrid | Blocked by account automation access; no live cloud certification |
| Jenkins local sequential runtime | Build #26 succeeded on commit cb3e5d2 (CI export fix); latest valuation changes are not covered by that build |
| Defect Excel in CI | Build #26 confirmed offline defect Excel export completed; dashboard archived; archival of all evidence not confirmed |
| Jenkins AI diagnostic | Local Claude workflow demonstrated separately; dedicated credential-backed Jenkins diagnostic remains to be validated |
| Bugzilla | Offline defect pipeline validated; live authenticated tracker submission, attachments and reopening not certified |
| Ruff | Build #26 passed lint and formatting checks; rerun on final revision |
| Security, permissions and release approval | Pending final review |

## Open issues and acceptance criteria

- **Cashify regression:** execute the complete selected regression suite on a
  healthy physical device. Target 10 passed and 4 authentication-blocked skips
  if the guest login gate appears, with no unexpected failures/errors/skips.
  The target is not a recorded result. Verify collection and every skipped
  reason in the actual report; a successful pytest exit alone is insufficient.
- **Authenticated valuation:** all four price assertions require an authorized
  account. An authentication-blocked skip is not a pass and does not certify
  the actual selling price. Record as partial coverage if login remains out
  of scope.
- **Parallel execution:** confirm same-app execution on distinct healthy
  devices and simultaneous multi-app execution with all expected tests
  completed, distinct session ports, isolated run evidence and no collisions.
- **Cloud provider:** enable LambdaTest automation access and validate remote
  sessions and approved concurrency before including cloud execution in the
  production scope.
- **CI and defect integrations:** validate publishing/archival with approved
  evidence settings, run the Jenkins AI diagnostic if included in scope, and
  verify external tracker operations only against an authorized test project.
- **Security and operations:** review access to device/report data, logs,
  credentials, AI payloads, human approval controls, artifact retention and
  rollback; rotate exposed keys. No credentials or private runtime evidence
  should be committed.

## Offline release-candidate checks

These commands do not require Appium, a connected device or a cloud account.

```bash
python -m compileall -q ai config driver pages components utils tests diagnostics scripts defect_tracking conftest.py
python scripts/check_release.py
python -m unittest diagnostics.test_final_batch_b diagnostics.test_dashboard diagnostics.test_hybrid_orchestrator diagnostics.test_release_preflight diagnostics.test_batch5_final diagnostics.test_ai_recovery_memory diagnostics.test_ai_execution_agent diagnostics.test_sell_navigation diagnostics.test_infrastructure_failure diagnostics.test_defect_ci_scope diagnostics.test_valuation_state
python -m pytest --noconftest -c /dev/null diagnostics/test_ai_automatic_recovery.py -q
python -m ruff check .
python -m ruff format --check .
git diff --check
```

## Release decision

Keep VERSION at 1.0.0-rc.1 until the applicable live gates and approval are
complete. Record the exact revision, run IDs and results used for acceptance.
A local-only release may explicitly defer cloud or remote tracker integration
with documented owner approval and limitations. Do not publish a production
tag solely on offline success or treat skipped valuation tests as passed.
