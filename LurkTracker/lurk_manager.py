import json
import os
import time

LURK_FILE: str = os.path.join(os.path.dirname(__file__), "lurk_times.json")


def load_lurk_totals() -> dict[str, float]:
    if not os.path.exists(LURK_FILE):
        return {}
    with open(LURK_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_lurk_totals(totals: dict[str, float]) -> None:
    with open(LURK_FILE, "w", encoding="utf-8") as f:
        json.dump(totals, f, ensure_ascii=False, indent=4)


# user_id -> cumulative seconds lurked (persisted)
lurk_totals: dict[str, float] = load_lurk_totals()

# user_id -> lurk start timestamp (in-memory only, resets on restart)
active_lurks: dict[str, float] = {}


def start_lurk(user_id: str) -> None:
    active_lurks[user_id] = time.time()


def stop_lurk(user_id: str) -> float | None:
    """End a lurk, add elapsed time to the user's total, return elapsed seconds (or None if not lurking)."""
    start: float | None = active_lurks.pop(user_id, None)
    if start is None:
        return None

    elapsed: float = time.time() - start
    lurk_totals[user_id] = lurk_totals.get(user_id, 0) + elapsed
    save_lurk_totals(lurk_totals)
    return elapsed


def stop_all_lurks() -> None:
    """End every active lurk — call this on stream offline or bot shutdown."""
    for user_id in list(active_lurks.keys()):
        stop_lurk(user_id)


def format_duration(seconds: float) -> str:
    total_seconds = int(seconds)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    parts: list[str] = []
    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    parts.append(f"{secs}s")
    return " ".join(parts)