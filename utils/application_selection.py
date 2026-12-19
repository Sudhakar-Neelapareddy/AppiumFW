"""Application ownership for existing flat tests and application directories."""


def matches_application(relative_path, application):
    parts = relative_path.parts

    if not parts:
        return False

    if parts[0] == "tests":
        # Application-specific test directories
        if len(parts) > 2:
            owner = parts[1]

        # Backward compatibility for existing flat Cashify tests
        else:
            owner = "cashify"

        return owner == application

    if parts[0] == "diagnostics":
        if relative_path.name == "test_cloud_session.py":
            return application == "proverbial"

        if relative_path.name in {
            "test_ai_live_recovery.py",
            "test_ai_live_automatic_recovery.py",
            "test_ai_live_memory.py",
        }:
            return application == "cashify"

        return True

    return False
