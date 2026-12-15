# Phase 28: suite selection

Use `--suite=smoke` (or another registered suite) with existing device/provider options.
`--suite` intersects with native pytest filters such as `-m` and `-k`.
Without `--suite`, legacy selection is unchanged. Mark unfinished scenarios `deferred`;
explicit suites exclude them. Empty suites return pytest exit code 5.
Smoke: TC001/002/003. Sanity: TC001/002/003/004/013.
Regression, functional, positive and all: 14. E2E and sell: 13. Home: 1.
Framework: 3. Negative, buy, repair, search, location, validation: 0 active.
Use `--collect-only` to validate counts without a device session.
HTML metadata, JSON and Allure environment include the requested suite; Excel schema unchanged.
Jenkins static command uses the same suite option; runtime guards remain in place.
