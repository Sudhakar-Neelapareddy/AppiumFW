# Offline defect pipeline validation

Run `python -m pytest --noconftest -c /dev/null diagnostics/test_defect_pipeline.py -v` from the repository root. The test runs the actual defect draft CLI against synthetic execution results and invokes the same offline Excel exporter used by Jenkins. It checks that a passing case and a deliberate framework diagnostic are excluded, while a failed business case appears as an unconfirmed defect. No mobile session or external tracker is used.

This is not a live Jenkins failure-path test. Existing external adapters remain opt-in and offline-tested. Remaining provider-specific attachments and reopening, custom provider registration, authenticated approval and live tracker validation are not implemented by this update.
