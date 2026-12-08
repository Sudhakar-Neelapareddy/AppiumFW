
# AppiumFW Contribution Guidelines

## 1. Branching Strategy

- main: Stable and reviewed framework code.
- develop: Integration branch for ongoing development.
- feature/*: New functionality.
- bugfix/*: Framework defect fixes.
- hotfix/*: Urgent fixes.
- release/*: Release preparation.

## 2. Development Guidelines

- Follow the Page Object Model architecture.
- Reuse BasePage methods wherever possible.
- Avoid duplicate code.
- Use centralized configuration.
- Use framework logging instead of print statements.
- Use explicit waits instead of unnecessary static waits.
- Keep test cases independent.
- Never commit credentials or sensitive information.

## 3. Code Quality Checks

Before submitting a pull request, execute:

    ruff check .
    ruff format --check .
    python -m compileall -q config driver pages tests components utils conftest.py

## 4. Commit Message Standards

- feat: New functionality.
- fix: Bug fixes.
- refactor: Code improvements.
- test: Test case changes.
- docs: Documentation changes.
- chore: Maintenance activities.
- ci: CI/CD changes.

## 5. Pull Request Guidelines

Every pull request should include:

- Summary of changes.
- Reason for the changes.
- List of affected modules.
- Validation results.
- Known limitations.
- Screenshots or reports when applicable, with sensitive data removed.

## 6. Code Review Guidelines

Reviewers should verify:

- Code readability and maintainability.
- Framework architecture compliance.
- Locator reliability.
- Exception handling.
- Test independence.
- Security and sensitive data protection.
- Impact on existing functionality.

## 7. Merge Guidelines

- Complete applicable validation before merging.
- Resolve merge conflicts.
- Address reviewer comments.
- Obtain required approvals.
- Avoid direct changes to the main branch.
- Do not claim runtime validation without execution evidence.
