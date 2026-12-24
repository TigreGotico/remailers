# Quickstart

<!-- agent-hint
covers: install, identity, encryption, subjects
source: remailers/keys.py, remailers/hsub.py, remailers/esub.py
generated: false
verify: python3 -c 'import re,sys,ast,subprocess,tempfile;f="docs/quickstart.md";t=open(f).read();b=re.findall("```python\n(.*?)```(?:\n\n```text\n(.*?)```)?",t,re.S);I=lambda c:exec(compile(ast.Module([n for n in ast.parse(c).body if isinstance(n,(ast.Import,ast.ImportFrom))],[]),f,"exec"));[I(c) for c,o in b];sys.exit(not any(o for c,o in b) or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=tempfile.mkdtemp()).stdout!=o for c,o in b if o))'
see: identities.md, subjects.md
-->

All steps on this page run offline.

## Install

Use Python 3.11 or 3.12. On Python 3.13 and later, `import remailers` fails
with `ModuleNotFoundError: No module named 'imghdr'`.

```bash
uv venv -p 3.12
uv pip install --prerelease=allow remailers
```

## Make an identity, encrypt and decrypt

```python
from remailers import Credentials

creds = Credentials("ghost.asc", name="ghost")   # makes the file, or loads it
ciphertext = creds.encrypt("meet at noon")

print(creds.pubkey.splitlines()[0])
print(ciphertext.splitlines()[0])
print(creds.decrypt(ciphertext))
```

```text
-----BEGIN PGP PUBLIC KEY BLOCK-----
-----BEGIN PGP MESSAGE-----
meet at noon
```

`ghost.asc` holds the private key. The library does not set a passphrase. On the
disk of a Linux or macOS computer, only your account and the administrator can
read a new file. For Windows, for USB sticks and other drives, and for files
made by remailers 0.1.3a1 or older, see
[key file permissions](identities.md#key-file-permissions).

## Mark a subject

```python
from remailers import create_hsub, match_hsub, create_esub, match_esub

hsub = create_hsub("code word")
esub = create_esub("code word", key="shared secret")

print(len(hsub), match_hsub(hsub, "code word"), match_hsub(hsub, "other"))
print(len(esub), match_esub("code word", "shared secret", esub))
```

```text
48 True False
48 True
```

## Next steps

To build a remailer message, see [remailer chains](using-the-network.md). To
read `alt.anonymous.messages`, see [AnonBox](anonbox.md).

---
[Home](index.md) · [Next →](identities.md)
