"""Tests for holding uploads in memory (app/store.py)."""

import pytest

from app.store import MemoryStore, StoreFull


def test_put_get_and_forget():
    store = MemoryStore()
    token = store.put("a.csv", b"abc")
    assert store.get(token).data == b"abc"
    assert store.forget(token) is not None
    assert store.get(token) is None
    assert store.forget(token) is None


def test_tokens_are_long_and_different():
    store = MemoryStore()
    tokens = {store.put("a.csv", b"x") for _ in range(50)}
    assert len(tokens) == 50 and all(len(t) >= 40 for t in tokens)


def test_files_expire_after_the_idle_time_and_use_keeps_them():
    now = [0.0]
    store = MemoryStore(minutes=30, clock=lambda: now[0])
    kept = store.put("kept.csv", b"1")
    dropped = store.put("dropped.csv", b"2")
    now[0] = 20 * 60
    assert store.get(kept) is not None            # using it restarts its 30 minutes
    now[0] = 40 * 60
    assert store.get(dropped) is None
    assert store.get(kept) is not None
    now[0] = 71 * 60
    assert store.get(kept) is None
    assert len(store) == 0


def test_the_memory_limit_is_kept():
    store = MemoryStore(max_bytes=10)
    store.put("a", b"123456")
    with pytest.raises(StoreFull):
        store.put("b", b"123456")
    assert store.held_bytes() == 6


def test_unknown_or_missing_tokens_are_safe():
    store = MemoryStore()
    assert store.get(None) is None and store.get("") is None and store.get("nope") is None
    assert store.forget(None) is None
