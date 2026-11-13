try:
    import pytest
except ImportError:
    pytest = None

from ved_ai.infrastructure.memory import MemoryStore


def test_memory_persists_updates_search_and_delete(tmp_path):
    path = tmp_path / "memory.db"
    store = MemoryStore(path)
    store.save("favorite editor", "Notepad", "preference")
    assert MemoryStore(path).get("favorite editor")["value"] == "Notepad"
    store.save("favorite editor", "VS Code", "preference")
    assert store.search("VS Code")[0]["value"] == "VS Code"
    assert store.delete("favorite editor")
    assert store.get("favorite editor") is None


def test_memory_rejects_sensitive_values(tmp_path):
    store = MemoryStore(tmp_path / "memory.db")
    with pytest.raises(ValueError):
        store.save("credential", "api_key=hidden")
