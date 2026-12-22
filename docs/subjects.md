# Subjects: hSub and eSub

<!-- agent-hint
covers: create_hsub, match_hsub, create_esub, match_esub, formats
source: remailers/hsub.py, remailers/esub.py
generated: false
verify: python3 -c 'import re,sys,ast,subprocess,tempfile;f="docs/subjects.md";t=open(f).read();b=re.findall("```python\n(.*?)```(?:\n\n```text\n(.*?)```)?",t,re.S);I=lambda c:exec(compile(ast.Module([n for n in ast.parse(c).body if isinstance(n,(ast.Import,ast.ImportFrom))],[]),f,"exec"));[I(c) for c,o in b];sys.exit(not any(o for c,o in b) or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True,cwd=tempfile.mkdtemp()).stdout!=o for c,o in b if o))'
see: anonbox.md, security.md
-->

A subject line travels in clear text. These two schemes replace it with a value
that a recipient can recognise. Each value starts with a random 64-bit IV, so
two values for one subject differ.

```python
from remailers import create_hsub, match_hsub, create_esub, match_esub

a, b = create_hsub("code word"), create_hsub("code word")
print(a != b, match_hsub(a, "code word"), match_hsub(b, "code word"))

e = create_esub("code word", key="secret")
print(match_esub("code word", "secret", e), match_esub("code word", "wrong", e))
```

```text
True True True
True False
```

## hSub

```text
hsub = hex(IV || SHA-256(IV || subject))[:hsublen]
```

The default length is 48 hex digits: 16 for the IV and 32 for the hash (128
bits). `match_hsub` accepts 48 to 80 digits.

hSub uses no secret. Any person can test a guess of the subject against an
hSub. Use a long random code word, not a phrase that another person can guess.

## eSub

```text
keyhash = MD5(key)
eSub    = IV || Blowfish-OFB(keyhash, IV, MD5(subject)), 48 hex digits
```

The mode is Blowfish OFB, in two 8-byte steps: the second step uses the first
output block as its IV. eSub needs a shared key. It exists for compatibility
with Type-I systems. Use hSub for other work.

`match_esub(text, key, esub)` returns `False` when `esub` does not have 48
characters. It reads the IV from the first 16 characters. When these are not hex
digits, it raises `ValueError`. When only a later character is not a hex digit,
it returns `False`.

---
[← Identities](identities.md) · [Home](index.md) · [Next →](anonbox.md)
