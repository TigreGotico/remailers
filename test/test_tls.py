"""Mail over TLS: the server certificate is checked before the login is sent."""
import base64
import socket
import ssl
import subprocess
import threading

import pytest

from remailers.cypherpunk import send_chain
from remailers.mail import send_email

PASSWORD = "stub-password"
LOGIN = b"AUTH PLAIN " + base64.b64encode(f"\0user\0{PASSWORD}".encode()) + b"\r\n"

OPENSSL_CONFIG = """
[req]
distinguished_name = name
x509_extensions = extensions
prompt = no
[name]
CN = localhost
[extensions]
subjectAltName = DNS:localhost
basicConstraints = critical,CA:TRUE
keyUsage = critical,digitalSignature,keyCertSign
subjectKeyIdentifier = hash
"""


@pytest.fixture(scope="module")
def cert(tmp_path_factory):
    """Path of a file with a new key and its self-signed certificate for localhost."""
    folder = tmp_path_factory.mktemp("tls")
    (folder / "openssl.cnf").write_text(OPENSSL_CONFIG)
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                    "-days", "2", "-config", "openssl.cnf",
                    "-keyout", "key.pem", "-out", "cert.pem"],
                   cwd=folder, check=True, capture_output=True)
    both = folder / "both.pem"
    both.write_text((folder / "key.pem").read_text() + (folder / "cert.pem").read_text())
    return str(both)


class SmtpStub:
    """TLS server on a free loopback port. ``received`` holds each line it reads."""

    def __init__(self, cert):
        self.received = []
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.context.load_cert_chain(cert)
        self.listener = socket.create_server(("127.0.0.1", 0))
        self.listener.settimeout(5)
        self.port = self.listener.getsockname()[1]
        self.thread = threading.Thread(target=self.serve, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.thread.join(timeout=10)
        self.listener.close()
        assert not self.thread.is_alive()

    def serve(self):
        connection, _ = self.listener.accept()
        with connection:
            connection.settimeout(10)
            try:
                tls = self.context.wrap_socket(connection, server_side=True)
            except OSError:  # the client refused the certificate
                return
            with tls, tls.makefile("rb") as lines:
                tls.sendall(b"220 ready\r\n")
                in_message = False
                try:
                    for line in lines:
                        self.received.append(line)
                        if in_message and line != b".\r\n":
                            continue
                        in_message = line == b"data\r\n"
                        tls.sendall(self.answer(line))
                except OSError:  # the client closed the connection
                    pass

    @staticmethod
    def answer(line):
        return {b"ehlo": b"250-stub\r\n250 AUTH PLAIN\r\n",
                b"AUTH": b"235 done\r\n",
                b"data": b"354 go on\r\n"}.get(line[:4], b"250 done\r\n")


def mail(port, host="localhost", **kwargs):
    send_email("user", PASSWORD, "bob@example.org", "hi", "body",
               host=host, port=port, **kwargs)


def chain(port, host="localhost", **kwargs):
    send_chain("body", "entry@example.org", "user", PASSWORD,
               host=host, port=port, **kwargs)


@pytest.fixture(params=[mail, chain])
def send(request):
    return request.param


def test_untrusted_certificate_is_refused_before_login(cert, send):
    with SmtpStub(cert) as server:
        with pytest.raises(ssl.SSLCertVerificationError):
            send(server.port)
    assert server.received == []


def test_certificate_for_another_name_is_refused_before_login(cert, send):
    trusting = ssl.create_default_context(cafile=cert)
    with SmtpStub(cert) as server:
        with pytest.raises(ssl.SSLCertVerificationError, match="127.0.0.1"):
            send(server.port, "127.0.0.1", ssl_context=trusting)
    assert server.received == []


def test_certificate_that_the_system_trusts_is_accepted(cert, send, monkeypatch):
    monkeypatch.setenv("SSL_CERT_FILE", cert)
    with SmtpStub(cert) as server:
        send(server.port)
    assert LOGIN in server.received
    assert b"body\r\n" in server.received


def test_certificate_that_the_given_context_trusts_is_accepted(cert, send):
    trusting = ssl.create_default_context(cafile=cert)
    with SmtpStub(cert) as server:
        send(server.port, ssl_context=trusting)
    assert LOGIN in server.received
    assert b"body\r\n" in server.received
