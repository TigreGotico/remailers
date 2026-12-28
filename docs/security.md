# Security

<!-- agent-hint
covers: threat model, what is visible, keys, signatures, known faults
source: remailers/
generated: false
verify: python3 -c 'import re,sys,ast,subprocess,tempfile;f="docs/security.md";t=open(f).read();b=re.findall("```python\n(.*?)```(?:\n\n```text\n(.*?)```)?",t,re.S);I=lambda c:exec(compile(ast.Module([n for n in ast.parse(c).body if isinstance(n,(ast.Import,ast.ImportFrom))],[]),f,"exec"));[I(c) for c,o in b];sys.exit(not any(o for c,o in b) or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=tempfile.mkdtemp()).stdout!=o for c,o in b if o))'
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
| Login, password and mail on `send_email` | your mail provider. TLS protects them on the way, and the [server certificate is checked](tor-email.md#server-certificate) |
| Login, password and mail on `send_email(..., ssl=False)` | the network: there is no TLS |
| Your nym, your account and your messages on a nym server | the operator. See [nym servers](zax-nyms.md#what-the-operator-can-see) |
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
passphrase, so only its
[permissions](identities.md#key-file-permissions) protect it.

### Replace a key

Change your key at intervals, to limit the loss. Change it immediately if another
person can have read the file.

1. Upgrade to a release after 0.1.3a1, in the environment of each program that
   uses the key. Older releases can make a key file that other accounts can read.
   The second command shows the version:

   ```bash
   uv pip install -U --prerelease=allow remailers
   uv pip show remailers
   ```

2. Make a key in Python, with a file name that does not exist, as in the example
   after these steps. With the old file name, the library loads the old key.
   Then [check the permissions](identities.md#key-file-permissions) of the new
   file.
3. Give the public key, which the example prints, to your contacts. Tell them to
   stop using the old key. Never send the key file: it holds the private key.
4. Use the new file name in your programs, and restart them. If a program uses the name of a
   deleted file, the library makes one more key and gives no error.
5. Decrypt the old messages with the old key file, as in the last example. Save
   the text that you want to keep. After step 6, you cannot decrypt these
   messages.
6. Delete the old private key and its copies, also on USB sticks and in backups.

Example for step 2:

```python
from remailers import Credentials

creds = Credentials("ghost2.asc", name="ghost")
print(creds.pubkey)
```

Example for step 5. It prints the text of one encrypted message, `message.asc`.
`ghost.asc` is the path of the old key file. If the folder has no file with that
name, the library makes a new key, which cannot decrypt the message:

```python
from remailers import Credentials

old = Credentials("ghost.asc")
with open("message.asc") as f:
    print(old.decrypt(f.read()))
```

After step 6, a person who takes your computer cannot decrypt messages that were
recorded for the old key. A person who copied the old key before can decrypt
them. The library does not replace or delete keys automatically.

## Signatures

`Credentials.encrypt` does not sign. `decrypt` does not check a signature, so
a decrypted message does not prove its sender. `decrypt` also returns the text
of a PGP message that was never encrypted, with only a `UserWarning`.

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

## Timing and intersection attacks

- **Timing**: when one message goes into a remailer and one message of the same
  size comes out soon after, an observer can link the two.
- **Intersection**: an observer notes who was active each time a message came
  out. Over many messages, the list of possible senders gets shorter.

These steps make both attacks harder. They do not stop them:

- Send at irregular times, not as an immediate answer to a message.
- Use remailers with the `latent` and `reord` flags, and set `latent`.
- Do not use one pseudonym for a long time.
- Do not send messages of a size that only you use.

## Input from strangers

Anyone can post to `alt.anonymous.messages`. With `esub_key` set, one crafted
subject stops `retrieve_by_subject`. See [AnonBox](anonbox.md).
`build_message` accepts line breaks in headers.

---
[← Nym servers](zax-nyms.md) · [Home](index.md) · [Next →](api-reference.md)
