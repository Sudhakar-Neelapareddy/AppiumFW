# Application onboarding

Cashify is the only registered suite. Do not run another application with Cashify tests.

1. Copy `docs/templates/application.ini.example` to `config/applications/<name>.ini`. Use lowercase letters, digits and underscores, beginning with a letter.
2. Set package, activity, optional local APK and cloud app ID. Keep credentials in environment variables or Jenkins credentials.
3. Create application-specific pages, tests, fixtures and datasets. Reuse BasePage and driver providers.
4. Register the new suite and implement collection filtering before enabling it in conftest, the shell runner and Jenkins.
5. Set application-specific report directories in the profile; Allure requires reports/<name>/allure-results and reports/<name>/allure-report. Update Jenkins publishing paths and verify CLI/environment consistency before enabling another suite.
6. Run lint, formatting, compilation and shell syntax checks. Runtime validation is a separate gate.

## Current output locations

- reports/cashify/{html,excel,json,junit,allure-results,allure-report,page_sources}
- screenshots/cashify/{failures,success}
- recordings/cashify/{failures,success}
- logs/cashify/ (Python logs; Appium server logs remain infrastructure logs)

Existing output is not moved or deleted. HTML index publishing and cloud runtime are not yet verified. Reports may embed sensitive evidence; restrict access even when evidence archiving is disabled.

Only use static Jenkins execution until runtime integration is approved.
