# Nym servers

<!-- agent-hint
covers: ZAX, IsNotMyName, MixNym, Thinhose
source: remailers/zax/__init__.py
generated: false
verify: python3 -c 'import re,sys;t=open("docs/zax-nyms.md").read();b=re.findall("```python\n(.*?)```",t,re.S);[compile(c,"docs/zax-nyms.md","exec") for c in b];[exec(l) for c in b for l in re.findall("^(?:from [a-z_.]+ import [^(\n]+|import [a-z_., ]+)$",c,re.M)];sys.exit(not b)'
see: security.md
-->

A nym server keeps a pseudonymous mail address and the public key of its owner.
The `remailers.zax` client is experimental. It has no tests against a server,
and the built-in servers can be out of service.

## Limits

- `register_by_email` and `remail_by_email` send with `send_email`, directly
  over the Internet. Your mail provider and the nym server see your mail
  account and IP address. The client does not use a remailer chain or Tor.
- The client creates no reply block, so it sets up no path for replies.
- The constructor downloads the key of the nym server. For `IsNotMyName` and
  `MixNym` the address is plain HTTP. The key is not checked.
- The messages carry a signature that GnuPG 2.4.9 reports as a bad signature.
  See [security](security.md#signatures). A server that checks signatures
  refuses them.
- `remail_by_email` puts no empty line between the headers and the body of the
  inner message.
- The client reads no answer from the server.

## Use

```python
from remailers import Credentials
from remailers.zax import IsNotMyName

creds = Credentials("nym.asc", name="ghost", email="ghost@is-not-my.name")
nym = IsNotMyName(credentials=creds, alias="ghost")     # downloads the server key

nym.register_by_email("account@example.org", "password",
                      headers={"Remailer-Version": "0.4"})
nym.remail_by_email("account@example.org", "password",
                    "bob@example.org", subject="hello", body="text")
```

Without `credentials`, the client makes or loads `<alias>@<domain>.asc` in the
current directory.

## Servers

| Class | Domain | Key address |
| :--- | :--- | :--- |
| `IsNotMyName` | `is-not-my.name` | `http://is-not-my.name/key.asc` |
| `MixNym` | `mixnym.net` | `http://remailer.paranoici.org/nymphet.asc` |
| `Thinhose` | `nym.thinhose.net` | `https://thinhose.net/key.asc` |

For another server, make a subclass of `ZAX` and set `domain` and `key_url`.

## Members

| Member | Action |
| :--- | :--- |
| `register_by_email(email, password, headers=None)` | sends `Nym-Commands: create` with your public key to `config@<domain>` |
| `remail_by_email(email, password, destinatary, subject, body, headers=None)` | sends a message to `send@<domain>` |
| `get_key_by_email(email, password)` | sends an empty mail to `remailer-key@<domain>` |
| `get_nym_pubkey()` | class method. Downloads the key once and keeps it in `_pubkey`. |

---
[← Email and Tor](tor-email.md) · [Home](index.md) · [Next →](security.md)
