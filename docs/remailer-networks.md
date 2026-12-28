# Remailer networks

<!-- agent-hint
covers: remailer types, stats post, capability flags, keyring, parse_stats
source: remailers/network.py
generated: false
verify: python3 -c 'import re,sys,ast,subprocess,tempfile;f="docs/remailer-networks.md";t=open(f).read();b=re.findall("```python\n(.*?)```(?:\n\n```text\n(.*?)```)?",t,re.S);I=lambda c:exec(compile(ast.Module([n for n in ast.parse(c).body if isinstance(n,(ast.Import,ast.ImportFrom))],[]),f,"exec"));[I(c) for c,o in b];sys.exit(not any(o for c,o in b) or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=tempfile.mkdtemp()).stdout!=o for c,o in b if o))'
see: using-the-network.md
-->

A remailer is a mail server that removes the sender headers from a message and
forwards it. A Type-I message holds its routing instructions in a PGP-encrypted
body. With a chain of remailers, each one learns the previous and the next
address only.

## Types and history

| Type | Name | Properties | In this library |
| :--- | :--- | :--- | :--- |
| I | Cypherpunk | `::` instruction blocks, PGP, messages of variable size | yes |
| II | Mixmaster | binary packets of fixed size, pooling and reordering | no |
| III | Mixminion | reply blocks, forward secrecy | no |

- **Type I.** Eric Hughes wrote the first Cypherpunk remailer. Hal Finney added
  PGP encryption. Type I is open to replay: an attacker who sends a recorded
  message again can follow its path (Danezis et al. 2003, sections 1 and 2).
- **Mixmaster.** Lance Cottrell added padding and message pools. Each packet has
  20480 bytes, and a remailer keeps messages in a pool before it forwards them
  (Möller et al. 2004).
- **Mixminion.** It adds single-use reply blocks that look the same as forward
  messages, and forward secrecy between the servers (Danezis et al. 2003).
- **Yamn.** A Mixmaster derivative in Go. It replaces the Mixmaster ciphers with
  AES, NaCl Box and Blake2 ([crooks/yamn](https://github.com/crooks/yamn)).

The library does not build Mixmaster, Mixminion or Yamn packets.

The public network is small and much of it is out of service. Read the stats
before you rely on a remailer.

## Read the stats

Pingers post remailer statistics to the group
`alt.privacy.anon-server.stats`. `parse_stats` reads the text of such a post:

```python
from remailers import parse_stats

post = '''$remailer{"demo"} = "<demo@example.org> cpunk pgp latent post";
demo  ************  :37  ++++++++++++  99.9%  D
'''
r = parse_stats(post)[0]
print(r.name, r.address, r.latency, r.uptime)
print(r.is_cpunk, r.accepts_pgp, r.can_post, r.supports("mix"))
```

```text
demo demo@example.org :37 99.9%
True True True False
```

`fetch_live_remailers(server="paganini.bofh.team", limit=12)` reads this group
over NNTP. `limit` is the number of articles that it scans, not the number of
remailers. It returns an empty list when it finds no stats post. A stats post
is not authenticated.

## Capability flags

| Flag | Meaning |
| :--- | :--- |
| `cpunk` | Type-I format |
| `mix` | Mixmaster packets |
| `pgp`, `pgponly` | accepts PGP, requires PGP |
| `repgp` | encrypts to the next remailer with its PGP key |
| `remix` | sends to the next remailer as Mixmaster packets |
| `latent` | accepts `Latent-Time:` |
| `ek`, `ekx` | accepts `Encrypt-Key:`, a password encryption of the text. `ekx` adds a choice of cipher. |
| `esub` | accepts `Encrypt-Subject:` |
| `hash` | accepts a `##` block with more mail headers |
| `cut` | accepts `Cutmarks:` |
| `inflt<N>` | accepts `Inflate:`, which adds up to N kilobytes of random data |
| `rhop<N>` | accepts `Rand-Hop:`, which adds up to N random remailers |
| `klen<N>` | the largest message, in kilobytes |
| `test` | accepts `Test-To:`, which mails a test report in place of the message |
| `reord` | reorders messages |
| `post` | posts to news groups |

The meanings are those of the Reliable remailer program (Reliable User's
Manual). Another program can use a flag in a different way. The library reads
the flags as words and gives meaning only to `cpunk`, `pgp` and `post`. To send
one of these directives to the exit remailer, use the `extra_headers` argument
of `final_request`.

## Keys

`fetch_keyring_blob()` downloads
`http://echolot.theremailer.net/sideview/pgp-all.asc`. The address is plain
HTTP and the library does not check the keys. A person on the network path can
replace a key and then read that layer. Compare the fingerprints with a second
source. When the package `unblock_requests` is installed, the download uses it,
with a fall-back to the Wayback Machine that can give an old keyring.

## References

- G. Danezis, R. Dingledine and N. Mathewson, 2003. "Mixminion: Design of a
  Type III Anonymous Remailer Protocol". IEEE Symposium on Security and Privacy.
  [doi:10.1109/SECPRI.2003.1199323](https://doi.org/10.1109/SECPRI.2003.1199323)
- U. Möller, L. Cottrell, P. Palfrader and L. Sassaman, 2004. "Mixmaster
  Protocol Version 2". Expired Internet-Draft.
  [draft-sassaman-mixmaster-03](https://datatracker.ietf.org/doc/html/draft-sassaman-mixmaster-03)
- "Reliable User's Manual". Section "Remailer Capabilities".
  [Archived copy](https://web.archive.org/web/20161025220356/http://www.panta-rhei.dyndns.org/JBNR-en.htm)

---
[← AnonBox](anonbox.md) · [Home](index.md) · [Next →](using-the-network.md)
