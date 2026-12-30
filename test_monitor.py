import hashlib

import pytest

import hash_monitor as hm


@pytest.fixture
def folder(tmp_path):
    """A temporary folder with one file and one subfolder file."""
    root = tmp_path / "watched"
    (root / "sub").mkdir(parents=True)
    (root / "a.txt").write_text("hello")
    (root / "sub" / "b.txt").write_text("world")
    return root


@pytest.fixture
def baseline(tmp_path, folder):
    path = tmp_path / "baseline.json"
    assert hm.save_baseline(folder, path) == 0
    return path


def changes(folder, baseline):
    import json
    return hm.compare(json.loads(baseline.read_text()), hm.snapshot(folder))


def test_hash_matches_hashlib(folder):
    assert hm.hash_file(folder / "a.txt") == hashlib.sha256(b"hello").hexdigest()


def test_snapshot_includes_subfolders(folder):
    assert set(hm.snapshot(folder)) == {"a.txt", "sub/b.txt"}


def test_no_changes(folder, baseline):
    assert hm.check(folder, baseline) == 0


def test_added_file(folder, baseline):
    (folder / "sub" / "new.txt").write_text("new")
    assert changes(folder, baseline)["added"] == ["sub/new.txt"]


def test_modified_file(folder, baseline):
    (folder / "a.txt").write_text("hellO")
    assert changes(folder, baseline)["modified"] == ["a.txt"]
    assert hm.check(folder, baseline) == 1


def test_deleted_file(folder, baseline):
    (folder / "sub" / "b.txt").unlink()
    assert changes(folder, baseline)["deleted"] == ["sub/b.txt"]


def test_unreadable_is_not_modified_or_deleted():
    result = hm.compare({"a.txt": "abc"}, {"a.txt": None})
    assert result["unreadable"] == ["a.txt"]
    assert result["modified"] == [] and result["deleted"] == []


def test_missing_file_returns_none(tmp_path):
    assert hm.hash_file(tmp_path / "nope.txt") is None


def test_missing_baseline(folder, tmp_path):
    assert hm.check(folder, tmp_path / "none.json") == 2
