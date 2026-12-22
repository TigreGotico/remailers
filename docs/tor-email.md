# Email and Tor

<!-- agent-hint
covers: send_email, send_tor_email, TorSMTP, SocksSMTP, build_message
source: remailers/mail.py
generated: false
verify: python3 -c 'import re,sys,subprocess;t=open("docs/tor-email.md").read();p=re.findall("```python\n(.*?)```\n\n```text\n(.*?)```",t,re.S);sys.exit(not p or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=__import__("tempfile").mkdtemp()).stdout!=o for c,o in p))'
see: security.md
-->

## Which function uses TLS

| Function or class | Transport |
| :--- | :--- |
| `send_email(..., ssl=True)` | TLS from the start (`SMTP_SSL`), default port 465 |
| `send_email(..., ssl=False)` | plain SMTP, no `STARTTLS` |
| `send_tor_email` | plain SMTP through Tor, no `STARTTLS`, default port 465 |
| `TorSMTP`, `SocksSMTP` | plain SMTP unless you call `starttls()` |

`send_tor_email` sends your login, your password and the message without TLS
from the Tor exit node to the mail server. The exit node can read them. Its
default port, 465, expects TLS from the start, so a server that follows this
convention does not complete the connection.

The SMTP greeting (`EHLO`) holds the host name of your computer, or its
address. This goes through Tor to the server and identifies the computer. A
login also identifies your account.

## build_message

```python
from remailers.mail import build_message

print(repr(build_message("a@example.org", ["b@example.org"], "hi", "body")))
```

```text
'From: a@example.org\r\nTo: b@example.org\r\nSubject: hi\r\n\r\nbody\r\n'
```

It does not remove line breaks from the arguments. A subject that holds a line
break adds headers. Do not pass untrusted text as an address or a subject.

## Send through Tor with STARTTLS

To use Tor with TLS, use `TorSMTP` with a server that offers `STARTTLS`, and
set the `EHLO` name yourself. This needs a Tor SOCKS port on `127.0.0.1:9050`.

```python
import ssl
from remailers.mail import TorSMTP, build_message

smtp = TorSMTP("smtp.example.org", port=587, tor_port=9050)
smtp.local_hostname = "localhost"
smtp.starttls(context=ssl.create_default_context())
smtp.login("account@example.org", "password")
smtp.sendmail("account@example.org", ["bob@example.org"],
              build_message("account@example.org", ["bob@example.org"],
                            "subject", "body"))
smtp.quit()
```

The constructor connects, so it fails when Tor does not run. Host names are
resolved through the proxy.

## Signatures of the functions

```text
send_email(user, pswd, destinatary, subject, contents,
           host="mail.smtp2go.com", port=465, ssl=True)
send_tor_email(user, pswd, destinatary, subject, contents,
               host="mail.smtp2go.com", port=465)
TorSMTP(host, port=25, timeout, source_address, socket_options, tor_port=9050)
```

`send_tor_email` has no `tor_port` argument. `mail2news` raises
`NotImplementedError`.

---
[← Remailer chains](using-the-network.md) · [Home](index.md) · [Next →](zax-nyms.md)
