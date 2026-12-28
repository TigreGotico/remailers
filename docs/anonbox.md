# AnonBox

<!-- agent-hint
covers: AnonBox retrieve and retrieve_by_subject, posting with usenet
source: remailers/aam.py
generated: false
verify: python3 -c 'import re,sys,io,os,contextlib,tempfile;t=open("docs/anonbox.md").read();b=re.findall("```python\n(.*?)```",t,re.S);o=re.findall("```text\n(.*?)```",t,re.S)[0];import usenet;from remailers import Credentials,create_hsub,match_hsub;os.chdir(tempfile.mkdtemp());k=Credentials("ghost.asc");open("bob.pub.asc","w").write(k.pubkey);h=create_hsub("code word");P=[];A=lambda:type("A",(),dict(text=property(lambda s:b"\n".join(s._body).decode()),_body=k.encrypt("meet at noon").encode().split(b"\n"),subject=h))();usenet.UsenetServer=type("S",(),dict(__init__=lambda s,h:None,__enter__=lambda s:s,__exit__=lambda s,*a:None,get_articles=lambda s,g,limit:[A()],post=lambda s,*a:P.append(a)));f=io.StringIO();r=contextlib.redirect_stdout(f);r.__enter__();[exec(c,{}) for c in b];r.__exit__(None,None,None);sys.exit(f.getvalue()!=o+h+" "+o or len(P)!=1 or k.decrypt(P[0][0])!="meet at noon" or not match_hsub(P[0][1],"code word") or P[0][2]!="alt.anonymous.messages")'
see: subjects.md, security.md
-->

`AnonBox` reads `alt.anonymous.messages` and keeps the messages that your key
can read. It has no post method. To post, use `usenet`.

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

With one article that holds `meet at noon` for this key, the output is:

```text
meet at noon
```

`retrieve(limit=50)` reads the latest `limit` articles of the group, so it does
not need `NEWNEWS`. It returns the articles that contain a PGP message that
`Credentials.decrypt` can read.

**A returned article is not proof of encryption or of a sender.** `retrieve`
also returns a PGP message that was never encrypted, because `decrypt` returns
its text with only a `UserWarning`. No signature is checked. Any person can post
an article that `retrieve` returns.

On the returned articles, read `text` only. `subject`, `author` and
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

With `esub_key` set, one article with a 48-character subject that does not start
with 16 hex digits makes the whole call raise `ValueError`. Any person can post such an article.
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
