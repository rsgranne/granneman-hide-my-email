import requests

from hide_my_email.picker import Alias
from hide_my_email.retry import TransientError, with_one_retry


class HmeApiError(Exception):
    """The Hide My Email service returned no / an unusable result."""


def _alias_from(record: dict) -> Alias:
    return Alias(
        hme=record["hme"],
        label=record.get("label", ""),
        note=record.get("note", ""),
        anonymous_id=record["anonymousId"],
        is_active=record.get("isActive", True),
    )


def _guard(fn):
    """Run fn, mapping a transient network error to one retry. Never hammers."""

    def call():
        try:
            return fn()
        except (requests.ConnectionError, requests.Timeout) as exc:
            raise TransientError(str(exc)) from exc

    return with_one_retry(call)


class HmeClient:
    """Thin adapter over pyicloud's api.hidemyemail service."""

    def __init__(self, service):
        self._service = service

    def generate(self) -> str:
        address = _guard(self._service.generate)
        if not address:
            raise HmeApiError("iCloud did not return a candidate address.")
        return address

    def reserve(self, address: str, label: str, note: str = "") -> Alias:
        result = _guard(
            lambda: self._service.reserve(address, label, note or "Generated")
        )
        # The alias may arrive nested under result["hme"] or as result itself.
        record = result
        if isinstance(result, dict) and isinstance(result.get("hme"), dict):
            record = result["hme"]
        if not isinstance(record, dict) or "anonymousId" not in record:
            raise HmeApiError("iCloud did not return the reserved alias.")
        return _alias_from(record)

    def list(self) -> tuple[list[Alias], int]:
        records = _guard(lambda: list(iter(self._service)))
        aliases = [_alias_from(r) for r in records]
        # Sort by note (then address) so the order is stable and aliases that
        # share a label sit together. The picker runs fzf with --no-sort, so
        # this is the order the user actually sees.
        aliases.sort(key=lambda a: (a.label.lower(), a.hme.lower()))
        active = sum(1 for a in aliases if a.is_active)
        return aliases, active

    def deactivate(self, anonymous_id: str) -> None:
        _guard(lambda: self._service.deactivate(anonymous_id))

    def delete(self, anonymous_id: str) -> None:
        _guard(lambda: self._service.delete(anonymous_id))

    def remove(self, anonymous_id: str) -> None:
        """Deactivate then delete — reclaims headroom against the 750 cap."""
        self.deactivate(anonymous_id)
        self.delete(anonymous_id)
