# Application isolation: second batch

Cashify remains the only registered suite. Existing data and report locations remain unchanged.

- `prepared_application` is a generic lifecycle fixture; `cashify_home` adds sample-specific recovery.
- Optional `application_assets.local_apk` is relative to `resources/app`; leave blank for preinstalled applications. Setting it allows Appium to install the APK when a session is created.
- `application_assets.cloud_app_id` is an optional uploaded LambdaTest ID. `LT_APP_ID` takes precedence when set; the provider default remains a fallback. Uploading remains an explicit operation using the existing upload script.
- JSON and Excel dataset locations can be overridden in the application profile. Existing Cashify paths are retained. Excel filenames are confined to their configured directory.
- Report and evidence isolation is deferred: Allure has dedicated-directory safety checks and Jenkins publishers use fixed paths. These must be migrated together before registering another suite.

No runtime validation or upload is performed by applying this update.
