import pytest

from hide_my_email.client import HmeApiError, HmeClient
from hide_my_email.picker import Alias


class FakeHmeService:
    """Stands in for pyicloud's api.hidemyemail. Records calls."""

    def __init__(self, generated="candidate@icloud.com", aliases=None,
                 reserve_result=None):
        self._generated = generated
        self._aliases = aliases or []
        self._reserve_result = reserve_result
        self.calls = []

    def generate(self):
        self.calls.append(("generate",))
        return self._generated

    def reserve(self, email, label, note="Generated"):
        self.calls.append(("reserve", email, label, note))
        return self._reserve_result

    def __iter__(self):
        return iter(self._aliases)

    def deactivate(self, anonymous_id):
        self.calls.append(("deactivate", anonymous_id))
        return {}

    def delete(self, anonymous_id):
        self.calls.append(("delete", anonymous_id))
        return {}


def test_generate_returns_candidate_address():
    svc = FakeHmeService(generated="candidate@icloud.com")
    assert HmeClient(svc).generate() == "candidate@icloud.com"
    assert svc.calls[0] == ("generate",)


def test_generate_none_raises():
    svc = FakeHmeService(generated=None)
    with pytest.raises(HmeApiError):
        HmeClient(svc).generate()


def test_reserve_maps_result_to_alias():
    svc = FakeHmeService(
        reserve_result={
            "hme": {
                "hme": "kept@icloud.com",
                "label": "Newsletter",
                "note": "signup",
                "anonymousId": "anon-1",
                "isActive": True,
            }
        }
    )
    alias = HmeClient(svc).reserve("kept@icloud.com", "Newsletter", "signup")

    assert isinstance(alias, Alias)
    assert alias.hme == "kept@icloud.com"
    assert alias.label == "Newsletter"
    assert alias.anonymous_id == "anon-1"
    assert svc.calls[0] == ("reserve", "kept@icloud.com", "Newsletter", "signup")


def test_reserve_accepts_flat_result_shape():
    svc = FakeHmeService(
        reserve_result={
            "hme": "kept@icloud.com", "label": "L", "note": "",
            "anonymousId": "anon-2", "isActive": True,
        }
    )
    alias = HmeClient(svc).reserve("kept@icloud.com", "L", "")
    assert alias.anonymous_id == "anon-2"


def test_reserve_empty_result_raises():
    svc = FakeHmeService(reserve_result={})
    with pytest.raises(HmeApiError):
        HmeClient(svc).reserve("x@icloud.com", "Label", "note")


def test_list_maps_aliases_and_counts_active():
    svc = FakeHmeService(
        aliases=[
            {"hme": "a@icloud.com", "label": "News", "note": "",
             "anonymousId": "anon-a", "isActive": True},
            {"hme": "b@icloud.com", "label": "Old", "note": "",
             "anonymousId": "anon-b", "isActive": False},
        ]
    )
    aliases, active_count = HmeClient(svc).list()

    assert len(aliases) == 2
    assert active_count == 1
    assert aliases[0].hme == "a@icloud.com"


def test_deactivate_delegates_to_service():
    svc = FakeHmeService()
    HmeClient(svc).deactivate("anon-1")
    assert ("deactivate", "anon-1") in svc.calls


def test_delete_delegates_to_service():
    svc = FakeHmeService()
    HmeClient(svc).delete("anon-1")
    assert ("delete", "anon-1") in svc.calls


def test_remove_deactivates_then_deletes_in_order():
    svc = FakeHmeService()
    HmeClient(svc).remove("anon-1")
    assert svc.calls == [("deactivate", "anon-1"), ("delete", "anon-1")]
