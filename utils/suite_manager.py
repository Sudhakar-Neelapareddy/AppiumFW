"""Central suite selection; no device or reporting dependencies."""

SUITES = (
    "smoke",
    "sanity",
    "regression",
    "functional",
    "e2e",
    "positive",
    "negative",
    "home",
    "sell",
    "buy",
    "repair",
    "search",
    "location",
    "validation",
    "framework",
    "all",
)


def matches_suite(item, suite):
    if item.get_closest_marker("deferred"):
        return False
    if suite == "framework":
        return item.get_closest_marker("framework") is not None
    if not item.get_closest_marker("mobile") or item.get_closest_marker("framework"):
        return False
    return suite == "all" or item.get_closest_marker(suite) is not None
