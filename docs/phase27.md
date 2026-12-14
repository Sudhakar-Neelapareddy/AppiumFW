# Phase 27 scenario batch

TC_011 and TC_012 excluded. Three partial/conditional test implementations and ten explicit skipped scenario reservations. No live UI verification performed. Existing tests unchanged. No new selectors guessed.

The supplied archive omitted data/. Before executing the three implemented tests, add records to the existing configured dataset (do not overwrite existing data):

- TC_013: model_name, storage_variant (must be supported by VariantPage). Stops at Device Details, not a full sale.
- TC_014: model_name, storage_variant, device_answers, esim_type, damages (existing format: list of [locator, damage_name]). Stops at accessories after damage selection. Apple flow only.
- TC_022: series_name, model_name, expected_next_locator (verified two-item Appium locator for the nonworking branch). Stops at next screen.

All values must be confirmed from the app. Existing JSON/Excel reader constraints apply. Missing data is an error, not a passing test. TC_023 needs an assertion of unchecked accessory state, not simply omitting clicks.

For skipped cases, capture Appium Inspector screenshots and XML for the controls and expected outcomes named in each skip reason. For sorting, confirm numeric prices and order; filtering must verify result attributes. Buy and repair stop before purchase or booking. Location must restore original city after verification. Mandatory field validation needs a specific required field and expected message.

Static checks only: ruff check tests/test_phase27_scenarios.py; ruff format --check tests/test_phase27_scenarios.py; python -m compileall -q tests/test_phase27_scenarios.py. No pytest execution required now.
