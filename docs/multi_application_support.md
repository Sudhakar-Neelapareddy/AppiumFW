# Multi-application support — batch 1

Existing flat tests under tests/ belong to Cashify. Tests under tests/proverbial/
belong to Proverbial. Application ownership is intersected with suite selection,
including when no suite is supplied. Shared diagnostics remain explicit; the
Cashify live recovery and Proverbial cloud diagnostic are application-specific.
The cloud runtime remains restricted to the dedicated diagnostic.

Proverbial uses the shared prepared_application fixture and BasePage. Install
its APK manually on the target emulator before running the welcome smoke test.
Jenkins remains Cashify-only until the separate pipeline update.

Validate both applications with --collect-only before live execution. Expected
smoke counts: Cashify 3, Proverbial 1. The welcome text is taken from the captured
UI hierarchy. Live validation is required before declaring the batch complete.
