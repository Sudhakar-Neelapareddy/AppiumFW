"""Run local and LambdaTest jobs from a validated JSON manifest."""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from utils.suite_manager import SUITES  # noqa: E402


def build_jobs(jobs, root=ROOT):
    if not isinstance(jobs, list) or not jobs:
        raise ValueError("Manifest must be a nonempty list")
    devices, result = set(), []
    for index, job in enumerate(jobs):
        if not isinstance(job, dict):
            raise ValueError("Each job must be an object")
        app = job.get("app", "")
        provider = job.get("provider", "local")
        if (
            not isinstance(app, str)
            or not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", app)
            or not (root / "config/applications" / (app + ".ini")).is_file()
        ):
            raise ValueError("Unknown application profile")
        if provider not in ("local", "lambdatest"):
            raise ValueError("Unknown provider")
        env = os.environ.copy()
        command = [
            sys.executable,
            "-m",
            "pytest",
            "tests",
            "--parallel=false",
            "--app=" + app,
            "--provider=" + provider,
        ]
        if provider == "local":
            device = job.get("device")
            if not isinstance(device, str) or not device.strip() or device in devices:
                raise ValueError("Each local job needs a distinct device")
            devices.add(device)
            command += ["--device-selection=manual", "--device=" + device]
        else:
            for key, variable in [
                ("cloud_app_id", "LT_APP_ID"),
                ("cloud_device", "LT_DEVICE_NAME"),
                ("platform_version", "LT_PLATFORM_VERSION"),
            ]:
                env.pop(variable, None)
                value = job.get(key)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError("Cloud job requires " + key)
                if key == "cloud_app_id" and not value.startswith("lt://"):
                    raise ValueError("Invalid cloud application ID")
                env[variable] = value
        environment = job.get("environment", "qa")
        if environment not in ("qa", "staging"):
            raise ValueError("Invalid environment")
        command += [
            "--env=" + environment,
            "--junitxml=" + str(root / "reports" / app / "junit" / (uuid4().hex + ".xml")),
        ]
        if "suite" in job:
            if job["suite"] not in SUITES:
                raise ValueError("Invalid suite")
            command.append("--suite=" + job["suite"])
        result.append((index, app, provider, command, env))
    return result


def execute(jobs, cloud_limit, root=ROOT):
    if cloud_limit < 1:
        raise ValueError("Cloud limit must be positive")
    pending = list(jobs)
    active, results = [], []
    try:
        while pending or active:
            for entry in active[:]:
                job, process = entry
                code = process.poll()
                if code is not None:
                    results.append(
                        {"job": job[0], "app": job[1], "provider": job[2], "exit_code": code}
                    )
                    active.remove(entry)
            cloud_count = sum(job[2] == "lambdatest" for job, _ in active)
            for job in pending[:]:
                if job[2] == "lambdatest" and cloud_count >= cloud_limit:
                    continue
                active.append((job, subprocess.Popen(job[3], cwd=root, env=job[4])))
                pending.remove(job)
                cloud_count += job[2] == "lambdatest"
            if active:
                time.sleep(0.2)
        return sorted(results, key=lambda result: result["job"])
    finally:
        for _, process in active:
            if process.poll() is None:
                process.terminate()
        for _, process in active:
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--cloud-limit", type=int, default=1)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--providers-only", action="store_true")
    args = parser.parse_args()
    try:
        jobs = build_jobs(json.loads(args.manifest.read_text()))
        if args.cloud_limit < 1:
            raise ValueError("Cloud limit must be positive")
        if args.providers_only:
            print("\n".join(sorted({job[2] for job in jobs})))
            return 0
        if args.dry_run:
            print(
                json.dumps(
                    [{"job": j[0], "app": j[1], "provider": j[2], "command": j[3]} for j in jobs],
                    indent=2,
                )
            )
            return 0
        results = execute(jobs, args.cloud_limit)
        print(json.dumps(results))
        return int(any(r["exit_code"] for r in results))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
