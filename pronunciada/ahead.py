"""Work started on a second thread before its result is needed (pitch, the judge)."""

from __future__ import annotations

import threading


class Ahead:
    """`fn()` started on a second thread now; calling the object waits for the result and returns it. The
    result is that of a plain call. start=False, no thread to be had, or an error in the thread: fn runs in
    the caller's thread, where an error is raised as usual."""

    def __init__(self, fn, start: bool = True):
        self._fn, self._out, self._done, self._thread = fn, None, False, None
        if start:
            t = threading.Thread(target=self._run, name="pronunciada-ahead", daemon=True)
            try:
                t.start()
                self._thread = t
            except RuntimeError:                         # no thread to be had, or the interpreter is closing
                pass

    def _run(self) -> None:
        try:
            self._out = self._fn()
            self._done = True
        except Exception:  # noqa: BLE001                 # raised again by the caller's own run
            pass

    def __call__(self):
        t = self._thread
        if t is not None:
            t.join()
            self._thread = None
        if not self._done:
            self._out = self._fn()
            self._done = True
        return self._out
