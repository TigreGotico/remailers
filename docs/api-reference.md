# API reference

<!-- agent-hint
covers: public functions and classes
source: remailers/__init__.py, remailers/mail.py, remailers/network.py, remailers/zax/
generated: false
verify: python3 -c 'import re,sys;t=open("docs/api-reference.md").read();b=re.findall("```python\n(.*?)```",t,re.S);[compile(c,"docs/api-reference.md","exec") for c in b];[exec(l) for c in b for l in re.findall("^(?:from [a-z_.]+ import [^(\n]+|import [a-z_., ]+)$",c,re.M)];sys.exit(not b)'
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
| `remailers.cypherpunk.send_chain` | `(message, entry_address, user, password, host="mail.smtp2go.com", port=465, tor=False)` |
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
