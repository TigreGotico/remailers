"""Offline tests for PGP key handling (one keygen per module — RSA-4096)."""
import ntpath
import os
import stat

import pytest

from remailers.keys import Credentials, export_private_key


@pytest.fixture(scope="module")
def creds(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("keys") / "id.asc")
    return Credentials(path, name="TestNym")


def test_pubkey_exported(creds):
    assert "BEGIN PGP PUBLIC KEY BLOCK" in creds.pubkey


def test_key_file_written(tmp_path):
    path = str(tmp_path / "written.asc")
    Credentials(path, name="Writer")
    assert os.path.isfile(path)
    with open(path) as f:
        assert "BEGIN PGP PRIVATE KEY BLOCK" in f.read()


def test_key_file_roundtrips(tmp_path):
    path = str(tmp_path / "id.asc")
    first = Credentials(path, name="RoundTrip")
    # second construction loads the same key off disk, not a fresh one
    second = Credentials(path)
    assert first.pubkey == second.pubkey


def test_encrypt_decrypt_round_trip(creds):
    secret = "meet at noon, dolphin"
    ciphertext = creds.encrypt(secret)
    assert "BEGIN PGP MESSAGE" in ciphertext
    assert creds.decrypt(ciphertext) == secret


@pytest.mark.parametrize("filename", ["node.asc", "node.key"])
def test_only_the_owner_can_read_a_new_private_key(
        tmp_path, monkeypatch, filename):
    # without chmod, the file keeps the mode that it was created with
    monkeypatch.setattr(os, "chmod", lambda *args, **kwargs: None)
    monkeypatch.setattr(os, "fchmod", lambda *args: None, raising=False)
    path = tmp_path / filename
    previous = os.umask(0o022)
    try:
        created = Credentials(str(path))
    finally:
        os.umask(previous)

    assert Credentials(str(path)).pubkey == created.pubkey
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


@pytest.mark.parametrize("binary", [False, True])
def test_only_the_owner_can_read_a_private_key_in_an_existing_file(
        tmp_path, creds, binary):
    path = tmp_path / "node"
    path.write_text("old key")
    path.chmod(0o644)

    export_private_key(str(path), key=creds.private_key, binary=binary)

    assert stat.S_IMODE(path.stat().st_mode) == 0o600


@pytest.mark.parametrize("filename", ["node.asc", "node.key"])
def test_an_exported_key_replaces_a_longer_file(tmp_path, creds, filename):
    path = tmp_path / filename
    path.write_bytes(b"x" * 100000)

    export_private_key(str(path), key=creds.private_key,
                       binary=filename == "node.key")

    assert b"xxxx" not in path.read_bytes()
    assert Credentials(str(path)).pubkey == creds.pubkey


def test_a_new_key_file_works_when_modes_cannot_be_set(
        tmp_path, creds, monkeypatch):
    path = tmp_path / "node.asc"

    def refuse(fd, mode):
        raise PermissionError("the drive has no file modes")

    monkeypatch.setattr(os, "fchmod", refuse, raising=False)
    export_private_key(str(path), key=creds.private_key)

    assert Credentials(str(path)).pubkey == creds.pubkey


@pytest.mark.parametrize("binary", [False, True])
def test_an_export_to_a_pipe_keeps_the_mode_of_the_pipe(
        tmp_path, creds, binary):
    path = tmp_path / "pipe"
    os.mkfifo(path)
    path.chmod(0o644)
    reader = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
    try:
        export_private_key(str(path), key=creds.private_key, binary=binary)
        key_blob = os.read(reader, 65536)
    finally:
        os.close(reader)

    assert str(Credentials.import_key(key_blob).pubkey) == creds.pubkey
    assert stat.S_IMODE(path.stat().st_mode) == 0o644


def test_an_empty_path_makes_a_key_without_a_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    assert "BEGIN PGP PUBLIC KEY BLOCK" in Credentials("", name="x").pubkey
    assert os.listdir(tmp_path) == []


def test_an_existing_file_stays_when_its_mode_cannot_be_set(
        tmp_path, creds, monkeypatch):
    path = tmp_path / "node.asc"
    path.write_text("old key")

    def refuse(fd, mode):
        raise PermissionError("not the owner")

    monkeypatch.setattr(os, "fchmod", refuse)
    with pytest.raises(PermissionError):
        export_private_key(str(path), key=creds.private_key)

    assert path.read_text() == "old key"


@pytest.mark.xfail(strict=True, raises=pytest.fail.Exception,
                   reason="remailers#15")
def test_an_export_refuses_an_object_that_is_not_a_key(tmp_path):
    path = tmp_path / "node.asc"
    creds = Credentials(str(path))
    before = path.read_bytes()

    with pytest.raises(TypeError):
        export_private_key(str(path), key=creds)

    assert path.read_bytes() == before


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="remailers#14")
def test_the_default_user_id_has_no_folder_of_a_windows_path(
        tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(os, "path", ntpath)
    monkeypatch.setattr("remailers.keys.export_private_key",
                        lambda *args, **kwargs: None)

    creds = Credentials(r"C:\\Users\\realname\\keys\\id.asc")

    assert creds.private_key.userids[0].name == "id"


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="remailers#16")
def test_a_pipe_with_a_key_does_not_give_another_key():
    creds = Credentials("", name="ghost")
    read_end, write_end = os.pipe()
    os.write(write_end, bytes(creds.private_key))
    os.close(write_end)

    try:
        loaded = Credentials(f"/dev/fd/{read_end}")
    except (OSError, ValueError):
        return
    finally:
        os.close(read_end)

    assert loaded.pubkey == creds.pubkey
