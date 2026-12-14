from config.config_reader import config


def get_local_apk():
    """Resolve an optional APK within resources/app, without installing it."""
    value = config.get("application_assets", "local_apk").strip()
    if not value:
        return None
    root = (config.project_root / "resources" / "app").resolve()
    path = (root / value).resolve()
    if not path.is_relative_to(root) or path.suffix.lower() != ".apk":
        raise ValueError("Local APK must be an APK inside resources/app")
    if not path.is_file():
        raise FileNotFoundError("Configured local APK does not exist")
    return path
