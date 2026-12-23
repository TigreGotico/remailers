# remailers

<!-- agent-hint
covers: PGP identities, hashed and encrypted subjects, Type-I remailer chains, alt.anonymous.messages, SOCKS SMTP, nym server client
source: remailers/
generated: false
verify: python3 -c 'import re,sys,ast,subprocess,tempfile;f="README.md";t=open(f).read();b=re.findall("```python\n(.*?)```(?:\n\n```text\n(.*?)```)?",t,re.S);I=lambda c:exec(compile(ast.Module([n for n in ast.parse(c).body if isinstance(n,(ast.Import,ast.ImportFrom))],[]),f,"exec"));[I(c) for c,o in b];sys.exit(not any(o for c,o in b) or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=tempfile.mkdtemp()).stdout!=o for c,o in b if o))'
see: docs/index.md, docs/security.md
-->

`remailers` is a Python toolkit for Type-I (Cypherpunk) remailers. It makes
PGP keys, hashed subjects and nested remailer messages, reads
`alt.anonymous.messages` through [`usenet`](https://github.com/TigreGotico/usenet),
and sends email directly or through a Tor SOCKS proxy.

> **The library does not make you anonymous by itself.** NNTP connections have
> no TLS and no proxy. `send_tor_email` does not use TLS. `send_email` uses TLS
> but does not check the server certificate. Read
> [security](docs/security.md) before you send real data.

## Install

Python 3.9 to 3.12. On Python 3.13 and later, `import remailers` fails,
because `PGPy` imports the removed module `imghdr`.

```bash
uv venv -p 3.12
uv pip install --prerelease=allow remailers
```

Use Python 3.11 or 3.12. On Python 3.13 and later the import fails, because the
dependency PGPy needs the `imghdr` module, which Python 3.13 removed.

## Quickstart

This example runs offline.

```python
from remailers import Credentials, create_hsub, match_hsub

creds = Credentials("my_key.asc", name="ghost")
ciphertext = creds.encrypt("meet at noon")
subject = create_hsub("evil dolphin captain")

print(creds.decrypt(ciphertext))
print(match_hsub(subject, "evil dolphin captain"))
```

```text
meet at noon
True
```

`my_key.asc` holds the private key without a passphrase. Protect the file.

## Documentation

| Page | Contents |
| :--- | :--- |
| [Index](docs/index.md) | reading order |
| [Quickstart](docs/quickstart.md) | identity, subjects, encryption |
| [AnonBox](docs/anonbox.md) | read `alt.anonymous.messages` |
| [Remailer chains](docs/using-the-network.md) | build and send a Type-I message |
| [Security](docs/security.md) | what is protected and what is not |
| [API reference](docs/api-reference.md) | functions and classes |

## License

Apache-2.0.
