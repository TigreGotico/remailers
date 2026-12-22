# Remailer networks

<!-- agent-hint
covers: remailer types, stats post, capability flags, keyring, parse_stats
source: remailers/network.py
generated: false
verify: python3 -c 'import re,sys,subprocess;t=open("docs/remailer-networks.md").read();p=re.findall("```python\n(.*?)```\n\n```text\n(.*?)```",t,re.S);sys.exit(not p or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=__import__("tempfile").mkdtemp()).stdout!=o for c,o in p))'
see: using-the-network.md
-->

A remailer is a mail server that removes the sender headers from a message and
forwards it. A Type-I message holds its routing instructions in a PGP-encrypted
body. With a chain of remailers, each one learns the previous and the next
address only.

## Types

| Type | Name | Properties | In this library |
| :--- | :--- | :--- | :--- |
| I | Cypherpunk | `::` instruction blocks, PGP, messages of variable size | yes |
| II | Mixmaster | binary packets of fixed size, pooling and reordering | no |
| III | Mixminion | reply blocks, forward secrecy | no |

Yamn is a later mix network program, written in Go, in the Mixmaster design.
The library does not build its packets.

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
| `repgp`, `remix` | re-encrypts, forwards through Mixmaster |
| `latent` | accepts `Latent-Time:` |
| `hash`, `hsub`, `esub` | subject handling |
| `cut` | cut marks |
| `reord` | reorders messages |
| `post` | posts to news groups |

The flags come from the remailer operators. The library reads them as words and
gives meaning only to `cpunk`, `pgp` and `post`. Other flags, for example
`ek`, `ekx` and `klen<N>`, are not explained here.

## Keys

`fetch_keyring_blob()` downloads
`http://echolot.theremailer.net/sideview/pgp-all.asc`. The address is plain
HTTP and the library does not check the keys. A person on the network path can
replace a key and then read that layer. Compare the fingerprints with a second
source. When the package `unblock_requests` is installed, the download uses it,
with a fall-back to the Wayback Machine that can give an old keyring.

---
[← AnonBox](anonbox.md) · [Home](index.md) · [Next →](using-the-network.md)
