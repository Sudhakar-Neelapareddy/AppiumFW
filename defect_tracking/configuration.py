"""Opt-in tracker selection; credentials remain in environment variables."""

from configparser import ConfigParser
from dataclasses import dataclass

from ai.provider import AIError
from defect_tracking.providers import SUPPORTED


@dataclass(frozen=True)
class TrackerConfig:
    enabled: bool
    provider: str
    site: str = ""
    project: str = ""
    assignee: str = ""
    remote_duplicate_check: bool = False

    @classmethod
    def load(cls, path):
        parser = ConfigParser(interpolation=None)
        with path.open(encoding="utf-8") as stream:
            parser.read_file(stream)
        section = parser["defect_tracking"]
        enabled = section.getboolean("enabled", fallback=False)
        provider = section.get("provider", "excel").strip().lower()
        if provider not in (*SUPPORTED, "excel", "none"):
            raise AIError("Unsupported configured tracker")
        if section.get("submission_mode", "approval") != "approval":
            raise AIError("Only approval submission mode is supported")
        target = parser[provider] if provider in parser else {}
        site = target.get("site", "").strip()
        project = target.get("project", "").strip()
        assignee = target.get("assignee", "").strip()
        if enabled and provider in SUPPORTED and not (site and project):
            raise AIError("Configure tracker site and project")
        return cls(
            enabled,
            provider,
            site,
            project,
            assignee,
            section.getboolean("remote_duplicate_check", fallback=False),
        )
