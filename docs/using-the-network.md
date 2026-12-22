# Remailer chains

<!-- agent-hint
covers: final_request, wrap_encrypted, build_chain, GPGKeyring, send_chain
source: remailers/cypherpunk.py, remailers/gpg.py
generated: false
verify: python3 -c 'import re,sys,subprocess;t=open("docs/using-the-network.md").read();p=re.findall("```python\n(.*?)```\n\n```text\n(.*?)```",t,re.S);sys.exit(not p or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=__import__("tempfile").mkdtemp()).stdout!=o for c,o in p))'
see: remailer-networks.md, tor-email.md, security.md
-->

`build_chain` nests one PGP layer for each remailer. This example uses two
local keys in place of remailer keys, so it runs offline.

```python
from remailers import Credentials, build_chain

entry = Credentials("entry.asc")
exit_ = Credentials("exit.asc")

message, first = build_chain(
    hops=[("entry@example.org", entry.private_key.pubkey),
          ("exit@example.org", exit_.private_key.pubkey)],
    dest="bob@example.org",
    body="hello Bob",
    latent="+2:00",
)

def open_layer(creds, block):
    return creds.decrypt(block.split("\n", 3)[3])

outer = open_layer(entry, message)
print(first)
print(outer.splitlines()[:2])
print(open_layer(exit_, outer.split("\n", 3)[3]))
```

```text
entry@example.org
['::', 'Anon-To: exit@example.org']
::
Anon-To: bob@example.org
Latent-Time: +2:00

hello Bob
```

The exit remailer reads the last block, so it sees the body. To hide the body
from it, encrypt the body to the recipient key first.

## Arguments

`build_chain(hops, dest=None, anon_post_to=None, body="", latent=None,
encrypt=None)` returns `(message, entry_address)`.

- `hops` is a list of `(address, recipient)` pairs, from entry to exit.
- Give `dest` for an e-mail address, or `anon_post_to` for a news group. The
  exit remailer must have the `post` flag for a news group.
- `latent` is added to the last block only.
- `encrypt(recipient, text)` makes each layer. The default uses `PGPy`.

`final_request(..., extra_headers=...)` makes the last block with more headers.
`build_chain` has no `extra_headers` argument. `wrap_encrypted(key, inner)`
makes one layer.

The library does no padding, no delays of its own, no dummy messages and no
reply blocks.

## Real remailer keys need GnuPG

Remailers can publish DSA keys with ElGamal subkeys. `PGPy` cannot encrypt to
them and raises `NotImplementedError`. Use `GPGKeyring`, which runs the `gpg`
program in a temporary home directory. Each recipient is then an address:

```python
from remailers import build_chain, GPGKeyring
from remailers.network import fetch_keyring_blob, fetch_live_remailers

remailers = fetch_live_remailers()
with GPGKeyring(fetch_keyring_blob()) as gpg:
    known = set(gpg.recipients())
    chain = [r for r in remailers
             if r.is_cpunk and r.accepts_pgp and r.address in known][:3]
    message, entry = build_chain([(r.address, r.address) for r in chain],
                                 dest="bob@example.org", body="hello",
                                 encrypt=gpg.encrypt)
```

`GPGKeyring` trusts every key in the keyring (`--trust-model always`). The
keyring comes over plain HTTP. See
[remailer networks](remailer-networks.md#keys).

## Send

Mail the message to the entry remailer. Do not post it to a news group: a news
server does not route it.

```python
from remailers.cypherpunk import send_chain

message = open("message.txt").read()
send_chain(message, "entry@example.org",
           user="account@example.org", password="password",
           host="smtp.example.org", port=465)
```

`send_chain` uses `SMTP_SSL`. Your mail provider learns your account, your IP
address and the address of the entry remailer. With `tor=True`, it uses
`send_tor_email`, which has no TLS. Read [email and Tor](tor-email.md) first.

## Before you send

1. Read current stats and a current keyring.
2. Check the key fingerprints with a second source.
3. Use remailers from different operators.
4. Encrypt the body to the recipient.
5. Remove data that identifies you from the body.

---
[← Remailer networks](remailer-networks.md) · [Home](index.md) · [Next →](tor-email.md)
