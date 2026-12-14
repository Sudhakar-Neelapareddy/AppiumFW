import configparser
import os
import re
from pathlib import Path


class ConfigReader:
    SUPPORTED_ENVIRONMENTS = ("qa", "staging")

    def __init__(self):

        self.project_root = Path(__file__).resolve().parent.parent

        self.config = configparser.ConfigParser()

        self.load_configuration()

    def load_configuration(self, environment=None, application=None):

        parser = configparser.ConfigParser()

        framework_config = self.project_root / "config" / "config.ini"

        if not framework_config.is_file():
            raise FileNotFoundError(f"Framework configuration not found: {framework_config}")

        parser.read(
            framework_config,
            encoding="utf-8",
        )

        selected_environment = (
            (environment or parser.get("framework", "environment")).strip().lower()
        )

        if selected_environment not in self.SUPPORTED_ENVIRONMENTS:
            raise ValueError(f"Unsupported environment: {selected_environment}")

        environment_file = (
            self.project_root / "config" / "environments" / f"{selected_environment}.ini"
        )

        if not environment_file.is_file():
            raise FileNotFoundError(f"Environment configuration not found: {environment_file}")

        parser.read(
            environment_file,
            encoding="utf-8",
        )

        selected_application = (
            application or os.getenv("APPLICATION") or parser.get("framework", "application")
        )
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", selected_application):
            raise ValueError("Invalid application profile name")
        profile = self.project_root / "config" / "applications" / f"{selected_application}.ini"
        if not profile.is_file():
            raise ValueError(f"Unknown application profile: {selected_application}")
        parser.read(profile, encoding="utf-8")
        parser.set("framework", "application", selected_application)

        parser.set(
            "framework",
            "environment",
            selected_environment,
        )

        self.config = parser

    def apply_overrides(self, overrides):

        environment = overrides.get(("framework", "environment"))

        self.load_configuration(
            environment=environment, application=overrides.get(("framework", "application"))
        )

        for (section, key), value in overrides.items():
            if not self.config.has_option(section, key):
                raise KeyError(f"Unknown configuration: [{section}] {key}")

            self.config.set(
                section,
                key,
                str(value),
            )

    def get(self, section, key):

        if not self.config.has_option(section, key):
            raise KeyError(f"Configuration value not found: [{section}] {key}")

        return self.config.get(section, key)

    def get_int(self, section, key):

        return self.config.getint(section, key)

    def get_boolean(self, section, key):

        return self.config.getboolean(section, key)


config = ConfigReader()
