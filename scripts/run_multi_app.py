"""Run independent local application jobs from a JSON manifest."""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    jobs = json.loads(args.manifest.read_text())
    if not isinstance(jobs, list) or not jobs:
        parser.error('Manifest must be a nonempty list')
    devices = [job['device'] for job in jobs]
    if len(set(devices)) != len(devices):
        parser.error('Each job needs a distinct device')
    root = Path(__file__).resolve().parents[1]
    processes = []
    try:
        for job in jobs:
            command = [sys.executable, '-m', 'pytest', 'tests', '--provider=local',
                       '--parallel=false', '--device-selection=manual',
                       '--app=' + job['app'], '--device=' + job['device']]
            if job.get('suite'):
                command.append('--suite=' + job['suite'])
            processes.append((job['app'], subprocess.Popen(command, cwd=root)))
        results = [(app, process.wait()) for app, process in processes]
        print(json.dumps(results))
        return int(any(code for _, code in results))
    finally:
        for _, process in processes:
            if process.poll() is None:
                process.terminate()
        for _, process in processes:
            if process.poll() is None:
                process.wait()


if __name__ == '__main__':
    sys.exit(main())
