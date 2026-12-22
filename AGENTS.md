# Agent notes for remailers

## Purpose

A toolkit for Type-I remailer messages, PGP identities, hashed subjects,
`alt.anonymous.messages` and SMTP over SOCKS.

## Map

| Path | Contents |
| :--- | :--- |
| `remailers/keys.py` | `Credentials`, PGP through `PGPy` |
| `remailers/gpg.py` | GnuPG backend for DSA and ElGamal remailer keys |
| `remailers/hsub.py`, `esub.py` | subject schemes |
| `remailers/cypherpunk.py` | chain builder |
| `remailers/network.py` | stats post and keyring |
| `remailers/aam.py` | `AnonBox` |
| `remailers/mail.py` | SMTP, SOCKS and Tor |
| `remailers/zax/` | nym server client |
| `test/` | tests |
| `docs/` | user documentation |

## Commands

```bash
uv venv -p 3.12
uv pip install --prerelease=allow -e .[test]
pytest test/
```

## Rules

- Do not use a real server, account or mailbox in a test or an example run.
- A security or anonymity statement in the docs says only what the code does.
  Check `docs/security.md` when you change `mail.py`, `keys.py`, `aam.py` or
  `network.py`.
- Do not edit `remailers/version.py`.
- Use conventional commits and open pull requests against `dev`.
