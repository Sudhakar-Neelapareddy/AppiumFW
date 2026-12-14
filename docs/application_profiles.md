# Application profiles (foundation)

Configuration precedence: framework defaults, environment, application profile, CLI overrides. Select with `--app` or APPLICATION; default cashify. Profiles are trusted repository configuration, not secrets. QA/staging device configuration remains separate.

Copy cashify.ini to a new lowercase profile name and replace package/activity. Do not execute a new application yet: pytest and the shell runner deliberately reject unregistered suites until fixture, test and data isolation is implemented. Cloud APK selection remains LT_APP_ID.

Static preview: `APPLICATION=cashify bash scripts/run_tests.sh`. No business tests are run.
