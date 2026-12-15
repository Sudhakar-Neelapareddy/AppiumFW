"""Conservative opt-in remote candidate check before approved submission."""

from ai.provider import AIError
from defect_tracking.remote import search


def check_candidates(config, title):
    result = search(config, title)
    if not isinstance(result, dict) or not isinstance(result.get("candidates"), list):
        raise AIError("Invalid remote candidate response")
    if result["candidates"]:
        raise AIError("Remote duplicate candidates found; reconcile before submission")
    # A bounded search cannot prove absence. Existing approval is still required.
