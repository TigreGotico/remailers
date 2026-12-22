# Email and Tor

<!-- agent-hint
covers: send_email, send_tor_email, TorSMTP, SocksSMTP, build_message
source: remailers/mail.py
generated: false
verify: python3 -c 'import re,sys,ast,subprocess,tempfile;f="docs/tor-email.md";t=open(f).read();b=re.findall("```python\n(.*?)```(?:\n\n```text\n(.*?)```)?",t,re.S);I=lambda c:exec(compile(ast.Module([n for n in ast.parse(c).body if isinstance(n,(ast.Import,ast.ImportFrom))],[]),f,"exec"));[I(c) for c,o in b];sys.exit(not any(o for c,o in b) or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=tempfile.mkdtemp()).stdout!=o for c,o in b if o))'
see: security.md
-->

## Which function uses TLS

| Function or class | Transport |
| :--- | :--- |
| `send_email(..., ssl=True)` | TLS from the start (`SMTP_SSL`), **no certificate check**, default port 465 |
| `send_email(..., ssl=False)` | plain SMTP, no `STARTTLS` |
| `send_tor_email` | plain SMTP through Tor, no `STARTTLS`, default port 465 |
| `TorSMTP`, `SocksSMTP` | plain SMTP unless you call `starttls()` |

**`send_email` does not check the server certificate.** It uses the default
`smtplib` context, which accepts every certificate and every host name. An
active attacker on the network path can read your login, your password and the
mail. `send_email` has no option that turns the check on. For a checked
connection, use `smtplib.SMTP_SSL` with `context=ssl.create_default_context()`
and send the result of [`build_message`](#build_message).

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

## Set up Tor

`TorSMTP` and `send_tor_email` connect to a Tor SOCKS port on `127.0.0.1`. The
library does not start Tor.

1. Install Tor and start it: run `tor`, or start the service of your system.
2. Check the SOCKS port in `torrc`, for example `/etc/tor/torrc`:

   ```text
   SocksPort 127.0.0.1:9050
   ```

   `SocksPort 9050` is the default of Tor. After a change, restart Tor.
3. Check the connection. The answer says if the request came through Tor:

   ```bash
   curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org/api/ip
   ```

When nothing listens on the port, the library raises
`socks.ProxyConnectionError` with the text `Connection refused`. Start Tor, or
give the port of your `SocksPort` line as `tor_port` to `TorSMTP`.

## Send through Tor with STARTTLS

To use Tor with TLS, use `TorSMTP` with a server that offers `STARTTLS`, and
set the `EHLO` name yourself. `ssl.create_default_context()` checks the server
certificate.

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

The constructor connects, so it fails when [Tor](#set-up-tor) does not run. Host names are
resolved through the proxy.

## Signatures of the functions

```text
send_email(user, pswd, destinatary, subject, contents,
           host="mail.smtp2go.com", port=465, ssl=True)
send_tor_email(user, pswd, destinatary, subject, contents,
               host="mail.smtp2go.com", port=465)
TorSMTP(host, port=25, timeout, source_address, socket_options, tor_port=9050)
```

`send_tor_email` has no `tor_port` argument. It always uses port 9050.

A mail2news gateway is a mail address that posts the mail it gets to a news
group. The function `mail2news` raises `NotImplementedError`: the library has no
gateway client.

---
[← Remailer chains](using-the-network.md) · [Home](index.md) · [Next →](zax-nyms.md)
