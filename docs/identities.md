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
| `name` | User ID of a new key. The default is the file name up to the first dot. |
| `email` | Optional e-mail address in the user ID. |
| `expires` | Accepted, but it has no effect: the new key does not expire. |

The user ID is part of the public key. Do not put your real name, your real
address or a revealing file name in it.

## Key properties

- RSA 4096, one primary key that signs and encrypts, no subkey.
- Cipher preferences: AES-256, Camellia-256.
- Hash preferences: SHA-512, SHA-256.
- No passphrase. The file is written with the default file permissions.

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
