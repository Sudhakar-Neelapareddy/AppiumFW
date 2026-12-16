"""Create an application profile and a minimal package identity smoke test."""

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def onboard(root, name, package, activity):
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", name):
        raise ValueError("Invalid application name")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+", package):
        raise ValueError("Invalid Android package")
    if not re.fullmatch(r"(?:auto|\.?[A-Za-z_$][A-Za-z0-9_$.]*)", activity):
        raise ValueError("Invalid Android activity")
    profile = root / "config/applications" / (name + ".ini")
    pages = root / "pages" / name
    tests = root / "tests" / name
    if any(p.exists() or p.is_symlink() for p in (profile, pages, tests)):
        raise ValueError("Application already exists; refusing to overwrite")
    profile.parent.mkdir(parents=True, exist_ok=True)
    pages.mkdir(parents=True)
    tests.mkdir(parents=True)
    profile.write_text(
        f"""[android]
app_package = {package}
app_activity = {activity}

[application_assets]
local_apk =
cloud_app_id =

[excel]
report_directory = reports/{name}/excel

[json]
report_directory = reports/{name}/json

[html]
report_directory = reports/{name}/html

[allure]
results_directory = reports/{name}/allure-results
report_directory = reports/{name}/allure-report
""",
        encoding="utf-8",
    )
    (pages / "__init__.py").touch()
    (tests / "__init__.py").touch()
    (tests / "test_home.py").write_text(
        f'''import pytest


@pytest.mark.mobile
@pytest.mark.smoke
@pytest.mark.test_case_id(id="{name.upper()}_TC001")
def test_application_launch(prepared_application):
    assert prepared_application.current_package == {package!r}
''',
        encoding="utf-8",
    )
    return profile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("package")
    parser.add_argument("activity")
    args = parser.parse_args()
    try:
        print(onboard(ROOT, args.name, args.package, args.activity))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
