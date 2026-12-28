# remailers documentation

<!-- agent-hint
covers: reading order of the documentation
source: docs/
generated: false
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9_-]*\.md)' docs/index.md | tr -d '()' | sort -u) && python3 -c 'import re,sys,ast,subprocess,tempfile;f="docs/index.md";t=open(f).read();b=re.findall("```python\n(.*?)```(?:\n\n```text\n(.*?)```)?",t,re.S);I=lambda c:exec(compile(ast.Module([n for n in ast.parse(c).body if isinstance(n,(ast.Import,ast.ImportFrom))],[]),f,"exec"));[I(c) for c,o in b];sys.exit(not any(o for c,o in b) or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=tempfile.mkdtemp()).stdout!=o for c,o in b if o))'
see: ../README.md
-->

`remailers` builds PGP-encrypted messages for Type-I remailers and for
`alt.anonymous.messages`.

**Encryption protects the message body. It does not hide your IP address, and
it does not hide which key a message is for.** See [security](security.md).

```bash
uv venv -p 3.12
uv pip install --prerelease=allow remailers
```

```python
from remailers import build_chain, Credentials

exit_key = Credentials("exit.asc").private_key.pubkey
message, entry = build_chain([("exit@example.org", exit_key)],
                             dest="bob@example.org", body="hello")
print(entry)
print(message.splitlines()[:2])
```

```text
exit@example.org
['::', 'Encrypted: PGP']
```

| Page | Contents |
| :--- | :--- |
| [Quickstart](quickstart.md) | install, identity, encryption, subjects |
| [Identities](identities.md) | PGP keys and the `Credentials` class |
| [Subjects](subjects.md) | hSub and eSub |
| [AnonBox](anonbox.md) | retrieve messages from `alt.anonymous.messages` |
| [Remailer networks](remailer-networks.md) | remailer types, stats and keys |
| [Remailer chains](using-the-network.md) | build and send a Type-I message |
| [Email and Tor](tor-email.md) | SMTP and SOCKS |
| [Nym servers](zax-nyms.md) | the ZAX client |
| [Security](security.md) | threat model and known faults |
| [API reference](api-reference.md) | functions and classes |
