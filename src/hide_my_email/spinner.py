"""A tiny dependency-free terminal spinner for the slow iCloud round-trips."""

import itertools
import sys
import threading
import time

_FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

# Rotates while we wait, so it feels alive even on a slow request.
DEFAULT_MESSAGES = (
    "Reaching out to iCloud",
    "Fetching your aliases",
    "Cogitating",
    "Thinking hard",
)


class Spinner:
    """Context manager that animates a spinner on a TTY, no-ops otherwise.

    Writes to stderr so it never pollutes stdout (which feeds the fzf picker),
    and clears its line on exit.
    """

    def __init__(self, messages=DEFAULT_MESSAGES, *, stream=None, interval=0.1):
        if isinstance(messages, str):
            messages = (messages,)
        self._messages = list(messages) or ["Working"]
        self._stream = stream if stream is not None else sys.stderr
        self._interval = interval
        self._stop = threading.Event()
        self._thread = None

    def __enter__(self):
        if getattr(self._stream, "isatty", lambda: False)():
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()
        return self

    def _run(self):
        frames = itertools.cycle(_FRAMES)
        ticks_per_message = max(1, int(1.6 / self._interval))
        ticks = 0
        message_index = 0
        while not self._stop.is_set():
            message = self._messages[message_index % len(self._messages)]
            self._stream.write(f"\r{next(frames)} {message}… ")
            self._stream.flush()
            ticks += 1
            if ticks % ticks_per_message == 0:
                message_index += 1
            time.sleep(self._interval)

    def __exit__(self, *exc):
        self._stop.set()
        if self._thread is not None:
            self._thread.join()
            self._stream.write("\r\033[K")  # carriage return + clear to end of line
            self._stream.flush()
        return False
