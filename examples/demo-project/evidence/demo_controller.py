"""Anonymous demonstration controller used only to validate the public skill."""

from __future__ import annotations


def merge_latest_pending(pending: list[dict], incoming: dict) -> list[dict]:
    """Replace only a pending sample from the same node; never touch executing work."""
    retained = [item for item in pending if item["node_id"] != incoming["node_id"]]
    retained.append(incoming)
    return sorted(retained, key=lambda item: (item["node_id"], item["sample_time"]))


def choose_action(sample: dict) -> str:
    """Safety conditions take precedence over the nominal policy."""
    if not sample.get("valid", False) or not sample.get("online", False):
        return "close"
    return "nominal"
