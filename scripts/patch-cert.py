#!/usr/bin/env python3
"""Remove only derper's manual-certificate ClientHello SNI hostname gate."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit(f"usage: {sys.argv[0]} path/to/cert.go")

path = Path(sys.argv[1])
source = path.read_text()

old = """func (m *manualCertManager) getCertificate(hi *tls.ClientHelloInfo) (*tls.Certificate, error) {
\tif hi.ServerName != m.hostname && !m.noHostname {
\t\treturn nil, fmt.Errorf("cert mismatch with hostname: %q", hi.ServerName)
\t}

"""
new = """func (m *manualCertManager) getCertificate(hi *tls.ClientHelloInfo) (*tls.Certificate, error) {
"""
if source.count(old) != 1:
    raise SystemExit(
        "Refusing to patch: expected exactly one matching SNI guard block "
        f"inside getCertificate, found {source.count(old)}"
    )

# Keep the certificate SAN/hostname validation in NewManualCertManager intact.
san_check = "if err := x509Cert.VerifyHostname(hostname); err != nil {"
if source.count(san_check) != 1:
    raise SystemExit(
        "Refusing to patch: expected exactly one certificate VerifyHostname check"
    )

patched = source.replace(old, new, 1)
if "cert mismatch with hostname" in patched:
    raise SystemExit("Refusing to continue: SNI guard appears to remain")
if san_check not in patched:
    raise SystemExit("Refusing to continue: certificate SAN validation was altered")

path.write_text(patched)
print(f"Patched {path}: removed only getCertificate SNI hostname gate.")
print("Preserved NewManualCertManager x509Cert.VerifyHostname(hostname) validation.")
