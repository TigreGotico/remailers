# Security

<!-- agent-hint
covers: threat model, what is visible, keys, signatures, known faults
source: remailers/
generated: false
verify: python3 -c 'import re,sys,subprocess;t=open("docs/security.md").read();p=re.findall("```python\n(.*?)```\n\n```text\n(.*?)```",t,re.S);sys.exit(not p or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=__import__("tempfile").mkdtemp()).stdout!=o for c,o in p))'
see: tor-email.md, remailer-networks.md
-->

The library encrypts message bodies. It is not an anonymity system. Your
anonymity depends on the servers, the remailers and your own conduct.

## What an observer sees

| Item | Visible to |
| :--- | :--- |
| Body encrypted with `encrypt` | the holder of the private key can read it |
| Recipient key ID in each PGP message | every reader of the message |
| Your IP address on NNTP | the news server and the network |
| NNTP traffic, login and posts | the network: there is no TLS |
| IP address and account on `send_email` | your mail provider |
| Login, password and mail on `send_tor_email` | the Tor exit node |
| Body of a remailer message | the exit remailer, unless you encrypt it to the recipient |
| Time and size of messages | every observer on the path |

A PGP message names the key that decrypts it. All messages to one key can be
linked, and linked to the public key when it is published. The subject scheme
does not change this:

```python
import pgpy
from remailers import Credentials

creds = Credentials("bob.asc")
message = pgpy.PGPMessage.from_blob(creds.encrypt("hi"))
print(message.encrypters == {creds.private_key.fingerprint.keyid})
```

```text
True
```

## Encryption

A new key is RSA 4096 and prefers AES-256. The cipher of a message depends on
the preferences of the recipient key. There is no forward secrecy: a stolen
private key decrypts all older messages. The private key file has no
passphrase.

## Signatures

`Credentials.encrypt` does not sign. `decrypt` does not check a signature, so
a decrypted message does not prove its sender.

`encrypt_text(key, text, creds=creds)` signs the encrypted data and puts the
signature outside the encryption. The signer key ID and fingerprint are then
visible to every person who sees the message. GnuPG 2.4.9 reports this
signature as bad. The ZAX client uses this path.

## Subjects

An hSub has no secret: a person who guesses the subject can confirm the guess.
An eSub needs a shared key and uses MD5 and Blowfish. Neither scheme hides the
posting time, the message size or the sender address. See
[subjects](subjects.md).

## Downloads

The remailer keyring and two nym server keys come over plain HTTP, and the
library does not check them. Stats posts are not authenticated. An attacker can
give you a key that the attacker owns.

## Limits of remailer chains

- One honest remailer in a chain hides the link between you and the recipient
  from the others. A chain does not protect you from an observer of the whole
  network, who can compare time and size.
- Type-I messages have variable size. The library does no padding and no dummy
  messages. `latent` asks the exit remailer for a delay only.
- Few users mean a small group to hide in.
- Writing style and details in the text can identify you.
- A compromised computer reveals the keys and the text.

## Input from strangers

Anyone can post to `alt.anonymous.messages`. With `esub_key` set, one crafted
subject stops `retrieve_by_subject`. See [AnonBox](anonbox.md).
`build_message` accepts line breaks in headers.

---
[← Nym servers](zax-nyms.md) · [Home](index.md) · [Next →](api-reference.md)
