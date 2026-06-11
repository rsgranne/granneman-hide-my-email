CAP = 750
FINAL_STRETCH = 50


def count_label(count: int) -> str:
    return f"{count} / {CAP}"


def should_warn(count: int, *, warn_floor: int, warn_step: int) -> bool:
    remaining = CAP - count
    if remaining <= FINAL_STRETCH:
        return True
    if count >= warn_floor and count % warn_step == 0:
        return True
    return False


def warning_message(count: int) -> str:
    remaining = CAP - count
    return (
        f"⚠️  {remaining} Hide My Email addresses remaining "
        f"({count_label(count)}). Prune unused aliases with `hme rm`."
    )
