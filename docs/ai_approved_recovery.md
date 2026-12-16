# Approved locator recovery

Explicit Python API, not an automatic BasePage fallback. Use a runtime healing draft, select a candidate index and supply independently verified Android package, activity and exact expected visible text. Review the preview using the existing local review function. Call `recover` with the active driver and the original draft, preview, review and output paths. It returns an element only if screen, uniqueness, visibility and text checks pass. No click, source edit or original test result change. Local review is not authenticated; protect artifacts with filesystem permissions. Text and screen checks do not prove semantic identity or future stability. Approval can be reused; no action is performed. Live device and Claude tests remain pending.

```python
from pathlib import Path
from ai.approved_recovery import preview, recover
from ai.advanced import review

# driver is an existing Appium session; values below are illustrative.
output = Path("reports/ai_healing")
draft = Path("reports/ai_healing/runtime_healing_EXAMPLE.json")
plan = preview(draft, 0, "example.app", ".Main", "Welcome", output)
# Inspect plan and verify target independently before approving.
approval = review(plan, "approved", "QA reviewer", output)
element = recover(driver, draft, plan, approval, output)
```
