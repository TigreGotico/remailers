import os
import stat

import pgpy
from pgpy.constants import *
from pgpy.errors import PGPError
from datetime import datetime, timedelta


def export_private_key(path, key=None, binary=False, *args, **kwargs):
    """Write a private key to a file that only its owner can read.

    An existing file gets mode 0600 before the key goes in. If the system
    refuses, PermissionError is raised and the file does not change. A drive
    without file modes, such as FAT, can ignore the mode without an error.
    A pipe or a device keeps its mode.
    """
    if key is None:
        key = create_private_key(*args, **kwargs)
    if not isinstance(key, pgpy.PGPKey):
        raise TypeError("key must be a pgpy.PGPKey")
    data = bytes(key) if binary else str(key).encode()
    flags = os.O_WRONLY | os.O_CREAT
    try:
        fd = os.open(path, flags | os.O_EXCL, 0o600)
        is_old_file = False
    except FileExistsError:
        # no O_TRUNC: the old content must survive a failed fchmod
        fd = os.open(path, flags, 0o600)
        is_old_file = stat.S_ISREG(os.fstat(fd).st_mode)
    with open(fd, "wb") as f:
        if is_old_file:
            # the os.open mode does not apply to an existing file
            if hasattr(os, "fchmod"):  # absent on Windows before Python 3.13
                os.fchmod(fd, 0o600)
            f.truncate(0)
        f.write(data)


def create_private_key(name="MyRemailerKey", email=None, expires=None):
    key = pgpy.PGPKey.new(PubKeyAlgorithm.RSAEncryptOrSign, 4096)
    uid = pgpy.PGPUID.new(name, email=email)
    if isinstance(expires, timedelta):
        expires = datetime.now() + expires
    key.add_uid(uid,
                usage={KeyFlags.Sign,
                       KeyFlags.EncryptCommunications},
                hashes=[HashAlgorithm.SHA512,
                        HashAlgorithm.SHA256],
                ciphers=[SymmetricKeyAlgorithm.AES256,
                         SymmetricKeyAlgorithm.Camellia256],
                compression=[CompressionAlgorithm.BZ2,
                             CompressionAlgorithm.ZIP,
                             CompressionAlgorithm.Uncompressed],
                expiry_date=expires)
    return key


def read_key(key_blob):
    key, _ = pgpy.PGPKey.from_blob(key_blob)
    return key


def encrypt_text(key, text, creds=None):
    if not isinstance(key, pgpy.PGPKey):
        key = read_key(key)
    text_message = pgpy.PGPMessage.new(text)
    # encrypt generated key
    encrypted_message = key.encrypt(text_message)
    if creds:
        # sign message
        # the bitwise OR operator '|' is used to add a signature to a PGPMessage.
        encrypted_message |= creds.sign(encrypted_message,
                                        intended_recipients=[key])
    return str(encrypted_message)


class Credentials:
    def __init__(self, path, name=None, email=None, expires=None):
        if path.endswith(".asc") or path.endswith(".txt"):
            binary = False
        else:
            binary = True
        if os.path.exists(path):
            self.load_private(path, binary=binary)
        else:
            name = name or os.path.basename(path).split(".")[0]
            self.private_key = create_private_key(name=name,
                                                  email=email,
                                                  expires=expires)
            if path:
                export_private_key(path, key=self.private_key, binary=binary)

    def load_private(self, path, binary=False):
        if binary:
            with open(path, "rb") as f:
                key_blob = f.read()
        else:
            with open(path, "r") as f:
                key_blob = f.read()
        self.private_key = self.import_key(key_blob)

    @property
    def pubkey(self):
        if not self.private_key:
            return None
        return str(self.private_key.pubkey)

    @staticmethod
    def import_key(key_blob):
        return read_key(key_blob)

    def decrypt(self, encrypted_message):
        message = pgpy.PGPMessage.from_blob(encrypted_message)
        plaintext = self.private_key.decrypt(message).message
        # gpg/remailer messages use binary literal packets -> bytes; normalize
        if isinstance(plaintext, (bytes, bytearray)):
            plaintext = plaintext.decode("utf-8", "replace")
        return plaintext

    def encrypt(self, txt, key=None):
        key = key or self.pubkey
        return encrypt_text(key, txt)

    def sign(self, message, intended_recipients=None):
        return self.private_key.sign(message,
                                     intended_recipients=intended_recipients)

