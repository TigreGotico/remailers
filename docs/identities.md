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
| `name` | User ID of a new key. The default is the file name up to the first dot. On Windows, always set it: for a path with backslashes, the default includes the folders. |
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

A person who can read the key file can read your messages and sign as you.

### Linux and macOS

A new key file has mode 0600: only your account and the administrator can read
it. A file made by remailers 0.1.3a1 or older can be open to other accounts, and
`Credentials` does not change the mode of a file that it loads. Check your file:

```bash
ls -l id.asc
```

The line must start with `-rw-------`. With other letters after `-rw`, as in
`-rw-r--r--`, other accounts can read the file. Close it:

```bash
chmod 600 id.asc
```

`chmod` does not undo an earlier read. If other people use the computer,
[replace the key](security.md#replace-a-key).

### Windows

Mode 0600 has no effect on Windows: the folder decides who can read the file.
Keep the key in a folder that only your account can open.

### Write over a file

`Credentials` never writes over a file. `export_private_key` does, and sets mode
0600 first. If it cannot set the mode, for example on a file of another user, it
raises `PermissionError` and does not change the file. It writes ASCII armor
unless you set `binary=True`, whatever the file name is.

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
