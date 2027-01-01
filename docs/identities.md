# Identities

<!-- agent-hint
covers: Credentials, key files, key generation, encrypt, decrypt, sign
source: remailers/keys.py
generated: false
verify: python3 -c 'import re,sys,ast,subprocess,tempfile;f="docs/identities.md";t=open(f).read();b=re.findall("```python\n(.*?)```(?:\n\n```text\n(.*?)```)?",t,re.S);I=lambda c:exec(compile(ast.Module([n for n in ast.parse(c).body if isinstance(n,(ast.Import,ast.ImportFrom))],[]),f,"exec"));[I(c) for c,o in b];sys.exit(not any(o for c,o in b) or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=tempfile.mkdtemp()).stdout!=o for c,o in b if o))'
see: quickstart.md, security.md
-->

A `Credentials` object holds one PGP private key.

```python
import os
from remailers import Credentials

creds = Credentials("id.asc", name="ghost", email="ghost@example.org")
again = Credentials("id.asc")            # loads the same key

print(creds.private_key.key_size, creds.private_key.is_protected)
print(again.pubkey == creds.pubkey)
print(os.path.exists("id.asc"))
```

```text
4096 False
True
True
```

## Arguments

`Credentials(path, name=None, email=None, expires=None)`

| Argument | Use |
| :--- | :--- |
| `path` | Key file. `.asc` and `.txt` are ASCII-armored. Other names are binary. |
| `name` | User ID of a new key. The default is the file name up to the first dot, without the folder names. On Windows, `C:\Users\realname\keys\id.asc` gives `id`; on Linux and macOS, `/home/alice/keys/id.asc` gives `id`. Set it to choose a different user ID. |
| `email` | Optional e-mail address in the user ID. |
| `expires` | Accepted, but it has no effect: the new key does not expire. |

The user ID is part of the public key. Do not put your real name, your real
address or a revealing file name in it.

## Key properties

- RSA 4096, one primary key that signs and encrypts, no subkey.
- Cipher preferences: AES-256, Camellia-256.
- Hash preferences: SHA-512, SHA-256.
- No passphrase. See [key file permissions](#key-file-permissions).

## Key file permissions

A person who can read the key file can read your messages and sign as you. If
another person can have read it, [replace the key](security.md#replace-a-key).

FAT and exFAT drives, for example most USB sticks, do not limit who reads a
file, and you get no error. On Linux, an NTFS drive or a network (SMB) drive can
do the same. Keep the key on the disk of the computer. A person who takes a
drive can read a key on it.

### Linux and macOS

On a drive that keeps file modes, a new key file has mode 0600: only your account
and the administrator can read it.

A file made by remailers 0.1.3a1 or older can be open to other accounts, and
`Credentials` does not change the mode of a file that it loads. Check your file:

```bash
ls -l id.asc
```

The line must start with `-rw-------`. The last six of these ten characters are
the rights of other accounts. If one of the six is a letter, as in `-rw-r--r--`,
close the file:

```bash
chmod 600 id.asc
```

Run `ls -l` again. If the line did not change, another account owns the file, or
the drive has no file modes.

`chmod` does not undo an earlier read. If other people use the computer,
[replace the key](security.md#replace-a-key).

### Windows

The library cannot limit who reads the file on Windows: the folder decides.
Keep the key in a folder that only your account can open, for example in your
user folder, `C:\Users\<your name>`.

### Write over a file

`Credentials` loads the key from an existing path, including a pipe that holds
a key, and does not write to it.
`export_private_key(path, key=None, binary=False)` replaces the content, and the
old key is lost. `key` must be a `pgpy.PGPKey`, for example
`creds.private_key`; another object raises `TypeError` and does not change the
file. Without `key`, the function makes a new key.

The function writes ASCII armor unless you set `binary=True`. Do not set it for
an `.asc` or `.txt` file, because `Credentials` cannot load the result.

On Linux and macOS, it sets mode 0600 before it writes. If the system refuses,
for example for a file of another user or a read-only file, it raises
`PermissionError` and does not change the file. A pipe or a device keeps its
mode.

## Methods

| Member | Result |
| :--- | :--- |
| `pubkey` | ASCII-armored public key |
| `encrypt(text, key=None)` | armored message, to your own key or to `key` |
| `decrypt(message)` | plain text. It does not check a signature. |
| `sign(message, intended_recipients=None)` | a `PGPy` signature object |
| `private_key` | the `pgpy.PGPKey` |

`remailers.keys` also has `create_private_key`, `export_private_key`,
`read_key` and `encrypt_text(key, text, creds=None)`. With `creds`,
`encrypt_text` adds a signature. See [security](security.md#signatures).

---
[← Quickstart](quickstart.md) · [Home](index.md) · [Next →](subjects.md)
