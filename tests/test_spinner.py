import io

from hide_my_email.spinner import Spinner


class FakeTTY(io.StringIO):
    def __init__(self, isatty=True):
        super().__init__()
        self._isatty = isatty

    def isatty(self):
        return self._isatty


def test_spinner_is_a_noop_when_stream_is_not_a_tty():
    stream = FakeTTY(isatty=False)
    with Spinner(stream=stream):
        pass
    assert stream.getvalue() == ""


def test_spinner_animates_and_clears_on_a_tty():
    stream = FakeTTY(isatty=True)
    with Spinner(("Working",), stream=stream, interval=0.01):
        # let the animation thread emit at least one frame
        import time

        time.sleep(0.05)
    out = stream.getvalue()
    assert "Working" in out
    assert out.endswith("\r\033[K")  # line cleared on exit
