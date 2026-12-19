# Bounded AI test execution agent

The agent adds a goal-driven planning and execution layer to AppiumFW.
The planner selects existing collected mobile tests, never generated Python
or commands. The execution controller takes over after explicit QA approval,
runs the approved selection, and produces a separate correlated result.

## Scope and safeguards

- One local Android application, QA or staging environment, explicit device,
  and existing mobile suite per plan. Framework diagnostics and deferred tests
  are excluded. Cloud and parallel agent execution are not enabled in this version.
- Up to 20 tests per plan, at most 250 discovered candidates, collection
  deadline of 120 seconds, configurable pytest execution deadline of 30–3600
  seconds. There are no autonomous retries or unbounded planning loops.
- Review a plan before approving. Its exact bytes and Git revision are bound
  to its approval. A fresh collection must still contain the selected nodes
  and the runtime collection must match precisely before any test runs.
- A clean Git working tree is required when planning, approving and running.
  This is an integrity check, not an isolated execution sandbox or an
  authenticated reviewer signature. Existing tests, installed plugins,
  local ignored configuration, and the device environment must be trusted.
- Approvals are single-use. For another run, create and approve a new plan.
- Default planner is local goal/name matching plus configured test priority.
  The optional configured Claude/OpenAI planner sends the supplied goal and
  numeric case references, short test function names and priorities only.
  Do not put credentials, customer data or private identifiers in the goal.
  Model output may select only existing case indices. Invalid output fails closed.
- Child execution uses local provider, disables retries, and strips inherited
  AI/cloud keys, pytest flags and diagnostic recovery configuration.
  Normal persistent approved healing may be opted in using `--memory`
  (default registry only). Local locator recommendation evidence is enabled
  for execution; no new locator approval is created by the agent.
- Use test accounts/devices and approved business flows. The agent does not
  autonomously submit defects, generate executable scripts, change test code,
  or discover arbitrary app actions. Existing manual approval workflows remain
  available.

## Validate and run

First run the offline tests and commit the implementation so the Git
working tree is clean:

```bash
python -m unittest diagnostics.test_ai_execution_agent -v
```

For a non-destructive planning check (no live Appium session), plan the
Amazon homepage smoke case. The actual pytest collection must have at least
one active mobile test in the selected application and suite:

```bash
python -m ai.execution_agent plan \
  --app amazon --device R58N6602SQD --suite smoke \
  --goal "Verify Amazon home page" --max-tests 1
```

For Claude planning, configure the existing AI provider and supply the key
securely via your shell environment. Do not paste the key into the plan or
commit it. The optional AI triage flag requests metadata-only analysis of
failed/flaky cases using the existing report-analysis layer:

```bash
export AI_ENABLED=true
export AI_PROVIDER=claude

python -m ai.execution_agent plan \
  --planner ai --app amazon --device R58N6602SQD --suite smoke \
  --goal "Verify Amazon home page" --max-tests 1 --timeout 600 --ai-analysis
```

The plan command prints a JSON plan and the exact saved path:

`reports/amazon/agent/<plan-id>/plan.json`

Inspect its application, device, suite, selected node IDs, goal, test budget,
memory flag and analysis flag. If correct, copy the exact path into the next
commands, keeping the same source revision:

```bash
PLAN="reports/amazon/agent/REPLACE_WITH_PLAN_ID/plan.json"
python -m ai.execution_agent approve --plan "$PLAN" --reviewer "QA reviewer"
python -m ai.execution_agent run --plan "$PLAN"
```

Execution starts only in the final command. Ensure Appium is running, the
device is unlocked, and the selected app is installed. A normal run produces
the usual framework reports plus `run/collection.json`,
`run/execution.log` and `run/agent_result.json` inside the plan directory.
The execution log is written while the subprocess runs. The agent reads only
the JSON report for that exact framework run ID; missing or inconsistent
evidence is not counted as a pass.

The result distinguishes `passed`, `failed`, `partial` (e.g. skipped),
`infrastructure_failure`, `incomplete`, `timeout` and `cancelled`.
A passed status means every approved selected test passed, not an entire
unselected suite. Optional AI analysis status is independent; if the
provider is unavailable the test result is preserved and the agent returns
a nonzero status. Collection, execution, and provider requests have separate
deadlines. A killed device session may need manual cleanup.

The generated files are local runtime artifacts; keep reports and test
data private. No API key or raw XML is sent by the planner. The optional
analysis reuses the existing metadata-only triage workflow and is not a
confirmed defect report.
