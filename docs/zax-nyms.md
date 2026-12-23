# Nym servers

<!-- agent-hint
covers: ZAX, IsNotMyName, MixNym, Thinhose
source: remailers/zax/__init__.py
generated: false
verify: python3 -c 'import re,sys,os,tempfile;t=open("docs/zax-nyms.md").read();c=re.findall("```python\n(.*?)```",t,re.S)[0];import requests,remailers.zax as z;os.chdir(tempfile.mkdtemp());K=z.Credentials("server.asc");U=[];S=[];requests.get=lambda u,**k:(U.append(u),type("R",(),dict(status_code=200,text=K.pubkey)))[1];z.send_email=lambda *a,**k:S.append((k["destinatary"],K.decrypt(k["contents"])));exec(c,{});r=re.findall(r"^\| `(\w+)` \| `(.*?)` \| `(http.*?)` \|",t,re.M);sys.exit(len(r)!=3 or any((getattr(z,n).domain,getattr(z,n).key_url)!=(d,k) for n,d,k in r) or U!=[r[0][2]] or [s[0] for s in S]!=["config@"+r[0][1],"send@"+r[0][1]] or "Nym-Commands: create" not in S[0][1] or "To: bob@example.org" not in S[1][1])'
see: security.md
-->

A nym server keeps a pseudonymous mail address and the public key of its owner.
The `remailers.zax` client is experimental. It has no tests against a server,
and the built-in servers can be out of service.

## How a nym server works

1. You send your public key and a name to the server.
2. The server keeps the key and gives you the address `<name>@<domain>`.
3. Mail that you send through the server leaves with the nym address as sender.
4. Mail to the nym address goes to the server. How it reaches you depends on the
   server.

## What the operator can see

A nym server is a trusted party. The operator can:

- read your registration, with your public key and your nym;
- read the mail that you send through the server, unless you encrypt it to the
  recipient first;
- read replies that the sender did not encrypt to your key;
- link the nym to the mail account that you register from, and to your IP address
  when your mail provider writes it into the mail headers.

Use a server whose operator you trust. Register from an account that does not
identify you, over a [chain of remailers](using-the-network.md). The client in
this library cannot do that: it sends directly.

## Limits

- `register_by_email` and `remail_by_email` send with `send_email`, directly
  over the Internet. The server certificate of your mail provider is
  [checked](tor-email.md#server-certificate), and these methods take no
  `ssl_context`. Your mail provider and the nym server see your mail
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
