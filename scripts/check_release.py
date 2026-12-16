"""Offline release preflight; does not certify live integration readiness."""
import argparse
import configparser
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SECRET = re.compile(r'^(?:.*[_-])?(?:password|passwd|token|secret|api[_-]?key|access[_-]?key|pat)$', re.I)
REFERENCE = re.compile(r'\$\{[A-Z_][A-Z0-9_]*\}|\$[A-Z_][A-Z0-9_]*|env:[A-Z_][A-Z0-9_]*')


def inspect_config(root):
    issues = []
    for path in sorted((root / 'config').rglob('*.ini')):
        name = str(path.relative_to(root))
        parser = configparser.ConfigParser(interpolation=None)
        try:
            with path.open() as stream:
                parser.read_file(stream)
        except (OSError, UnicodeError, configparser.Error):
            issues.append(f'{name}: unreadable or invalid INI')
            continue
        for section in parser.sections():
            for key, value in parser.items(section):
                value = value.strip()
                if SECRET.fullmatch(key) and value and not REFERENCE.fullmatch(value):
                    issues.append(f'{name} [{section}] {key}: possible literal credential')
                if value.startswith(('http://', 'https://')):
                    try:
                        url = urlsplit(value)
                        if url.username is not None or url.password is not None:
                            issues.append(f'{name} [{section}] {key}: URL contains credentials')
                    except ValueError:
                        issues.append(f'{name} [{section}] {key}: invalid URL')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skip-dependencies', action='store_true')
    args = parser.parse_args()
    issues = inspect_config(ROOT)
    for name in ('VERSION', 'requirements-lock.txt', 'Jenkinsfile', 'conftest.py'):
        if not (ROOT / name).is_file():
            issues.append(f'Missing required file: {name}')
    if not args.skip_dependencies:
        if subprocess.run([sys.executable, '-m', 'pip', 'check']).returncode:
            issues.append('Dependency consistency check failed')
    for issue in issues:
        print(issue)
    print('Offline preflight:', 'FAIL' if issues else 'PASS')
    print('Live device, cloud, Jenkins, Bugzilla and full regression validation remain required.')
    return int(bool(issues))


if __name__ == '__main__':
    raise SystemExit(main())
