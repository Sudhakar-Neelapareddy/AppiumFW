# Phase 28 stabilization

Baseline: 91eb6b6ee60294f77ea23e3684485ec46fb97cdd.

- Local app_activity=auto resolves the installed launcher with device-specific ADB. Explicit activities remain supported; use an explicit activity for first-time APK installation. Cloud provider unchanged.
- Collection-only skips runtime report setup and finalization, disables HTML, Allure, JUnit and distributed execution. Import-time logging still creates a log.
- Only ApplicationStateTimeout triggers the termination retry; driver query failures propagate as lifecycle errors.
- Active driver is registered on the test item before dependent fixture setup; finalizer clears it after driver cleanup. Setup evidence is best effort, unavailable if driver creation fails or the session is dead.
- No business scripts changed. Runtime validation required on the target machine.
