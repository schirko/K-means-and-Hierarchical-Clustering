"""Holding an uploaded file in memory while the visitor works through the pages.

The file's bytes are kept in this process's memory under a random token, for
at most ``minutes`` since the visitor last used them, and deleted when they
press "Delete my file now", when they expire, or when the app restarts.
Nothing is written to disk. The token travels in a hidden form field, never
in a web address, so it does not appear in access logs.

The app must run as one process (one uvicorn worker), because a second
process would not see this memory.
"""

from __future__ import annotations

import secrets
import threading
import time
from dataclasses import dataclass


@dataclass
class Held:
    filename: str
    data: bytes
    last_used: float
    demo: bool = False          # the built-in sample, not a visitor's file


class StoreFull(Exception):
    """Too much is held at once; the visitor is asked to try again shortly."""


class MemoryStore:
    def __init__(self, minutes: float = 30, max_bytes: int = 300 * 1024 * 1024, clock=time.monotonic):
        self.ttl = minutes * 60
        self.max_bytes = max_bytes
        self.clock = clock
        self._items: dict[str, Held] = {}
        self._lock = threading.Lock()

    def _expire(self) -> None:
        now = self.clock()
        for token in [t for t, h in self._items.items() if now - h.last_used > self.ttl]:
            del self._items[token]

    def held_bytes(self) -> int:
        # The sample is one shared copy read at start-up, so it does not count against the cap.
        return sum(len(h.data) for h in self._items.values() if not h.demo)

    def __len__(self) -> int:
        with self._lock:
            self._expire()
            return len(self._items)

    def put(self, filename: str, data: bytes, demo: bool = False) -> str:
        with self._lock:
            self._expire()
            if not demo and self.held_bytes() + len(data) > self.max_bytes:
                raise StoreFull()
            token = secrets.token_urlsafe(32)
            self._items[token] = Held(filename, data, self.clock(), demo)
            return token

    def get(self, token: str | None) -> Held | None:
        with self._lock:
            self._expire()
            held = self._items.get(token or "")
            if held:
                held.last_used = self.clock()
            return held

    def forget(self, token: str | None) -> Held | None:
        """Remove a held file at once; returns what was removed, or None if nothing was held."""
        with self._lock:
            return self._items.pop(token or "", None)
