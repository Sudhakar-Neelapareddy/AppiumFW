"""Application ownership for existing flat tests and new application directories."""


def matches_application(relative_path, application):
    parts = relative_path.parts
    if not parts:
        return False
    if parts[0] == "tests":
        owner = "proverbial" if len(parts) > 2 and parts[1] == "proverbial" else "cashify"
        return owner == application
    if parts[0] == "diagnostics":
        if relative_path.name == "test_cloud_session.py":
            return application == "proverbial"
        if relative_path.name == "test_ai_live_recovery.py":
            return application == "cashify"
        return True
    return False
