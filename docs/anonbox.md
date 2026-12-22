# AnonBox

<!-- agent-hint
covers: AnonBox retrieve and retrieve_by_subject, posting with usenet
source: remailers/aam.py
generated: false
verify: python3 -c 'import re,sys;t=open("docs/anonbox.md").read();b=re.findall("```python\n(.*?)```",t,re.S);[compile(c,"docs/anonbox.md","exec") for c in b];[exec(l) for c in b for l in re.findall("^(?:from [a-z_.]+ import [^(\n]+|import [a-z_., ]+)$",c,re.M)];sys.exit(not b)'
see: subjects.md, security.md
-->

`AnonBox` reads `alt.anonymous.messages` and keeps the messages that your key
decrypts. It has no post method. To post, use `usenet`.

The NNTP connection has no TLS and no proxy. The news server and the network
see your IP address, what you read and what you post.

## Retrieve

```python
from usenet import UsenetServer
from remailers import Credentials, AnonBox

creds = Credentials("ghost.asc")
inbox = AnonBox(creds, UsenetServer("news.example.org"))

for article in inbox.retrieve(limit=50):
    print(article.text)                    # decrypted
```

`retrieve(limit=50)` reads the latest `limit` articles of the group, so it does
not need `NEWNEWS`. It returns the articles that contain a PGP message that
your key decrypts. On these articles, read `text` only. `subject`, `author` and
`date` raise `AttributeError`, because the connection is closed.

## Retrieve by subject

```python
from usenet import UsenetServer
from remailers import Credentials, AnonBox

inbox = AnonBox(Credentials("ghost.asc"), UsenetServer("news.example.org"),
                esub_key="shared secret")
for article in inbox.retrieve_by_subject("code word", limit=200):
    print(article.subject, article.text)
```

A subject matches when it is equal to the text, when it is an hSub of the text,
or, with `esub_key`, when it is an eSub of the text. `hsubs=False` and
`esubs=False` turn a test off.

With `esub_key` set, one article with a 48-character subject that is not hex
makes the whole call raise `ValueError`. Any person can post such an article.
Use `esubs=False` to prevent this.

## Post

```python
from usenet import UsenetServer
from remailers import Credentials, create_hsub

recipient_pubkey = open("bob.pub.asc").read()
creds = Credentials("ghost.asc")

ciphertext = creds.encrypt("meet at noon", key=recipient_pubkey)
with UsenetServer("news.example.org") as server:
    server.post(ciphertext, create_hsub("code word"), "alt.anonymous.messages")
```

`post` sets `From` to `Anonymous User <anonymous@example.com>` when you give no
sender. The server can add its own headers. Whether a server accepts a post
without an account is its own policy. See the
[`usenet` server page](https://github.com/TigreGotico/usenet/blob/dev/docs/servers.md).

---
[← Subjects](subjects.md) · [Home](index.md) · [Next →](remailer-networks.md)
