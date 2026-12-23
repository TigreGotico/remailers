# API reference

<!-- agent-hint
covers: public functions and classes
source: remailers/__init__.py, remailers/mail.py, remailers/network.py, remailers/zax/
generated: false
verify: python3 -c 'import re,sys,inspect,importlib,functools;t=open("docs/api-reference.md").read();exec(re.findall("```python\n(.*?)```",t,re.S)[0]);R=re.findall(r"^\| `([\w.]+)` \| `\((.*?)\)",t,re.M);M=lambda n:importlib.import_module(n.rpartition(".")[0]) if n.startswith("remailers.") else importlib.import_module("remailers");O=lambda n:getattr(M(n),n.rpartition(".")[2]) if n.startswith("remailers.") else functools.reduce(getattr,n.split("."),M(n));D=lambda n,s:eval("dict("+", ".join(p if "=" in p else p+"=inspect._empty" for p in s.split(", ") if p)+")",dict(vars(sys.modules[O(n).__module__]),inspect=inspect));G=lambda n:{k:p.default for k,p in inspect.signature(O(n)).parameters.items() if k!="self"};sys.exit(len(R)<15 or any(list(D(n,s).items())!=list(G(n).items()) for n,s in R))'
see: index.md
-->

## Package

```python
from remailers import (match_esub, create_esub, match_hsub, create_hsub,
                       Credentials, AnonBox, Remailer, fetch_live_remailers,
                       parse_stats, build_chain, final_request, wrap_encrypted,
                       GPGKeyring, gpg_available, __version__)
```

| Name | Signature | Page |
| :--- | :--- | :--- |
| `create_hsub` | `(text, iv=None, hsublen=48) -> str` | [Subjects](subjects.md) |
| `match_hsub` | `(hsub, subject) -> bool` | [Subjects](subjects.md) |
| `create_esub` | `(text, key, iv=None) -> str` | [Subjects](subjects.md) |
| `match_esub` | `(text, key, esub) -> bool` | [Subjects](subjects.md) |
| `Credentials` | `(path, name=None, email=None, expires=None)` | [Identities](identities.md) |
| `AnonBox` | `(creds, usenet_server, esub_key=None)` | [AnonBox](anonbox.md) |
| `AnonBox.retrieve` | `(limit=50)` | [AnonBox](anonbox.md) |
| `AnonBox.retrieve_by_subject` | `(subject, limit=200, esubs=True, hsubs=True)` | [AnonBox](anonbox.md) |
| `Remailer` | `name, address, capabilities, latency, uptime`, `supports(cap)`, `email`, `is_cpunk`, `accepts_pgp`, `can_post` | [Networks](remailer-networks.md) |
| `parse_stats` | `(text) -> list[Remailer]` | [Networks](remailer-networks.md) |
| `fetch_live_remailers` | `(server="paganini.bofh.team", limit=12)` | [Networks](remailer-networks.md) |
| `final_request` | `(dest=None, anon_post_to=None, body="", latent=None, extra_headers=None)` | [Chains](using-the-network.md) |
| `wrap_encrypted` | `(remailer_key, inner)` | [Chains](using-the-network.md) |
| `build_chain` | `(hops, dest=None, anon_post_to=None, body="", latent=None, encrypt=None)` | [Chains](using-the-network.md) |
| `GPGKeyring` | `(keyring_blob, gpg_bin=None)`, `recipients()`, `encrypt(recipient, text)`, `close()` | [Chains](using-the-network.md) |
| `gpg_available` | `() -> bool` | [Chains](using-the-network.md) |

## Submodules

| Name | Signature |
| :--- | :--- |
| `remailers.cypherpunk.send_chain` | `(message, entry_address, user, password, host="mail.smtp2go.com", port=465, tor=False, ssl_context=None)` |
| `remailers.network.fetch_keyring_blob` | `(url=KEYRING_URL, timeout=20) -> str` |
| `remailers.network.load_keyring` | `(blob) -> {email: PGPKey}` |
| `remailers.network.key_for` | `(remailer, keyring)`, returns `None` when there is no key |
| `remailers.keys` | `create_private_key`, `export_private_key`, `read_key`, `encrypt_text` |
| `remailers.utils.generate_iv` | `(length=8) -> bytes`, from `os.urandom` |
| `remailers.mail` | see [Email and Tor](tor-email.md) |
| `remailers.zax` | see [Nym servers](zax-nyms.md) |

`AnonBox` catches `PGPError` and `ValueError` from decryption and skips that
article.

---
[← Security](security.md) · [Home](index.md)
