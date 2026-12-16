# Runtime locator recommendations

Opt in with `AI_HEALING_ENABLED=true` when running pytest. Default off.
Selected BasePage presence, visibility and clickable waits generate local JSON
recommendations under `reports/ai_healing` on TimeoutException. No provider
calls, extra clicks, code changes or test status changes occur. Original exceptions
are re-raised even when recommendation generation fails. Negative visibility
checks and direct driver calls are not intercepted. Only exact ID/accessibility
ID target matches are supported; changed identifiers may yield no candidates.
Reports contain local locator values; treat as sensitive and do not publish blindly.
QA must confirm element identity and use the existing manual live validation and
review workflow before changing locators. No automatic runtime recovery is enabled.
