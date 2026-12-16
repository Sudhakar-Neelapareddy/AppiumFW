# Locator recovery draft

Run `python -m ai healing --xml path/to/snapshot.xml --target 'Exact visible text'`.
Optional `--rank-with-ai` uses the configured enabled provider and sends only candidate indices and locator strategy names. It cannot infer semantic identity from those fields. Local ranking prefers resource IDs. The existing `review` command can record QA review of the generated JSON. No approval triggers an automatic code change.

`ai.healing.validate_live(driver, candidate)` checks uniqueness and visibility on an existing session without clicking. It is a helper, not wired into the test runner. QA must verify identity and stability across sessions. No test result changes, automatic retries or source modifications occur. Live device and live AI ranking remain unverified.
